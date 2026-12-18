"""Hero for the viz page (snap-state-map-viz): words on the left, the 2025 state map on the right. 1680x1080.

Run from the repo root: .venv/bin/python scripts/hero_viz.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path.home() / ".claude/d4tp-process/fonts"
D = ROOT / "posts/2025-snap-state-map-viz/images"
W, H = 1680, 1080
BLUE, TEXT, MUTED, RULE = "#0b5cab", "#15181c", "#555d67", "#dde1e5"

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f = lambda name, size: ImageFont.truetype(str(FONTS / name), size)

# The map, trimmed of its margins (hero-source), on the right.
m = Image.open(D / "snap-state-map-viz-hero-source.png").convert("RGB")
mw = 860; m = m.resize((mw, round(m.height * mw / m.width)), Image.LANCZOS)
img.paste(m, (W - mw - 130, (H - m.height) // 2))

# The words on the left.
x, y = 140, 300
d.rectangle([x, y, x + 64, y + 8], fill=BLUE); y += 40
d.text((x, y), "INTERACTIVE MAP", font=f("Inter-SemiBold.ttf", 30), fill=BLUE); y += 62
for line in ["SNAP coverage", "of people in or", "near poverty"]:
    d.text((x, y), line, font=f("SchibstedGrotesk-Bold.ttf", 64), fill=TEXT); y += 76
y += 26
for line in ["Every state and county,", "2003 to 2026"]:
    d.text((x, y), line, font=f("Inter-Regular.ttf", 36), fill=MUTED); y += 48
d.text((x, H - 110), "Data 4 The People", font=f("Inter-SemiBold.ttf", 28), fill=TEXT)

img.save(D / "snap-state-map-viz-hero-1680x1080.png")
print("wrote", D / "snap-state-map-viz-hero-1680x1080.png", img.size)
