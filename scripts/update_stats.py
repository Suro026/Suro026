#!/usr/bin/env python3
"""Fetch GitHub contribution and language data and regenerate assets/stats.svg.

Environment:
  GITHUB_TOKEN   token used for the GraphQL API (the Actions default works for public data)
  PROFILE_LOGIN  GitHub login to read (defaults to Suro026)

Usage:
  python scripts/update_stats.py            # live data
  python scripts/update_stats.py --demo     # fixed sample numbers, for testing the layout
"""
import datetime as dt
import html
import json
import math
import os
import sys
import urllib.request

API = "https://api.github.com/graphql"
LOGIN = os.environ.get("PROFILE_LOGIN", "Suro026")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "stats.svg")
RING_R = 40
RING_CX, RING_CY = 345, 112
RING_C = 2 * math.pi * RING_R
PALETTE = ["#FFC75F", "#FF7A18", "#FFE29A", "#B88A3E", "#FFB13B", "#FF5A1F"]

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
    first = None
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


def demo_data():
    created = dt.date(2024, 7, 22)
    total = 970
    cur = (13, dt.date(2026, 12, 3), dt.date(2026, 12, 15))
    lon = (14, dt.date(2024, 9, 21), dt.date(2024, 10, 4))
    best = (12, dt.date(2026, 10, 3))
    langs = [("JavaScript", 43.68), ("TypeScript", 28.52), ("Python", 15.03),
             ("CSS", 6.48), ("HTML", 4.22), ("Java", 2.06)]
    return created, total, cur, lon, langs, best


def fmt(d):
    return d.strftime("%b %-d")


def build_svg(created, total, cur, lon, langs, updated, best):
    cur_n, cur_start, cur_end = cur
    best_n, best_date = best
    best_day = best_date.strftime("%b %-d, %Y") if best_date else "—"
    lon_n = lon[0]
    frac = (cur_n / lon_n) if lon_n else 0.0
    target = RING_C * (1 - min(max(frac, 0.0), 1.0))

    bar_x, bar_w = 40, 820
    segs, x = [], float(bar_x)
    for i, (name, pct) in enumerate(langs):
        w = bar_w * pct / 100.0
        color = PALETTE[i % len(PALETTE)]
        delay = 0.1 + 0.15 * i
        segs.append(
            f'<rect class="seg" x="{x:.1f}" y="262" width="{w:.1f}" height="14" fill="{color}" '
            f'style="animation-delay:{delay:.2f}s"/>'
        )
        x += w

    legend = []
    for i, (name, pct) in enumerate(langs):
        lx = 46 + i * 136.7
        color = PALETTE[i % len(PALETTE)]
        label = html.escape(f"{name} {pct:.2f}%")
        legend.append(f'<circle cx="{lx:.1f}" cy="302" r="5" fill="{color}"/>'
                      f'<text x="{lx + 12:.1f}" y="306">{label}</text>')

    cur_range = f"{fmt(cur_start)} – {fmt(cur_end)}" if cur_start else "No active streak"
    lon_range = f"{fmt(lon[1])} – {fmt(lon[2])}" if lon[1] else "—"
    since = created.strftime("%b %-d, %Y")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="380" viewBox="0 0 900 380">
  <defs>
    <radialGradient id="bg" cx="50%" cy="0%" r="95%">
      <stop offset="0" stop-color="#1B2A4A"/>
      <stop offset="0.6" stop-color="#0A0F1E"/>
      <stop offset="1" stop-color="#05060D"/>
    </radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFE29A"/>
      <stop offset="1" stop-color="#FF7A18"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <style>
    .panel {{ fill: #070A14; stroke: #FFC75F; stroke-width: 1; stroke-opacity: 0.6; }}
    .title {{ font-family: Consolas, 'Courier New', monospace; font-size: 13px; fill: #B88A3E; letter-spacing: 2px; }}
    .big {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 52px; font-weight: 800; fill: #FFF4D0; text-anchor: middle; }}
    .lbl {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 15px; fill: #FFE7B0; text-anchor: middle; }}
    .sub {{ font-family: Consolas, 'Courier New', monospace; font-size: 12px; fill: #B88A3E; text-anchor: middle; }}
    .track {{ fill: none; stroke: #1E2A44; stroke-width: 9; }}
    .arc {{ fill: none; stroke: url(#gold); stroke-width: 9; stroke-linecap: round; filter: url(#glow);
            stroke-dasharray: {RING_C:.1f}; stroke-dashoffset: {RING_C:.1f};
            transform: rotate(-90deg); transform-origin: {RING_CX}px {RING_CY}px; animation: fill 2.2s ease-out 0.4s forwards; }}
    .fade {{ opacity: 0; animation: up 0.9s ease-out forwards; }}
    .f1 {{ animation-delay: 0.2s; }}
    .f2 {{ animation-delay: 0.5s; }}
    .f3 {{ animation-delay: 0.8s; }}
    .seg {{ transform-box: fill-box; transform-origin: left center; transform: scaleX(0); animation: grow 1.2s ease-out forwards; }}
    .legend {{ font-family: Consolas, 'Courier New', monospace; font-size: 12px; fill: #FFE7B0; opacity: 0; animation: up 0.9s ease-out 1.6s forwards; }}
    .foot {{ font-family: Consolas, 'Courier New', monospace; font-size: 11px; fill: #6B5A3A; }}
    .spark {{ fill: #FFE29A; animation: twinkle 2.8s ease-in-out infinite; }}
    .caret {{ fill: #FFC75F; animation: blink 1s steps(2, start) infinite; }}
    @keyframes fill {{ to {{ stroke-dashoffset: {target:.1f}; }} }}
    @keyframes grow {{ to {{ transform: scaleX(1); }} }}
    @keyframes up {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.15; }} 50% {{ opacity: 1; }} }}
    @keyframes blink {{ to {{ visibility: hidden; }} }}
  </style>

  <rect width="900" height="380" rx="18" fill="url(#bg)"/>
  <text x="40" y="30" class="title">// github.record()<tspan class="caret"> _</tspan></text>

  <rect class="panel" x="40" y="44" width="190" height="170" rx="14"/>
  <g class="fade f1">
    <text x="135" y="128" class="big">{total:,}</text>
    <text x="135" y="162" class="lbl">Total Contributions</text>
    <text x="135" y="186" class="sub">{since} → Present</text>
  </g>

  <rect class="panel" x="250" y="44" width="190" height="170" rx="14"/>
  <circle class="track" cx="{RING_CX}" cy="{RING_CY}" r="{RING_R}"/>
  <circle class="arc" cx="{RING_CX}" cy="{RING_CY}" r="{RING_R}"/>
  <g class="fade f2">
    <text x="{RING_CX}" y="124" class="big" style="font-size:38px">{cur_n}</text>
    <text x="{RING_CX}" y="178" class="lbl">Current Streak</text>
    <text x="{RING_CX}" y="200" class="sub">{cur_range}</text>
  </g>

  <rect class="panel" x="460" y="44" width="190" height="170" rx="14"/>
  <g class="fade f3">
    <text x="555" y="128" class="big">{lon_n}</text>
    <text x="555" y="162" class="lbl">Longest Streak</text>
    <text x="555" y="186" class="sub">{lon_range}</text>
  </g>

  <rect class="panel" x="670" y="44" width="190" height="170" rx="14"/>
  <g class="fade f3">
    <text x="765" y="128" class="big">{best_n}</text>
    <text x="765" y="162" class="lbl">Best Day</text>
    <text x="765" y="186" class="sub">{best_day}</text>
  </g>

  <text x="40" y="250" class="title">MOST USED LANGUAGES</text>
  <rect x="40" y="262" width="820" height="14" rx="7" fill="#0E1424"/>
  {chr(10).join("  " + s for s in segs)}

  <g class="legend">
    {chr(10).join("    " + l for l in legend)}
  </g>

  <text x="860" y="356" class="foot" text-anchor="end">auto-updated daily · {updated}</text>

  <circle class="spark" cx="870" cy="20" r="1.4" style="animation-delay:0s"/>
  <circle class="spark" cx="20" cy="360" r="1.2" style="animation-delay:1.1s"/>
  <circle class="spark" cx="880" cy="350" r="1.4" style="animation-delay:2s"/>
</svg>
'''


def main():
    demo = "--demo" in sys.argv
    if demo:
        created, total, cur, lon, langs, best = demo_data()
    else:
        created, total, days = fetch_calendar()
        ln, ls, le = longest_streak(days)
        cn, cs, ce = current_streak(days)
        cur = (cn, cs, ce)
        lon = (ln, ls, le)
        langs = fetch_languages()
        best = max(((c, d) for d, c in days.items()), default=(0, None))

    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    svg = build_svg(created, total, cur, lon, langs, updated, best)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {os.path.normpath(OUT)} (total={total}, current={cur[0]}, longest={lon[0]})")


if __name__ == "__main__":
    main()
