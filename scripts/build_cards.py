#!/usr/bin/env python3
"""Draw the static README cards. Edit the text here, then run:

    python scripts/build_cards.py
"""
import json
import math
import os
import random

from ui import (CARD, THEMES, DATA, DESIGN, FAINT, HERE, LIFT, LINE, MUTED, TEXT,
                card, paragraph, save, text, width, wrap)

HALF, FULL = 412, 836
WIRE = "#6B4A51"  # line art inside the pictures


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def glow(cx, cy, r, kind):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{kind})"/>'


def cursor(x, y, fill=DESIGN, cls=""):
    return (f'<g transform="translate({x} {y})"><path class="{cls}" d="M0 0 L5 19 L9.5 11.5 L18 9 Z" '
            f'fill="{fill}" stroke="{CARD}" stroke-width="1.5" stroke-linejoin="round"/></g>')


# ---------------------------------------------------------------- hero
def hero(name, w, pitch, ox, oy, inset, sizes):
    """Data points gather into the name, a design frame selects it, and it loops above a moving wave."""
    rnd = random.Random(26)
    k = pitch / 6
    dots = load("name_dots.json")
    groups = [[] for _ in range(64)]
    for x, y, v in dots:
        groups[rnd.randrange(64)].append((ox + x * pitch, oy + y * pitch, (0.9 + 2.0 * v) * k))
    css = ("@keyframes in{0%,2%{transform:translate(var(--x),var(--y));opacity:.35;animation-timing-function:cubic-bezier(.16,1,.3,1)}"
           "20%{transform:none;opacity:1}88%{transform:none;opacity:1;animation-timing-function:cubic-bezier(.7,0,.84,0)}"
           "100%{transform:translate(var(--x),var(--y));opacity:.35}}.g{animation:in 11s infinite}"
           "@keyframes draw{0%,17%{stroke-dashoffset:1;opacity:1}27%,82%{stroke-dashoffset:0;opacity:1}86%,100%{stroke-dashoffset:0;opacity:0}}"
           ".frame{stroke-dasharray:1;animation:draw 11s ease-in-out infinite}"
           "@keyframes show{0%,26%{opacity:0}29%,82%{opacity:1}86%,100%{opacity:0}}.late{animation:show 11s linear infinite}"
           "@keyframes cur{0%,20%{transform:translate(-160px,70px);opacity:0}30%,50%{transform:none;opacity:1}58%,66%{transform:translate(-14px,-10px)}74%,82%{transform:none;opacity:1}88%,100%{transform:translate(50px,60px);opacity:0}}"
           ".cur{animation:cur 11s ease-in-out infinite}"
           f"@keyframes wave{{0%,100%{{transform:translateY({12 * max(k, .7):.0f}px)}}50%{{transform:translateY(-{14 * max(k, .7):.0f}px)}}}}.v{{animation:wave 4s ease-in-out infinite}}")
    x0 = y0 = inset
    x1 = ox + max(d[0] for d in dots) * pitch + (ox - inset)
    y1 = oy + max(d[1] for d in dots) * pitch + (ox - inset)

    copy, y = "", y1 + sizes[0] * 2
    for size, font, fill, line_text in ((sizes[0], "display", TEXT, "I design interfaces and train the models behind them."),
                                        (sizes[1], "body", MUTED, "UI/UX and graphic design intern at GROO Agri. Studying CSE (AI & ML).")):
        for line in wrap(line_text, size, w - 2 * inset, font):
            copy += text(inset, y, line, size, font, fill)
            y += size * 1.3
        y += 6
    floor, h = y + 14, round(y + 130)

    # The wave: a field of points in perspective, moved in 24 phases
    phases = [""] * 24
    for row in range(9):
        depth = row / 8
        gap, rad = (13 + 17 * depth) * max(k, .62), .8 + 1.9 * depth
        for col in range(-int(w / 2 / gap) - 1, int(w / 2 / gap) + 2):
            cx, cy = w / 2 + col * gap, floor + 10 + 96 * depth ** 1.5
            phases[(col * 2 + row * 3) % 24] += f"M{cx - rad:.1f} {cy:.1f}a{rad:.1f} {rad:.1f} 0 1 0 {2 * rad:.1f} 0a{rad:.1f} {rad:.1f} 0 1 0 {-2 * rad:.1f} 0"
    body = [glow(w * .5, h, w * .55, "cool"), glow(w * .9, 0, w * .4, "cool")]
    body += [f'<path class="v" style="animation-delay:{-i * 4 / 24:.2f}s" fill="{DATA}" d="{d}"/>' for i, d in enumerate(phases)]
    body.append('<g fill="url(#name)">')
    for g in groups:
        d = "".join(f"M{x - rr:.1f} {y:.1f}a{rr:.1f} {rr:.1f} 0 1 0 {2 * rr:.1f} 0a{rr:.1f} {rr:.1f} 0 1 0 {-2 * rr:.1f} 0" for x, y, rr in g)
        body.append(f'<path class="g" style="--x:{rnd.randint(-330, 330) * w // FULL}px;--y:{rnd.randint(-190, 260)}px;'
                    f'animation-delay:{rnd.random() * .5:.2f}s" d="{d}"/>')
    body.append("</g>")
    body.append(f'<rect class="frame" pathLength="1" x="{x0}" y="{y0}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="{DATA}" stroke-width="2"/>')
    body.append('<g class="late">' + "".join(
        f'<rect x="{x - 5:.1f}" y="{yy - 5:.1f}" width="10" height="10" fill="#FFF" stroke="{DATA}" stroke-width="2"/>'
        for x in (x0, x1) for yy in (y0, y1)) + "</g>")
    body.append(cursor(round(x1 + 3), round(y1 + 3), DATA, "cur"))
    body.append(copy)
    # White letters with a red band sweeping through them
    band = w * .55
    defs = (f'<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{band:.0f}" y2="{band * .25:.0f}">'
            f'<stop offset="0" stop-color="#FFF"/><stop offset=".35" stop-color="{DATA}"/><stop offset=".65" stop-color="{DATA}"/><stop offset="1" stop-color="#FFF"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="{-band * 1.2:.0f} 0;{w * 1.1:.0f} 0" dur="5.5s" repeatCount="indefinite"/></linearGradient>')
    save(name, card(w, h, "\n".join(body),
         "Surajit Sadhukhan. I design interfaces and train the models behind them. "
         "UI/UX and graphic design intern at GROO Agri, studying CSE (AI and ML).", css, defs))


def ticker():
    """Tool names scrolling past in an endless band."""
    names = [t for _, _, tools in STACK for t in tools][:18]
    x, one = 0, ""
    for i, t in enumerate(names):
        one += text(x, 39, t, 22, "display", "#FFFFFF" if i % 2 else "#FFD9DD") + f'<circle cx="{x + width(t, 22, "display") + 20:.1f}" cy="32" r="4" fill="#FFF"/>'
        x += width(t, 22, "display") + 40
    save("ticker.svg", card(FULL, 62, f'<g class="t">{one}<g transform="translate({x:.1f} 0)">{one}</g></g>', "Tools: " + ", ".join(names),
         f"@keyframes t{{to{{transform:translateX(-{x:.1f}px)}}}}.t{{animation:t 32s linear infinite}}", theme="red"))


def headings():
    for name, label in [("what", "What I do"), ("projects", "Projects"), ("tools", "Tools I use"), ("activity", "GitHub activity")]:
        half = width(label, 32, "display") / 2 + 22
        lines = "".join(f'<path d="M{a} 34H{b}" stroke="{LINE}" stroke-width="2"/><path class="h" pathLength="1" d="M{a} 34H{b}" stroke="{DATA}" stroke-width="3" stroke-linecap="round"/>'
                        for a, b in ((round(206 - half), 6), (round(206 + half), 406)))
        # The label sits on its own red plate so it reads on GitHub's light and dark pages
        save(f"heading-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="412" height="68" viewBox="0 0 412 68" role="img" aria-label="{label}">
<style>@keyframes h{{0%{{stroke-dashoffset:.4}}70%,100%{{stroke-dashoffset:-1}}}}.h{{stroke-dasharray:.4 2;animation:h 2.6s ease-in-out infinite}}</style>
{lines}<rect x="{206 - half + 6:.1f}" y="8" width="{2 * half - 12:.1f}" height="52" rx="14" fill="#D5122A"/>{text(206, 45, label, 32, "display", anchor="middle")}</svg>
''')


# --------------------------------------------------------------- bento
def tile(name, title, copy, art, css="", w=HALF, h=272, theme="dark"):
    _, _, _, ink, soft, _ = THEMES[theme]
    body = art + text(24, h - 72, title, 24, "display", ink) + paragraph(24, h - 44, copy, 15, w - 48, fill=soft)
    save(name, card(w, h, body, f"{title}. {copy}", css, theme=theme))


def bento():
    # Design: a frame being resized by a cursor
    art = glow(206, 80, 170, "warm") + f'''
<rect x="92" y="34" width="228" height="112" rx="10" fill="{CARD}" stroke="{WIRE}"/>
<rect class="ph" x="108" y="50" width="62" height="80" rx="6" fill="{DESIGN}" opacity=".9"/>
<rect x="184" y="52" width="96" height="10" rx="5" fill="{TEXT}"/>
<rect x="184" y="72" width="118" height="7" rx="3.5" fill="{FAINT}"/><rect x="184" y="86" width="84" height="7" rx="3.5" fill="{FAINT}"/>
<rect class="btn" x="184" y="106" width="70" height="24" rx="12" fill="{DATA}"/>
<rect class="sel" x="178" y="100" width="106" height="36" fill="none" stroke="{DESIGN}" stroke-width="1.5"/>''' + cursor(286, 138, TEXT, "c")
    tile("about-design.svg", "Design", "UI/UX and graphic design at GROO Agri, working in Figma and Canva.", art,
         "@keyframes c{0%,20%{transform:translate(60px,-70px)}45%,80%{transform:none}100%{transform:translate(60px,-70px)}}.c{animation:c 5s ease-in-out infinite}"
         "@keyframes s{0%,40%{opacity:0}46%,80%{opacity:1}86%,100%{opacity:0}}.sel{animation:s 5s linear infinite}@keyframes bk{0%,40%,90%,100%{transform:none}50%,80%{transform:scale(1.35,1)}}.btn{transform-origin:184px 118px;animation:bk 5s ease-in-out infinite}@keyframes ph{0%,100%{height:80px}50%{height:46px}}.ph{animation:ph 5s ease-in-out infinite}")

    # ML: a small network with signals moving through it
    cols = [(112, [50, 90, 130]), (180, [34, 71, 109, 146]), (248, [34, 71, 109, 146]), (312, [70, 110])]
    edges = [((xa, ya), (xb, yb)) for (xa, la), (xb, lb) in zip(cols, cols[1:]) for ya in la for yb in lb]
    art = glow(206, 80, 170, "cool") + f'<path d="{"".join(f"M{a[0]} {a[1]}L{b[0]} {b[1]}" for a, b in edges)}" stroke="{WIRE}" stroke-opacity=".7" fill="none"/>'
    for i, path in enumerate(([50, 71, 34, 70], [90, 109, 71, 110], [130, 146, 109, 70], [50, 34, 109, 110], [130, 71, 146, 110], [90, 34, 71, 70])):
        d = "M" + "L".join(f"{c[0]} {y}" for c, y in zip(cols, path))
        art += f'<path class="sig" style="animation-delay:{-i * .4:.1f}s" pathLength="1" d="{d}" stroke="{DATA if i % 2 else TEXT}" stroke-width="3" fill="none"/>'
    for i, (x, ys) in enumerate(cols):
        art += "".join(f'<circle class="n" style="animation-delay:{i * .35:.2f}s" cx="{x}" cy="{y}" r="7" fill="{CARD}" stroke="{DESIGN if i == 3 else DATA}" stroke-width="2"/>' for y in ys)
    tile("about-ml.svg", "Machine learning", "Studying advanced ML, computer vision and AI agents, with FastAPI and Flask.", art,
         "@keyframes sig{0%{stroke-dashoffset:.25}90%,100%{stroke-dashoffset:-1}}@keyframes n{0%,60%,100%{fill:#0B090A}25%{fill:#FF2E43}}.n{animation:n 2.4s linear infinite}.sig{stroke-dasharray:.25 2;stroke-dashoffset:.25;animation:sig 2.4s linear infinite}")

    # Team NovaX: people orbiting one build
    art = glow(206, 88, 150, "cool") + f'<circle cx="206" cy="90" r="58" fill="none" stroke="{WIRE}"/><circle class="pg" cx="206" cy="90" r="20" fill="none" stroke="{DATA}" stroke-width="2"/><circle class="pg" style="animation-delay:-1.5s" cx="206" cy="90" r="20" fill="none" stroke="{DATA}" stroke-width="2"/><g class="orb">'
    for i in range(5):
        a = math.tau * i / 5 - math.pi / 2
        x, y = 206 + 58 * math.cos(a), 90 + 58 * math.sin(a)
        art += f'<path d="M206 90L{x:.1f} {y:.1f}" stroke="{WIRE}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{12 if i == 0 else 9}" fill="{DESIGN if i == 0 else LIFT}" stroke="{DESIGN if i == 0 else DATA}" stroke-width="2"/>'
    art += f'</g><rect x="186" y="70" width="40" height="40" rx="10" fill="{CARD}" stroke="{DATA}" stroke-width="2"/><path d="M198 84l-6 6 6 6M214 84l6 6-6 6" fill="none" stroke="{TEXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    tile("about-team.svg", "Hackathons", "Led Team NovaX, and built NETRA, a hardware project.", art,
         "@keyframes o{to{transform:rotate(360deg)}}.orb{transform-origin:206px 90px;animation:o 12s linear infinite}@keyframes pg{from{r:20px;opacity:.9}to{r:86px;opacity:0}}.pg{animation:pg 3s ease-out infinite}")

    # Collaboration: two shapes that fit
    art = f'''
<path class="l" d="M110 48h86v26a16 16 0 0 1 0 32v26h-86z" fill="{DATA}" stroke="{DATA}" stroke-width="2" stroke-linejoin="round"/>
<path class="r" d="M302 48h-106v26a16 16 0 0 1 0 32v26h106z" fill="#14090B" stroke="#14090B" stroke-width="2" stroke-linejoin="round"/>'''
    tile("about-collab.svg", "Open to collaborate", "AI/ML apps, SaaS, IoT and open source. Glad of help with backends and deployment.", art,
         "@keyframes l{0%,15%,100%{transform:translateX(-40px)}45%,75%{transform:none}}@keyframes r{0%,15%,100%{transform:translateX(40px)}45%,75%{transform:none}}"
         ".l{animation:l 3.6s ease-in-out infinite}.r{animation:r 3.6s ease-in-out infinite}", theme="white")


# --------------------------------------------------------------- stack
STACK = [
    ("stack-frontend.svg", "Frontend and mobile", ["JavaScript", "TypeScript", "Next.js", "HTML", "Flutter", "Dart"]),
    ("stack-backend.svg", "Backend and data", ["Python", "Node.js", "FastAPI", "Django", "Flask", "Express", "MongoDB", "Supabase", "Java", "C"]),
    ("stack-ml.svg", "Machine learning", ["PyTorch", "TensorFlow", "scikit-learn", "NumPy", "pandas", "SciPy", "Matplotlib", "R"]),
    ("stack-cloud.svg", "Cloud and design", ["Vercel", "Netlify", "Firebase", "Figma", "Canva"]),
]


def stack():
    icons = load("icons.json")
    for pair in ((STACK[0], STACK[3]), (STACK[1], STACK[2])):
        drawn = []
        for name, title, tools in pair:
            x, y, out = 24, 66, ""
            for t in tools:
                icon = icons.get(t)
                w = width(t, 15, "strong") + (52 if icon else 28)
                if x + w > HALF - 20:
                    x, y = 24, y + 46
                lit = f'style="animation-delay:{tools.index(t) * .4:.1f}s;animation-duration:{len(tools) * .4 + .8:.1f}s"'
                out += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" rx="10" fill="{CARD}" stroke="{LINE}"/><rect class="on" {lit} x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" rx="10" fill="#E5172F" opacity="0"/>'
                if icon:
                    out += f'<path class="ic" {lit} transform="translate({x + 13:.1f} {y + 10.5}) scale(.7083)" fill="{DATA}" d="{icon}"/>'
                out += text(x + (38 if icon else 14), y + 24.5, t, 15, "strong")
                x += w + 8
            drawn.append((name, title, tools, out, y + 38 + 24))
        h = max(d[4] for d in drawn)
        for name, title, tools, out, _ in drawn:
            body = glow(HALF - 30, 0, 200, "cool") + text(24, 42, title, 20, "display") + out
            save(name, card(HALF, h, body, f"{title}: {', '.join(tools)}",
                 "@keyframes on{0%,22%,100%{opacity:0}6%,14%{opacity:1}}.on{animation:on 4s linear infinite}@keyframes ic{0%,22%,100%{fill:#FF2E43}6%,14%{fill:#FFF}}.ic{animation:ic 4s linear infinite}"))


# ------------------------------------------------------------ projects
def projects():
    # Delta: one prediction feeding the next
    def chain(x, y, w=112, gap=36):
        """Three stages, each feeding the next. (x, y) is the top left corner."""
        out, step = "", w + gap
        for i, (label, sub) in enumerate([("Trip", "input"), ("Mileage", "stage one"), ("Fare", "stage two")]):
            cx = x + i * step + w / 2
            if i:
                line = f'd="M{x + i * step - gap} {y + 39}h{gap}"'
                out += f'<path {line} stroke="#FF8A94" stroke-width="2"/><path class="p" style="animation-delay:{i * .9 - .5:.1f}s" pathLength="1" {line} stroke="#FFF" stroke-width="5" stroke-linecap="round"/>'
            out += (f'<rect class="st" style="animation-delay:{i * .9}s" x="{x + i * step}" y="{y}" width="{w}" height="78" rx="12" fill="{CARD}" stroke="#FFF" stroke-width="2"/>'
                    + text(cx, y + 35, label, 18, "display", anchor="middle") + text(cx, y + 58, sub, 14, fill=MUTED, anchor="middle"))
        return out
    css = "@keyframes p{0%{stroke-dashoffset:.5}50%,100%{stroke-dashoffset:-1}}.p{stroke-dasharray:.5 2;stroke-dashoffset:.5;animation:p 2.7s ease-in-out infinite}@keyframes st{0%,45%,100%{fill:#0B090A;transform:none}15%{fill:#5E0412;transform:translateY(-7px)}}.st{animation:st 2.7s ease-in-out infinite}"
    copy = "Predicts mileage, then uses that prediction to estimate the trip fare, in one chained ML pipeline."
    labels = ["Machine learning", "Chained pipeline"]
    body = (chain(400, 86) + text(28, 74, "Delta", 34, "display")
            + paragraph(28, 110, copy, 17, 320, fill="#FFE3E6") + tags(28, 196, labels))
    save("project-delta.svg", card(FULL, 250, body, f"Delta. {copy}", css, theme="red"))
    ptile("project-delta-small.svg", "Delta", copy, chain(24, 54, 100, 32), labels, css, "red")

    # PlanSphere: three event passes
    art = glow(206, 90, 180, "warm")
    for i, (label, rot, x, tint) in enumerate([("Conference", -8, 94, DATA), ("Sports", 8, 318, DATA), ("Fest", 0, 206, DESIGN)]):
        art += (f'<g transform="translate({x} {92 - (8 if i == 2 else 0)}) rotate({rot})"><g class="k" style="animation-delay:{-i * .8}s"><path d="M-52 -56h104v78a7 7 0 0 0 0 14v20h-104v-20a7 7 0 0 0 0 -14z" fill="{CARD}" stroke="{tint}" stroke-width="1.5"/>'
                f'<path d="M-42 29H42" stroke="{WIRE}" stroke-width="1.5" stroke-dasharray="4 4"/><circle cy="-24" r="13" fill="{tint}" opacity=".9"/>'
                + text(0, 11, label, 15, "strong", anchor="middle") + "</g></g>")
    ptile("project-plansphere.svg", "PlanSphere", "A platform for running college events: conferences, fests and sports.", art, ["Events", "Web platform"],
          "@keyframes k{0%,100%{transform:translateY(7px) rotate(-3deg)}50%{transform:translateY(-9px) rotate(3deg)}}.k{animation:k 2.8s ease-in-out infinite}")

    # Durgazoid: still being drawn
    art = glow(206, 90, 170, "cool")
    for i, r in enumerate((62, 44, 26)):
        pts = " ".join(f"{206 + r * math.cos(math.tau * k / 6 + i * .5):.1f},{92 + r * math.sin(math.tau * k / 6 + i * .5):.1f}" for k in range(6))
        art += (f'<polygon points="{pts}" fill="none" stroke="{WIRE}" stroke-width="2"/>'
                f'<polygon class="d" style="animation-delay:{i * .5}s" pathLength="1" points="{pts}" fill="none" stroke="{DESIGN if i == 1 else DATA}" stroke-width="2"/>')
    art = art.replace("<polygon", '<g class="sp"><polygon', 1) + "</g>"
    ptile("project-durgazoid.svg", "Durgazoid", "In active development. More to share once it’s ready.", art, ["In progress"],
          "@keyframes d{0%{stroke-dashoffset:1}60%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}.d{stroke-dasharray:1;animation:d 4s ease-in-out infinite}@keyframes sp{to{transform:rotate(360deg)}}.sp{transform-origin:206px 92px;animation:sp 14s linear infinite}")

    # Freelancer delivery: a file handed across
    def pane(x, tint):
        return (f'<rect x="{x}" y="36" width="116" height="112" rx="12" fill="{CARD}" stroke="{WIRE}"/><circle cx="{x + 22}" cy="58" r="8" fill="{tint}"/>'
                f'<rect x="{x + 38}" y="54" width="56" height="8" rx="4" fill="{FAINT}"/>')
    art = glow(206, 90, 180, "cool") + pane(70, DATA) + pane(226, DESIGN) + (
        f'<path d="M186 108H226" stroke="{WIRE}" stroke-width="2" stroke-dasharray="4 4"/>'
        f'<rect x="248" y="80" width="72" height="54" rx="8" fill="none" stroke="{WIRE}" stroke-width="1.5" stroke-dasharray="4 4"/>'
        f'<g class="f"><rect x="248" y="80" width="72" height="54" rx="8" fill="{LIFT}" stroke="{DATA}" stroke-width="1.5"/>'
        f'<path d="M272 108l8 8 16-17" fill="none" stroke="{DESIGN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')
    ptile("project-freelance.svg", "Freelancer delivery", "A project-delivery workflow built for freelancers.", art, ["Workflow"],
          "@keyframes f{0%,15%{transform:translateX(-156px)}45%,85%{transform:none;opacity:1}95%{transform:none;opacity:0}96%{transform:translateX(-156px);opacity:0}100%{transform:translateX(-156px);opacity:1}}.f{animation:f 3.6s ease-in-out infinite}")

    # QR catalog: a real code that opens the GitHub profile
    rows = load("qr.json")
    n = len(rows)
    s = 116 / n
    d = "".join(f"M{148 + x * s:.2f} {34 + y * s:.2f}h{s:.2f}v{s:.2f}h-{s:.2f}z" for y, r in enumerate(rows) for x, c in enumerate(r) if c == "1")
    art = glow(206, 90, 180, "warm") + f'<rect x="138" y="24" width="136" height="136" rx="12" fill="{TEXT}"/><path d="{d}" fill="{CARD}" shape-rendering="crispEdges"/><rect class="sc" x="130" y="26" width="152" height="4" rx="2" fill="{DATA}"/>'
    ptile("project-qr.svg", "QR catalog", "An open-source tool that puts a catalog behind a QR code.", art, ["Open source"],
          "@keyframes sc{0%,100%{transform:none}50%{transform:translateY(128px)}}.sc{animation:sc 2.8s ease-in-out infinite}")


def tags(x, y, labels):
    out = ""
    for t in labels:
        w = width(t, 14, "strong") + 22
        out += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="8" fill="{LIFT}" stroke="{LINE}"/>' + text(x + 11, y + 19, t, 14, "strong", MUTED)
        x += w + 8
    return out


def ptile(name, title, copy, art, labels, css="", theme="dark"):
    _, _, _, ink, soft, _ = THEMES[theme]
    h = 322
    body = art + text(24, 204, title, 26, "display", ink) + paragraph(24, 232, copy, 15, HALF - 48, fill=soft) + tags(24, h - 48, labels)
    save(name, card(HALF, h, body, f"{title}. {copy}", css, theme=theme))


# ------------------------------------------------------------- connect
def connect():
    for name, label, tint in [("linkedin", "LinkedIn", DATA), ("email", "Email", DESIGN), ("instagram", "Instagram", DESIGN),
                              ("stackoverflow", "Stack Overflow", DATA), ("coffee", "Buy me a coffee", DESIGN)]:
        w = round(width(label, 16, "strong") + 52)
        save(f"link-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="46" viewBox="0 0 {w} 46" role="img" aria-label="{label}">
<rect x=".5" y=".5" width="{w - 1}" height="45" rx="22.5" fill="{"#D5122A" if tint == DATA else CARD}" stroke="{DATA}"/><style>@keyframes z{{from{{r:4px;opacity:1}}to{{r:14px;opacity:0}}}}.z{{animation:z 1.8s ease-out infinite}}</style><circle class="z" cx="22" cy="23" r="4" fill="#FFF"/><circle cx="22" cy="23" r="4.5" fill="#FFF"/>{text(36, 28.5, label, 16, "strong")}</svg>
''')


if __name__ == "__main__":
    hero("hero.svg", FULL, 6, 50, 48, 28, (28, 19))
    hero("hero-small.svg", HALF, 2.8, 36, 34, 22, (22, 16))
    ticker()
    headings()
    bento()
    stack()
    projects()
    connect()
