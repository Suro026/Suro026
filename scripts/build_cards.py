#!/usr/bin/env python3
"""Draw the static README cards. Edit the text here, then run:

    python scripts/build_cards.py
"""
import json
import math
import os
import random

from ui import (CARD, DATA, DESIGN, FAINT, HERE, LIFT, LINE, MUTED, TEXT,
                card, paragraph, save, text, width, wrap)

HALF, FULL = 412, 836
WIRE = "#434B62"  # line art inside the pictures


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
    """Scattered data points settle into the name, then a design frame selects it."""
    rnd = random.Random(26)
    dots = load("name_dots.json")
    groups = [[] for _ in range(64)]
    for x, y, v in dots:
        groups[rnd.randrange(64)].append((ox + x * pitch, oy + y * pitch, (0.7 + 2.0 * v) * pitch / 6))
    css = ["@keyframes in{from{transform:translate(var(--x),var(--y));opacity:.12}}",
           ".g{animation:in 1.9s cubic-bezier(.16,1,.3,1) both}",
           "@keyframes draw{from{stroke-dashoffset:1}}@keyframes show{from{opacity:0}}",
           ".frame{stroke-dasharray:1;animation:draw .9s ease-in-out 1.7s both}",
           ".late{animation:show .4s ease-out 2.5s both}",
           "@keyframes arrive{from{transform:translate(70px,60px);opacity:0}}",
           ".cur{animation:arrive .9s cubic-bezier(.16,1,.3,1) 2.3s both}"]
    body = [glow(w * .2, 60, 330, "cool"), glow(w * .84, 300, 330, "warm"), '<g fill="url(#name)">']
    for g in groups:
        d = "".join(f"M{x - r:.1f} {y}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0" for x, y, r in g)
        body.append(f'<path class="g" style="--x:{rnd.randint(-330, 330)}px;--y:{rnd.randint(-190, 230)}px;'
                    f'animation-delay:{rnd.random() * .45:.2f}s" d="{d}"/>')
    body.append("</g>")
    x0, y0 = inset, inset
    x1 = ox + max(d[0] for d in dots) * pitch + (ox - inset)
    y1 = oy + max(d[1] for d in dots) * pitch + (ox - inset)
    body.append(f'<rect class="frame" pathLength="1" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{DESIGN}" stroke-width="1.5"/>')
    body.append('<g class="late">' + "".join(
        f'<rect x="{x - 4.5}" y="{y - 4.5}" width="9" height="9" fill="{CARD}" stroke="{DESIGN}" stroke-width="1.5"/>'
        for x in (x0, x1) for y in (y0, y1)) + "</g>")
    body.append(cursor(x1 + 3, y1 + 3, cls="cur"))
    y = y1 + sizes[0] * 2
    for size, font, fill, copy in ((sizes[0], "display", TEXT, "I design interfaces and train the models behind them."),
                                   (sizes[1], "body", MUTED, "UI/UX and graphic design intern at GROO Agri. Studying CSE (AI & ML).")):
        for line in wrap(copy, size, w - 2 * inset, font):
            body.append(text(inset, y, line, size, font, fill))
            y += size * 1.3
        y += 6
    defs = (f'<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="{ox}" y1="0" x2="{x1}" y2="{y1 * .5:.0f}">'
            f'<stop offset="0" stop-color="{DATA}"/><stop offset=".5" stop-color="#E4E0FF"/><stop offset="1" stop-color="{DESIGN}"/></linearGradient>')
    save(name, card(w, round(y + 6), "\n".join(body),
         "Surajit Sadhukhan. I design interfaces and train the models behind them. "
         "UI/UX and graphic design intern at GROO Agri, studying CSE (AI and ML).", "".join(css), defs))


# --------------------------------------------------------------- bento
def tile(name, title, copy, art, css="", w=HALF, h=272):
    body = art + text(24, h - 72, title, 22, "display") + paragraph(24, h - 44, copy, 15, w - 48)
    save(name, card(w, h, body, f"{title}. {copy}", css))


def bento():
    # Design: a frame being resized by a cursor
    art = glow(206, 80, 170, "warm") + f'''
<rect x="92" y="34" width="228" height="112" rx="10" fill="{CARD}" stroke="{WIRE}"/>
<rect x="108" y="50" width="62" height="80" rx="6" fill="{DESIGN}" opacity=".9"/>
<rect x="184" y="52" width="96" height="10" rx="5" fill="{TEXT}"/>
<rect x="184" y="72" width="118" height="7" rx="3.5" fill="{FAINT}"/><rect x="184" y="86" width="84" height="7" rx="3.5" fill="{FAINT}"/>
<g class="btn"><rect x="184" y="106" width="70" height="24" rx="12" fill="{DATA}"/></g>
<rect class="sel" x="178" y="100" width="82" height="36" fill="none" stroke="{DESIGN}" stroke-width="1.5"/>''' + cursor(262, 138, TEXT, "c")
    tile("about-design.svg", "Design", "UI/UX and graphic design at GROO Agri, working in Figma and Canva.", art,
         "@keyframes c{0%,20%{transform:translate(60px,-70px)}45%,80%{transform:none}100%{transform:translate(60px,-70px)}}.c{animation:c 7s ease-in-out infinite}"
         "@keyframes s{0%,40%{opacity:0}46%,80%{opacity:1}86%,100%{opacity:0}}.sel{animation:s 7s linear infinite}")

    # ML: a small network with signals moving through it
    cols = [(112, [50, 90, 130]), (180, [34, 71, 109, 146]), (248, [34, 71, 109, 146]), (312, [70, 110])]
    edges = [((xa, ya), (xb, yb)) for (xa, la), (xb, lb) in zip(cols, cols[1:]) for ya in la for yb in lb]
    art = glow(206, 80, 170, "cool") + f'<path d="{"".join(f"M{a[0]} {a[1]}L{b[0]} {b[1]}" for a, b in edges)}" stroke="{WIRE}" stroke-opacity=".7" fill="none"/>'
    for i, path in enumerate(([50, 71, 34, 70], [90, 109, 71, 110], [130, 146, 109, 70])):
        d = "M" + "L".join(f"{c[0]} {y}" for c, y in zip(cols, path))
        art += f'<path class="sig" style="animation-delay:{i * 1.1}s" pathLength="1" d="{d}" stroke="{DATA}" stroke-width="2" fill="none"/>'
    for i, (x, ys) in enumerate(cols):
        art += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{CARD}" stroke="{DESIGN if i == 3 else DATA}" stroke-width="2"/>' for y in ys)
    tile("about-ml.svg", "Machine learning", "Studying advanced ML, computer vision and AI agents, with FastAPI and Flask.", art,
         "@keyframes sig{0%{stroke-dashoffset:.25}60%,100%{stroke-dashoffset:-1}}.sig{stroke-dasharray:.25 2;stroke-dashoffset:.25;animation:sig 3.3s ease-in-out infinite}")

    # Team NovaX: people orbiting one build
    art = glow(206, 88, 150, "cool") + f'<circle cx="206" cy="90" r="58" fill="none" stroke="{WIRE}"/><g class="orb">'
    for i in range(5):
        a = math.tau * i / 5 - math.pi / 2
        x, y = 206 + 58 * math.cos(a), 90 + 58 * math.sin(a)
        art += f'<path d="M206 90L{x:.1f} {y:.1f}" stroke="{WIRE}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{12 if i == 0 else 9}" fill="{DESIGN if i == 0 else LIFT}" stroke="{DESIGN if i == 0 else DATA}" stroke-width="2"/>'
    art += f'</g><rect x="186" y="70" width="40" height="40" rx="10" fill="{CARD}" stroke="{DATA}" stroke-width="2"/><path d="M198 84l-6 6 6 6M214 84l6 6-6 6" fill="none" stroke="{TEXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    tile("about-team.svg", "Hackathons", "Led Team NovaX, and built NETRA, a hardware project.", art,
         "@keyframes o{to{transform:rotate(360deg)}}.orb{transform-origin:206px 90px;animation:o 40s linear infinite}")

    # Collaboration: two shapes that fit
    art = glow(150, 90, 130, "cool") + glow(262, 90, 130, "warm") + f'''
<path class="l" d="M110 48h86v26a16 16 0 0 1 0 32v26h-86z" fill="{DATA}" fill-opacity=".16" stroke="{DATA}" stroke-width="2" stroke-linejoin="round"/>
<path class="r" d="M302 48h-106v26a16 16 0 0 1 0 32v26h106z" fill="{DESIGN}" fill-opacity=".16" stroke="{DESIGN}" stroke-width="2" stroke-linejoin="round"/>'''
    tile("about-collab.svg", "Open to collaborate", "AI/ML apps, SaaS, IoT and open source. Glad of help with backends and deployment.", art,
         "@keyframes l{0%,15%,100%{transform:translateX(-22px)}45%,75%{transform:none}}@keyframes r{0%,15%,100%{transform:translateX(22px)}45%,75%{transform:none}}"
         ".l{animation:l 6s ease-in-out infinite}.r{animation:r 6s ease-in-out infinite}")


# --------------------------------------------------------------- stack
STACK = [
    ("stack-frontend.svg", "Frontend and mobile", DESIGN, ["JavaScript", "TypeScript", "Next.js", "HTML", "Flutter", "Dart"]),
    ("stack-backend.svg", "Backend and data", DATA, ["Python", "Node.js", "FastAPI", "Django", "Flask", "Express", "MongoDB", "Supabase", "Java", "C"]),
    ("stack-ml.svg", "Machine learning", DATA, ["PyTorch", "TensorFlow", "scikit-learn", "NumPy", "pandas", "SciPy", "Matplotlib", "R"]),
    ("stack-cloud.svg", "Cloud and design", DESIGN, ["Vercel", "Netlify", "Firebase", "Figma", "Canva"]),
]


def stack():
    icons = load("icons.json")
    for pair in ((STACK[0], STACK[3]), (STACK[1], STACK[2])):
        drawn = []
        for name, title, tint, tools in pair:
            x, y, out = 24, 66, ""
            for t in tools:
                icon = icons.get(t)
                w = width(t, 15, "strong") + (52 if icon else 28)
                if x + w > HALF - 20:
                    x, y = 24, y + 46
                out += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" rx="10" fill="{CARD}" stroke="{LINE}"/>'
                if icon:
                    out += f'<path transform="translate({x + 13:.1f} {y + 10.5}) scale(.7083)" fill="{tint}" d="{icon}"/>'
                out += text(x + (38 if icon else 14), y + 24.5, t, 15, "strong")
                x += w + 8
            drawn.append((name, title, tint, tools, out, y + 38 + 24))
        h = max(d[5] for d in drawn)
        for name, title, tint, tools, out, _ in drawn:
            body = glow(HALF - 30, 0, 200, "warm" if tint == DESIGN else "cool") + text(24, 42, title, 20, "display") + out
            save(name, card(HALF, h, body, f"{title}: {', '.join(tools)}"))


# ------------------------------------------------------------ projects
def projects():
    # Delta: one prediction feeding the next
    def chain(x, y, w=112, gap=36):
        """Three stages, each feeding the next. (x, y) is the top left corner."""
        out, step = "", w + gap
        for i, (label, sub, tint) in enumerate([("Trip", "input", FAINT), ("Mileage", "stage one", DATA), ("Fare", "stage two", DESIGN)]):
            cx = x + i * step + w / 2
            if i:
                line = f'd="M{x + i * step - gap} {y + 39}h{gap}"'
                out += f'<path {line} stroke="{WIRE}" stroke-width="2"/><path class="p" style="animation-delay:{(i - 1) * .9}s" pathLength="1" {line} stroke="{tint}" stroke-width="3"/>'
            out += (f'<rect x="{x + i * step}" y="{y}" width="{w}" height="78" rx="12" fill="{CARD}" stroke="{tint}" stroke-width="1.5"/>'
                    + text(cx, y + 35, label, 18, "display", anchor="middle") + text(cx, y + 58, sub, 14, fill=MUTED, anchor="middle"))
        return out
    css = "@keyframes p{0%{stroke-dashoffset:.5}50%,100%{stroke-dashoffset:-1}}.p{stroke-dasharray:.5 2;stroke-dashoffset:.5;animation:p 2.8s ease-in-out infinite}"
    copy = "Predicts mileage, then uses that prediction to estimate the trip fare, in one chained ML pipeline."
    labels = ["Machine learning", "Chained pipeline"]
    body = (glow(480, 120, 240, "cool") + glow(740, 130, 200, "warm") + chain(400, 86) + text(28, 74, "Delta", 34, "display")
            + paragraph(28, 110, copy, 17, 320) + tags(28, 196, labels))
    save("project-delta.svg", card(FULL, 250, body, f"Delta. {copy}", css))
    ptile("project-delta-small.svg", "Delta", copy, glow(120, 90, 170, "cool") + glow(320, 90, 150, "warm") + chain(24, 54, 100, 32), labels, css)

    # PlanSphere: three event passes
    art = glow(206, 90, 180, "warm")
    for i, (label, rot, x, tint) in enumerate([("Conference", -8, 94, DATA), ("Sports", 8, 318, DATA), ("Fest", 0, 206, DESIGN)]):
        art += (f'<g transform="translate({x} {92 - (8 if i == 2 else 0)}) rotate({rot})"><path d="M-52 -56h104v78a7 7 0 0 0 0 14v20h-104v-20a7 7 0 0 0 0 -14z" fill="{CARD}" stroke="{tint}" stroke-width="1.5"/>'
                f'<path d="M-42 29H42" stroke="{WIRE}" stroke-width="1.5" stroke-dasharray="4 4"/><circle cy="-24" r="13" fill="{tint}" opacity=".9"/>'
                + text(0, 11, label, 15, "strong", anchor="middle") + "</g>")
    ptile("project-plansphere.svg", "PlanSphere", "A platform for running college events: conferences, fests and sports.", art, ["Events", "Web platform"])

    # Durgazoid: still being drawn
    art = glow(206, 90, 170, "cool")
    for i, r in enumerate((62, 44, 26)):
        pts = " ".join(f"{206 + r * math.cos(math.tau * k / 6 + i * .5):.1f},{92 + r * math.sin(math.tau * k / 6 + i * .5):.1f}" for k in range(6))
        art += (f'<polygon points="{pts}" fill="none" stroke="{WIRE}" stroke-width="2"/>'
                f'<polygon class="d" style="animation-delay:{i * .5}s" pathLength="1" points="{pts}" fill="none" stroke="{DESIGN if i == 1 else DATA}" stroke-width="2"/>')
    ptile("project-durgazoid.svg", "Durgazoid", "In active development. More to share once it’s ready.", art, ["In progress"],
          "@keyframes d{0%{stroke-dashoffset:1}60%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}.d{stroke-dasharray:1;animation:d 7s ease-in-out infinite}")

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
          "@keyframes f{0%,15%{transform:translateX(-156px)}45%,85%{transform:none;opacity:1}95%{transform:none;opacity:0}96%{transform:translateX(-156px);opacity:0}100%{transform:translateX(-156px);opacity:1}}.f{animation:f 6s ease-in-out infinite}")

    # QR catalog: a real code that opens the GitHub profile
    rows = load("qr.json")
    n = len(rows)
    s = 116 / n
    d = "".join(f"M{148 + x * s:.2f} {34 + y * s:.2f}h{s:.2f}v{s:.2f}h-{s:.2f}z" for y, r in enumerate(rows) for x, c in enumerate(r) if c == "1")
    art = glow(206, 90, 180, "warm") + f'<rect x="138" y="24" width="136" height="136" rx="12" fill="{TEXT}"/><path d="{d}" fill="{CARD}" shape-rendering="crispEdges"/>'
    ptile("project-qr.svg", "QR catalog", "An open-source tool that puts a catalog behind a QR code.", art, ["Open source"])


def tags(x, y, labels):
    out = ""
    for t in labels:
        w = width(t, 14, "strong") + 22
        out += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="8" fill="{LIFT}" stroke="{LINE}"/>' + text(x + 11, y + 19, t, 14, "strong", MUTED)
        x += w + 8
    return out


def ptile(name, title, copy, art, labels, css=""):
    h = 322
    body = art + text(24, 204, title, 24, "display") + paragraph(24, 232, copy, 15, HALF - 48) + tags(24, h - 48, labels)
    save(name, card(HALF, h, body, f"{title}. {copy}", css))


# ------------------------------------------------------------- connect
def connect():
    for name, label, tint in [("linkedin", "LinkedIn", DATA), ("email", "Email", DESIGN), ("instagram", "Instagram", DESIGN),
                              ("stackoverflow", "Stack Overflow", DATA), ("coffee", "Buy me a coffee", DESIGN)]:
        w = round(width(label, 16, "strong") + 52)
        save(f"link-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="46" viewBox="0 0 {w} 46" role="img" aria-label="{label}">
<rect x=".5" y=".5" width="{w - 1}" height="45" rx="22.5" fill="{LIFT}" stroke="#3B4256"/><circle cx="22" cy="23" r="4" fill="{tint}"/>{text(36, 28.5, label, 16, "strong")}</svg>
''')


if __name__ == "__main__":
    hero("hero.svg", FULL, 6, 50, 48, 28, (28, 19))
    hero("hero-small.svg", HALF, 2.8, 36, 34, 22, (22, 16))
    bento()
    stack()
    projects()
    connect()
