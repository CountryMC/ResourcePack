#!/usr/bin/env python3
"""Export three green ping signal bars at 16×16 using the saved pixel master."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'design/ping-icon'


def main():
    master = json.loads((SOURCE / 'signal-master.json').read_text())
    width, height = master['logical_size']
    icon = Image.new('RGBA', (width, height))
    draw = ImageDraw.Draw(icon)
    colors = master['colors']
    for left, top, right, bottom in master['bars']:
        draw.rectangle((left, top, right, bottom), fill=colors['face'])
        draw.line((right, top, right, bottom), fill=colors['right'])
        draw.line((left, top, right - 1, top), fill=colors['highlight'])
    scale = master['export_scale']
    icon = icon.resize((width * scale, height * scale), Image.NEAREST)
    # Keep the 16×16 cell and baseline; the visible signal is 12 pixels high.
    assert icon.size == (16, 16) and icon.getbbox() == (0, 4, 16, 16)
    icon.save(ROOT / 'assets/minecraft/textures/icons/ping.png')
    preview = Image.new('RGBA', (160, 192), '#29252f')
    preview.alpha_composite(icon.resize((128, 128), Image.NEAREST), (16, 16))
    preview.alpha_composite(icon, (72, 164))
    preview.save(SOURCE / 'preview.png')


if __name__ == '__main__':
    main()
