"""Draw the label (logo and name) for each keycap.

    npm i devicon simple-icons
    python keycaps.py NODE_MODULES OUT_DIR        (needs rsvg-convert)
"""
import base64
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ui import text, width  # noqa: E402

ROWS = {  # scene: (columns, tools)
    "frontend": (3, "JavaScript TypeScript Next.js HTML Flutter Dart"),
    "cloud": (3, "Vercel Netlify Firebase Figma Canva"),
    "backend": (5, "Python Node.js FastAPI Django Flask Express MongoDB Supabase Java C"),
    "mlkeys": (4, "PyTorch TensorFlow scikit-learn NumPy pandas SciPy Matplotlib R"),
}
FILE = {"Next.js": "nextjs", "HTML": "html5", "Node.js": "nodejs", "scikit-learn": "scikitlearn", "Django": "django-plain"}


def main(modules, out):
    os.makedirs(out, exist_ok=True)
    for scene, (cols, tools) in ROWS.items():
        kw = 372 / cols - 14  # key top in card pixels
        for i, t in enumerate(tools.split()):
            stem = FILE.get(t, t.lower())
            if t == "SciPy":
                with open(f"{modules}/simple-icons/icons/scipy.svg", encoding="utf-8") as f:
                    logo = f.read().replace("<svg", '<svg fill="#8CAAE6"', 1)
            else:
                folder, _, kind = stem.partition("-")
                with open(f"{modules}/devicon/icons/{folder}/{folder}-{kind or 'original'}.svg", encoding="utf-8") as f:
                    logo = f.read()
            open("/tmp/logo.svg", "w").write(logo)
            subprocess.run(["rsvg-convert", "-w", "400", "-h", "400", "-a", "/tmp/logo.svg", "-o", "/tmp/logo.png"], check=True)
            data = base64.b64encode(open("/tmp/logo.png", "rb").read()).decode()
            size = min(13.5, 13.5 * (kw - 5) / width(t, 13.5, "strong"))
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{kw * 6:.0f}" height="{64 * 6}" viewBox="0 0 {kw} 64">'
                   f'<image x="{kw / 2 - 17}" y="5" width="34" height="34" xlink:href="data:image/png;base64,{data}"/>'
                   + text(kw / 2, 56, t, size, "strong", "#14090B", "middle") + "</svg>")
            subprocess.run(["rsvg-convert", "-o", f"{out}/{scene}_{i}.png"], input=svg.encode(), check=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
