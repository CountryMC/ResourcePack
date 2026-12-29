#!/usr/bin/env python3
"""Extract the five supplied notice icons and correct screenshot dimming."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'design/notice-icons'
ICONS = [
    ('notice_red', 7, '\ue102', 'Ꮄ'),
    ('notice_orange', 35, '\ue103', 'Ꮅ'),
    ('notice_green', 63, '\ue10c', 'Ꮆ'),
    ('notice_question', 91, '\ue10d', 'Ꮇ'),
    ('notice_blue', 119, '\ue104', 'Ꮈ'),
]
# Restore panel brightness while preserving hues, shading and dark symbols.
BRIGHTNESS_GAIN = 1.65


def main():
    source = Image.open(SOURCE / 'reference-five.png').convert('RGBA')
    font_path = ROOT / 'assets/minecraft/font/default.json'
    font = json.loads(font_path.read_text(encoding='utf-8'))
    preview = Image.new('RGBA', (102, 20), '#29252f')
    for index, (name, x, legacy, alias) in enumerate(ICONS):
        icon = source.crop((x, 9, x + 27, 34))
        mask = Image.new('L', icon.size)
        # Exclude adjacent objects above and below the square notice tiles.
        ImageDraw.Draw(mask).polygon([
            (0, 0), (23, 0), (23, 2), (26, 2),
            (26, 24), (24, 24), (24, 23), (0, 23),
        ], fill=255)
        icon.putalpha(mask)
        icon = icon.crop(icon.getbbox()).resize((16, 16), Image.NEAREST)
        icon.putdata([
            (*[min(255, round(channel * BRIGHTNESS_GAIN)) for channel in (r, g, b)], a)
            for r, g, b, a in icon.getdata()
        ])
        assert icon.getbbox() == (0, 0, 16, 16)
        icon.save(ROOT / f'assets/minecraft/textures/icons/{name}.png')
        preview.alpha_composite(icon, (index * 20 + 2, 2))
        file = f'minecraft:icons/{name}.png'
        existing = next((p for p in font['providers'] if p.get('file') == file), None)
        metrics = {'ascent': 10, 'height': 12}
        if existing:
            metrics = {key: existing[key] for key in metrics}
        for char in (legacy, alias):
            registrations = [p for p in font['providers']
                             if char in ''.join(p.get('chars', []))]
            if registrations:
                assert all(p.get('file') == file for p in registrations), char
            else:
                font['providers'].append({
                    'type': 'bitmap', 'file': file, **metrics, 'chars': [char],
                })
    font_path.write_text(json.dumps(font, ensure_ascii=False, indent=2) + '\n',
                         encoding='utf-8')
    preview.resize((816, 160), Image.NEAREST).save(SOURCE / 'preview-five.png')


if __name__ == '__main__':
    main()
