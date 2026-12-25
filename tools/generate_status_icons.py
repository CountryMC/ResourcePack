#!/usr/bin/env python3
"""Extract the status glyph artwork from the supplied reference image."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
source = Image.open(ROOT / 'design/status-icons/reference.png').convert('RGBA')
background = source.getpixel((0, 0))[:3]
output = ROOT / 'assets/minecraft/textures/icons'

# Equal-sized crops preserve the reference's relative scale and vertical alignment.
for name, box in {'check': (14, 9, 64, 59), 'cross': (76, 9, 126, 59)}.items():
    icon = source.crop(box)
    pixels = icon.load()
    for y in range(icon.height):
        for x in range(icon.width):
            r, g, b, a = pixels[x, y]
            if max(abs(r-background[0]), abs(g-background[1]), abs(b-background[2])) < 12:
                pixels[x, y] = (0, 0, 0, 0)
    icon.save(output / f'{name}.png')
