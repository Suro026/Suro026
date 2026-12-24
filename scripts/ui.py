"""Shared drawing helpers for the profile cards. Standard library only.

Text is drawn as outlines from glyphs.json, so the cards look the same on every
device: GitHub shows them as images, and images can't load web fonts.
"""
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# Periwinkle marks data and machine learning, peach marks design and people.
CARD, LIFT, LINE = "#0B0D12", "#12151D", "#262B38"
TEXT, MUTED, FAINT = "#F3F4F8", "#A3ABBD", "#5A6376"
DATA, DESIGN = "#8EA2FF", "#FFB08A"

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


def card(w, h, body, title, css="", defs=""):
    """A dark, softly top-lit panel. `title` is the accessible name."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, quote=True)}">
<title>{escape(title)}</title>
<defs>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LIFT}"/><stop offset=".7" stop-color="{CARD}"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B4256"/><stop offset=".5" stop-color="{LINE}"/></linearGradient>
<linearGradient id="duo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{DATA}"/><stop offset="1" stop-color="{DESIGN}"/></linearGradient>
<radialGradient id="cool"><stop offset="0" stop-color="{DATA}" stop-opacity=".22"/><stop offset="1" stop-color="{DATA}" stop-opacity="0"/></radialGradient>
<radialGradient id="warm"><stop offset="0" stop-color="{DESIGN}" stop-opacity=".18"/><stop offset="1" stop-color="{DESIGN}" stop-opacity="0"/></radialGradient>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
{defs}</defs>
<style>{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#face)"/>
{body}
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="17.5" fill="none" stroke="url(#edge)"/>
</svg>
'''


def save(name, svg):
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
