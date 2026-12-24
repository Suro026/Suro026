#!/usr/bin/env python3
"""Fetch GitHub contribution and language data and redraw the live README cards:
assets/stats.svg, assets/languages.svg and assets/activity.svg.

Environment:
  GITHUB_TOKEN   token used for the GraphQL API (the Actions default works for public data)
  PROFILE_LOGIN  GitHub login to read (defaults to Suro026)

Usage:
  python scripts/update_stats.py                # live data
  python scripts/update_stats.py --demo DIR     # made-up numbers, written to DIR, never to assets/
"""
import datetime as dt
import json
import os
import sys
import urllib.request

import ui
from ui import DATA, LINE, MUTED, card, save, text

API = "https://api.github.com/graphql"
LOGIN = os.environ.get("PROFILE_LOGIN", "Suro026")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
PALETTE = [DATA, "#14090B", "#FF7683", "#8E0A1C", "#A89297", "#CDB9BD"]
SOFT = "#FFE3E6"  # copy on red

CAL_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    createdAt
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

REPO_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes {
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def gql(query, variables):
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN is not set")
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "profile-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        out = json.load(resp)
    if out.get("errors"):
        raise SystemExit(f"GraphQL error: {out['errors']}")
    return out["data"]["user"]


def year_ranges(start, end):
    """Split [start, end) into calendar-year chunks; the API allows at most one year per query."""
    cur = start
    while cur < end:
        nxt = min(dt.datetime(cur.year + 1, 1, 1, tzinfo=dt.timezone.utc), end)
        yield cur, nxt
        cur = nxt


def fetch_calendar():
    now = dt.datetime.now(dt.timezone.utc)
    total = 0
    days = {}
    created = None
    for start, end in year_ranges(dt.datetime(2008, 1, 1, tzinfo=dt.timezone.utc), now):
        # Start at the account's creation year so we never query years before it existed.
        if created is None:
            info = gql(CAL_QUERY, {"login": LOGIN, "from": start.isoformat(), "to": end.isoformat()})
            created = dt.datetime.fromisoformat(info["createdAt"].replace("Z", "+00:00"))
        if end <= created:
            continue
        s = max(start, created)
        info = gql(CAL_QUERY, {"login": LOGIN, "from": s.isoformat(), "to": end.isoformat()})
        cal = info["contributionsCollection"]["contributionCalendar"]
        total += cal["totalContributions"]
        for week in cal["weeks"]:
            for day in week["contributionDays"]:
                days[dt.date.fromisoformat(day["date"])] = day["contributionCount"]
    return created.date(), total, days


def longest_streak(days):
    best = (0, None, None)
    run, run_start, prev = 0, None, None
    for d in sorted(days):
        if days[d] > 0:
            if prev is not None and (d - prev).days == 1:
                run += 1
            else:
                run, run_start = 1, d
            prev = d
            if run > best[0]:
                best = (run, run_start, d)
        else:
            run, prev = 0, None
    return best


def current_streak(days):
    ds = sorted(days)
    i = len(ds) - 1
    if i >= 0 and days[ds[i]] == 0:  # today may not have contributions yet
        i -= 1
    n, start, end = 0, None, None
    while i >= 0 and days[ds[i]] > 0:
        if end is None:
            end = ds[i]
        start = ds[i]
        n += 1
        i -= 1
    return n, start, end


def fetch_languages():
    user = gql(REPO_QUERY, {"login": LOGIN})
    sizes = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            sizes[name] = sizes.get(name, 0) + edge["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
    return [(name, 100.0 * size / total) for name, size in top]


def demo_days():
    import random
    rnd = random.Random(4)
    today = dt.date.today()
    return {today - dt.timedelta(days=i): max(0, int(rnd.gauss(6 - i / 40, 5))) for i in range(500)}


def fmt(d, year=False):
    return f"{d:%b} {d.day}" + (f", {d.year}" if year else "")


def span(streak):
    n, start, end = streak
    return f"{fmt(start)} – {fmt(end)}" if n else "None yet"


def draw_stats(created, total, cur, lon, best):
    rows = [("Current streak", f"{cur[0]} days", span(cur)),
            ("Longest streak", f"{lon[0]} days", span(lon)),
            ("Busiest day", f"{best[0]}", fmt(best[1], True) if best[1] else "None yet")]
    body = ""
    body += text(24, 72, f"{total:,}", 52, "display", "url(#num)")
    body += text(24, 100, f"contributions since {fmt(created, True)}", 15, fill=SOFT)
    for i, (label, value, when) in enumerate(rows):
        y = 150 + i * 46
        body += f'<path d="M24 {y - 28}H388" stroke="#FF6B7A"/>'
        body += f'<circle class="z" style="animation-delay:{i * .4}s" cx="29" cy="{y - 5}" r="4" fill="#FFF"/><circle cx="29" cy="{y - 5}" r="4" fill="#FFF"/>' + text(42, y, label, 15, fill=SOFT)
        body += text(230, y, value, 17, "strong", "#FFF", anchor="end") + text(388, y, when, 14, fill=SOFT, anchor="end")
    # A dark band sweeps through the big number
    defs = ('<linearGradient id="num" gradientUnits="objectBoundingBox" x1="0" y1="0" x2=".6" y2="0"><stop offset="0" stop-color="#FFF"/><stop offset=".5" stop-color="#FF97A2"/><stop offset="1" stop-color="#FFF"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1.4 0" dur="2.6s" repeatCount="indefinite"/></linearGradient>')
    css = "@keyframes z{from{r:4px;opacity:1}to{r:13px;opacity:0}}.z{animation:z 1.8s ease-out infinite}"
    alt = f"{total:,} contributions. " + ". ".join(f"{r[0]}: {r[1]}, {r[2]}" for r in rows)
    save("stats.svg", card(412, 268, body, alt, css, defs, "red"))


def draw_languages(langs):
    body = '<circle cx="380" cy="20" r="220" fill="url(#cool)"/>' + text(24, 42, "Most used languages", 20, "display")
    top = max((p for _, p in langs), default=1)
    for i, (name, pct) in enumerate(langs):
        y = 82 + i * 32
        w = max(4, 190 * pct / top)
        body += text(24, y, name, 15, "strong") + f'<rect x="130" y="{y - 10}" width="190" height="10" rx="5" fill="{LINE}" opacity=".6"/>'
        body += f'<rect class="b" style="animation-delay:{i * .08:.2f}s" x="130" y="{y - 10}" width="{w:.1f}" height="10" rx="5" fill="{PALETTE[i % 6]}"/>'
        body += f'<clipPath id="c{i}"><rect x="130" y="{y - 10}" width="{w:.1f}" height="10" rx="5"/></clipPath><g clip-path="url(#c{i})"><rect class="sh" style="animation-delay:{i * .15:.2f}s" x="80" y="{y - 10}" width="46" height="10" fill="url(#shine)"/></g>'
        body += text(388, y, f"{pct:.1f}%", 15, fill=MUTED, anchor="end")
    css = "@keyframes b{from{transform:scaleX(0)}}.b{transform-box:fill-box;transform-origin:left;animation:b 1s cubic-bezier(.16,1,.3,1) both}@keyframes sh{0%,20%{transform:none}90%,100%{transform:translateX(250px)}}.sh{animation:sh 2.4s ease-in-out infinite}"
    defs = f'<linearGradient id="shine"><stop offset="0" stop-color="{DATA}" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".75"/><stop offset="1" stop-color="{DATA}" stop-opacity="0"/></linearGradient>'
    save("languages.svg", card(412, 268, body, "Most used languages: " + ", ".join(f"{n} {p:.1f}%" for n, p in langs), css, defs))


def draw_activity(days, name, w, count):
    """Contributions per week over the last `count` weeks (each ending on the latest day)."""
    last = max(days)
    weeks = []
    for i in range(count - 1, -1, -1):
        end = last - dt.timedelta(days=7 * i)
        weeks.append((end, sum(days.get(end - dt.timedelta(days=k), 0) for k in range(7))))
    peak = max(max(n for _, n in weeks), 1)
    x0, x1, base, top = 24, w - 24, 206, 84
    step = (x1 - x0) / count
    body = f'<circle cx="120" cy="250" r="300" fill="url(#cool)"/><circle cx="{w - 76}" cy="80" r="280" fill="url(#cool)"/>'
    body += text(x0, 42, "Contributions per week", 20, "display")
    body += text(x1, 42, f"Peak: {peak}", 15, fill=MUTED, anchor="end")
    body += f'<path d="M{x0} {base + .5}H{x1}" stroke="{LINE}"/><g fill="url(#span)">'
    month, label_x, labels = None, -99, ""
    for i, (end, n) in enumerate(weeks):
        x = x0 + i * step
        h = (base - top) * n / peak
        if n:
            h = max(h, 3)
            body += f'<rect class="w" style="animation-delay:{i * .012:.2f}s,{i * 1.8 / count:.2f}s" x="{x + 2:.1f}" y="{base - h:.1f}" width="{step - 4:.1f}" height="{h:.1f}" rx="{min(3, h / 2):.1f}"/>'
        if end.month != month:
            if month is not None and x - label_x > 40 and x < x1 - 26:
                labels += text(x + 2, 230, f"{end:%b}", 14, fill=MUTED)
                label_x = x
            month = end.month
    body += "</g>" + labels
    defs = (f'<linearGradient id="span" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop offset="0" stop-color="{DATA}"/>'
            f'<stop offset="1" stop-color="{DATA}"/></linearGradient>')
    css = "@keyframes w{from{transform:scaleY(0)}}.w{transform-box:fill-box;transform-origin:bottom;animation:w .9s cubic-bezier(.16,1,.3,1) both,pl 3.2s ease-in-out infinite}@keyframes pl{0%,40%,100%{fill:#E5172F}18%{fill:#14090B}}"
    save(name, card(w, 250, body, f"Contributions per week over the last {count} weeks. Peak week: {peak}.", css, defs))


def main():
    if "--demo" in sys.argv:
        ui.ASSETS = sys.argv[sys.argv.index("--demo") + 1]  # required, so samples can't replace live cards
        created, days = dt.date(2024, 7, 22), demo_days()
        total = sum(days.values())
        langs = [("JavaScript", 42.9), ("TypeScript", 28.0), ("Python", 15.0), ("CSS", 6.4), ("HTML", 4.2), ("Java", 2.0)]
    else:
        created, total, days = fetch_calendar()
        langs = fetch_languages()
    lon, cur = longest_streak(days), current_streak(days)
    best = max(((n, d) for d, n in days.items()), default=(0, None))
    draw_stats(created, total, cur, lon, best)
    draw_languages(langs)
    draw_activity(days, "activity.svg", 836, 52)
    draw_activity(days, "activity-small.svg", 412, 26)  # phones
    print(f"total={total}, current={cur[0]}, longest={lon[0]}, busiest={best[0]}")


if __name__ == "__main__":
    main()
