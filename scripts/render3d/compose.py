"""Put the rendered frames on the "What I do" and "Tools I use" cards and save them as animated WebP.

    python compose.py FRAMES_DIR [SCENE ...]        (needs Pillow and rsvg-convert)
"""
import glob
import io
import os
import subprocess
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ui import ASSETS, THEMES, paragraph, text  # noqa: E402

W, ART, SCALE, FRAME_MS = 412, 196, 2, 75
CARDS = [
    ("design", "about-design", "Design", "UI/UX and graphic design at GROO Agri, working in Figma and Canva.", "light"),
    ("ml", "about-ml", "Machine learning", "Studying advanced ML, computer vision and AI agents, with FastAPI and Flask.", "light"),
    ("laptop", "about-team", "Hackathons", "Led Team NovaX, and built NETRA, a hardware project.", "light"),
    ("puzzle", "about-collab", "Open to collaborate", "AI/ML apps, SaaS, IoT and open source. Glad of help with backends and deployment.", "red"),
    # tool cards: title on top, keyboard below
    ("frontend", "stack-frontend", "Frontend and mobile", None, "light"),
    ("cloud", "stack-cloud", "Cloud and design", None, "light"),
    ("backend", "stack-backend", "Backend and data", None, "light"),
    ("mlkeys", "stack-ml", "Machine learning", None, "light"),
]


def raster(body, defs="", H=290):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * SCALE}" height="{H * SCALE}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>{body}</svg>'
    return Image.open(io.BytesIO(subprocess.run(["rsvg-convert"], input=svg.encode(), capture_output=True, check=True).stdout)).convert("RGBA")


def compose(scene, name, title, copy, theme, src):
    top, bottom, edge, ink, soft, beam = THEMES[theme]
    H, art_y = (290, 0) if copy else (242, 44)

    def raster(body, defs=""):
        return globals()["raster"](body, defs, H)

    base = raster(f'<rect width="{W}" height="{H}" fill="url(#f)"/>',
                  f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".8" stop-color="{bottom}"/></linearGradient>')
    words = raster(text(24, H - 68, title, 24, "display", ink) + paragraph(24, H - 41, copy, 15, W - 48, fill=soft) if copy
                   else text(24, 40, title, 22, "display", ink))
    mask = raster(f'<rect width="{W}" height="{H}" rx="18" fill="#000"/>').getchannel("A")
    # fade the floor shadow out before it reaches the words
    fade = raster(f'<rect y="{art_y}" width="{W}" height="{ART}" fill="url(#g)"/>',
                  f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="{0 if art_y else 1}"/><stop offset=".12" stop-color="#000"/><stop offset=".86" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>').getchannel("A")
    files = sorted(glob.glob(os.path.join(src, f"{scene}_*.png")))
    around = 2 * (W - 2 + H - 2) - 34 * 4 + 2 * 3.14159 * 17
    out = []
    for i, f in enumerate(files):
        im = base.copy()
        art = Image.new("RGBA", im.size)
        art.paste(Image.open(f).convert("RGBA").resize((W * SCALE, ART * SCALE), Image.LANCZOS), (0, art_y * SCALE))
        a = Image.new("L", im.size)
        a.paste(art.getchannel("A"), (0, 0), fade)
        art.putalpha(a)
        im.alpha_composite(art)
        im.alpha_composite(words)
        # two lights, half a lap apart, so half a lap makes a seamless loop
        dash = around * .12
        ring = (f'x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="{beam}" '
                f'stroke-dasharray="{dash:.2f} {around / 2 - dash:.2f}" stroke-dashoffset="{-i / len(files) * around / 2:.2f}"')
        im.alpha_composite(raster(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{edge}"/>'
                                  f'<rect {ring} stroke-width="7" stroke-opacity=".3"/><rect {ring} stroke-width="2"/>'))
        im.putalpha(mask)
        out.append(im)
    path = os.path.join(ASSETS, name + ".webp")
    out[0].save(path, save_all=True, append_images=out[1:], duration=FRAME_MS, loop=0, quality=80, alpha_quality=90, method=4)
    print(name, len(files), "frames", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    for c in CARDS:
        if not sys.argv[2:] or c[0] in sys.argv[2:]:
            compose(*c, sys.argv[1])
