#!/usr/bin/env python3
"""Expand the mayor icon artwork to fill its 18×18 canvas."""
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
for name in ('mayor', 'co-mayor'):
    icon = Image.open(root / 'design/mayor-icons' / f'{name}.png').convert('RGBA')
    icon = icon.crop(icon.getbbox()).resize((18, 15), Image.LANCZOS)
    canvas = Image.new("RGBA", (18, 18))
    canvas.alpha_composite(icon, (0, 1))
    icon = canvas
    icon.save(root / 'assets/minecraft/textures/icons' / f'{name}.png')
