"""Draws the SAFeBoard home screen icons into public/icons.

Run once after a logo change: python3 scripts/make-icons.py
Colours mirror --sb-ink and --sb-surface in src/shell/tokens.css.
"""
import glob
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "icons"
FONT = glob.glob(str(ROOT / "node_modules/@fontsource-variable/outfit/files/outfit-latin-wght-normal.woff2"))[0]
INK = (11, 11, 11, 255)
SURFACE = (252, 252, 251, 255)


def draw(size, radius, letter_share):
    scale = 4  # draw large, then shrink for smooth edges
    big = size * scale
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, big - 1, big - 1), radius=int(big * radius), fill=INK)
    font = ImageFont.truetype(FONT, int(big * letter_share))
    font.set_variation_by_axes([700])
    d.text((big / 2, big / 2), "S", font=font, fill=SURFACE, anchor="mm")
    return img.resize((size, size), Image.LANCZOS)


OUT.mkdir(parents=True, exist_ok=True)
# "any" icons: rounded square, like the logo in the page header.
draw(192, 0.22, 0.62).save(OUT / "icon-192.png", optimize=True)
draw(512, 0.22, 0.62).save(OUT / "icon-512.png", optimize=True)
# Maskable icon: full square, letter inside the 80% safe zone.
draw(512, 0, 0.46).save(OUT / "icon-maskable-512.png", optimize=True)
# iOS rounds the corners itself and shows transparency as black.
draw(180, 0, 0.56).convert("RGB").save(OUT / "apple-touch-icon.png", optimize=True)
