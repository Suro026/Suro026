#!/usr/bin/env python3
"""Draw the vector README cards. Edit the text here, then run:

    python scripts/build_cards.py

The "What I do" and "Tools I use" cards are 3D renders: see scripts/render3d.
"""
import json
import os
import random

from ui import CARD, DATA, DESIGN, HERE, LINE, MUTED, TEXT, card, save, text, width, wrap

HALF, FULL = 412, 836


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
    # Black letters with a red band sweeping through them
    band = w * .55
    defs = (f'<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{band:.0f}" y2="{band * .25:.0f}">'
            f'<stop offset="0" stop-color="{TEXT}"/><stop offset=".35" stop-color="{DATA}"/><stop offset=".65" stop-color="{DATA}"/><stop offset="1" stop-color="{TEXT}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="{-band * 1.2:.0f} 0;{w * 1.1:.0f} 0" dur="5.5s" repeatCount="indefinite"/></linearGradient>')
    save(name, card(w, h, "\n".join(body),
         "Surajit Sadhukhan. I design interfaces and train the models behind them. "
         "UI/UX and graphic design intern at GROO Agri, studying CSE (AI and ML).", css, defs))


def ticker():
    """Tool names scrolling past in an endless band."""
    names = TOOLS
    x, one = 0, ""
    for i, t in enumerate(names):
        one += text(x, 39, t, 22, "display", "#FFFFFF" if i % 2 else "#FFD9DD") + f'<circle cx="{x + width(t, 22, "display") + 20:.1f}" cy="32" r="4" fill="#FFF"/>'
        x += width(t, 22, "display") + 40
    save("ticker.svg", card(FULL, 62, f'<g class="t">{one}<g transform="translate({x:.1f} 0)">{one}</g></g>', "Tools: " + ", ".join(names),
         f"@keyframes t{{to{{transform:translateX(-{x:.1f}px)}}}}.t{{animation:t 32s linear infinite}}", theme="red"))


def headings():
    for name, label in [("what", "What I do"), ("tools", "Tools I use"), ("activity", "GitHub activity")]:
        half = width(label, 32, "display") / 2 + 22
        lines = "".join(f'<path d="M{a} 34H{b}" stroke="{LINE}" stroke-width="2"/><path class="h" pathLength="1" d="M{a} 34H{b}" stroke="{DATA}" stroke-width="3" stroke-linecap="round"/>'
                        for a, b in ((round(206 - half), 6), (round(206 + half), 406)))
        # The label sits on its own red plate so it reads on GitHub's light and dark pages
        save(f"heading-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="412" height="68" viewBox="0 0 412 68" role="img" aria-label="{label}">
<style>@keyframes h{{0%{{stroke-dashoffset:.4}}70%,100%{{stroke-dashoffset:-1}}}}.h{{stroke-dasharray:.4 2;animation:h 2.6s ease-in-out infinite}}</style>
{lines}<rect x="{206 - half + 6:.1f}" y="8" width="{2 * half - 12:.1f}" height="52" rx="14" fill="#D5122A"/>{text(206, 45, label, 32, "display", "#FFF", anchor="middle")}</svg>
''')


TOOLS = ["JavaScript", "TypeScript", "Next.js", "Flutter", "Dart", "Python", "Node.js", "FastAPI", "Django", "Flask",
         "Express", "MongoDB", "Supabase", "PyTorch", "TensorFlow", "Firebase", "Figma", "Canva"]

# ------------------------------------------------------------- connect
def connect():
    for name, label, tint in [("linkedin", "LinkedIn", DATA), ("email", "Email", DESIGN), ("instagram", "Instagram", DESIGN),
                              ("stackoverflow", "Stack Overflow", DATA), ("coffee", "Buy me a coffee", DESIGN)]:
        w = round(width(label, 16, "strong") + 52)
        ink = "#FFF" if tint == DATA else DATA
        save(f"link-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="46" viewBox="0 0 {w} 46" role="img" aria-label="{label}">
<rect x=".5" y=".5" width="{w - 1}" height="45" rx="22.5" fill="{"#D5122A" if tint == DATA else CARD}" stroke="{DATA}"/><style>@keyframes z{{from{{r:4px;opacity:1}}to{{r:14px;opacity:0}}}}.z{{animation:z 1.8s ease-out infinite}}</style><circle class="z" cx="22" cy="23" r="4" fill="{ink}"/><circle cx="22" cy="23" r="4.5" fill="{ink}"/>{text(36, 28.5, label, 16, "strong", "#FFF" if tint == DATA else TEXT)}</svg>
''')


if __name__ == "__main__":
    hero("hero.svg", FULL, 6, 50, 48, 28, (28, 19))
    hero("hero-small.svg", HALF, 2.8, 36, 34, 22, (22, 16))
    ticker()
    headings()
    connect()
