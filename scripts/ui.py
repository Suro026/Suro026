"""Shared drawing helpers for the profile cards. Standard library only.

Text is drawn as outlines from glyphs.json, so the cards look the same on every
device: GitHub shows them as images, and images can't load web fonts.
"""
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# Red, white and black.
CARD, LIFT, LINE = "#0B090A", "#1A1214", "#3A2A2E"
TEXT, MUTED, FAINT = "#FFFFFF", "#BDB1B4", "#75666A"
DATA, DESIGN = "#FF2E43", "#FFFFFF"
# face top, face bottom, edge, title, copy, beam
THEMES = {
    "dark": ("#1A1113", CARD, LINE, TEXT, MUTED, DATA),
    "red": ("#E5172F", "#A3081D", "#FF6B7A", "#FFFFFF", "#FFE3E6", "#FFFFFF"),
    "white": ("#FFFFFF", "#F0E6E7", "#FFFFFF", "#14090B", "#5C4A4E", DATA),
}

with open(os.path.join(HERE, "glyphs.json"), encoding="utf-8") as _f:
    FONTS = json.load(_f)


def _pens(s, font):
    f, pen, prev = FONTS[font], 0, ""
    for c in s:
        if c not in f["glyphs"]:
            c = "-"
        pen += f["kern"].get(prev + c, 0)
        yield pen, f["glyphs"][c]
        pen += f["glyphs"][c][0]
        prev = c
    yield pen, None


def width(s, size, font="body"):
    return list(_pens(s, font))[-1][0] * size / 1000


def text(x, y, s, size, font="body", fill=TEXT, anchor="start", attrs=""):
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * width(s, size, font)
    d = "".join(f"M{p + g[1]} {g[2]}{g[3]}" for p, g in _pens(s, font) if g and g[3])
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 1000:g})" fill="{fill}" d="{d}" {attrs}/>'


def wrap(s, size, max_w, font="body"):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, size, font) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def paragraph(x, y, s, size, max_w, leading=1.45, fill=MUTED):
    return "".join(text(x, y + i * size * leading, ln, size, fill=fill)
                   for i, ln in enumerate(wrap(s, size, max_w)))


def card(w, h, body, title, css="", defs="", theme="dark"):
    """A panel with a light that keeps running around its edge. `title` is the accessible name."""
    top, bottom, edge, _, _, beam = THEMES[theme]
    pace, start = 5 + (w + h) / 400, -(sum(map(ord, title)) % 50) / 10
    ring = f'x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17" fill="none" pathLength="100"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, quote=True)}">
<title>{escape(title)}</title>
<defs>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".8" stop-color="{bottom}"/></linearGradient>
<radialGradient id="cool"><stop offset="0" stop-color="{DATA}" stop-opacity=".34"/><stop offset="1" stop-color="{DATA}" stop-opacity="0"/></radialGradient>
<radialGradient id="warm"><stop offset="0" stop-color="#FF8A94" stop-opacity=".2"/><stop offset="1" stop-color="#FF8A94" stop-opacity="0"/></radialGradient>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
{defs}</defs>
<style>@keyframes beam{{to{{stroke-dashoffset:-100}}}}.beam{{animation:beam {pace:.1f}s linear {start}s infinite}}{css}</style>
<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#face)"/>
{body}
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="17.5" fill="none" stroke="{edge}"/>
<rect class="beam" {ring} stroke="{beam}" stroke-opacity=".3" stroke-width="7" stroke-dasharray="16 84"/>
<rect class="beam" {ring} stroke="{beam}" stroke-width="2" stroke-dasharray="16 84"/>
</svg>
'''


def save(name, svg):
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
