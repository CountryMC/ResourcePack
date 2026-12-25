#!/usr/bin/env python3
"""Extract the supplied notice icons and register their font characters."""
import json
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
source = Image.open(ROOT / 'design/notice-icons/reference.png').convert('RGBA')
icons = [source.crop((x, 1, x + 50, 51)) for x in (1, 51, 101)]

# Replace the orange question mark with the reference's white exclamation mark.
red, orange, blue = icons
for y in range(12, 39):
    fill = orange.getpixel((11, y))
    for x in range(15, 32):
        orange.putpixel((x, y), fill)
        r, g, b, a = red.getpixel((x, y))
        if r > 210 and g > 200 and b > 200:
            orange.putpixel((x, y), (r, g, b, a))

for name, icon in zip(('notice_red', 'notice_orange', 'notice_blue'), icons):
    # The green backdrop is connected to the crop border; retain the dark rim.
    todo = deque([(0, 0)])
    seen = set()
    while todo:
        x, y = todo.popleft()
        if (x, y) in seen or not (0 <= x < icon.width and 0 <= y < icon.height):
            continue
        seen.add((x, y))
        r, g, b, a = icon.getpixel((x, y))
        if g > r * 1.12 and g > b * 1.05 and g > 75:
            icon.putpixel((x, y), (0, 0, 0, 0))
            todo.extend(((x-1, y), (x+1, y), (x, y-1), (x, y+1)))
    icon.save(ROOT / f'assets/minecraft/textures/icons/{name}.png')

font_path = ROOT / 'assets/minecraft/font/default.json'
font = json.loads(font_path.read_text(encoding='utf-8'))
files = [f'minecraft:icons/notice_{color}.png' for color in ('red', 'orange', 'blue')]
font['providers'] = [p for p in font['providers'] if p.get('file') not in files]
for file, char in zip(files, ('\ue102', '\ue103', '\ue104')):
    font['providers'].append({'type': 'bitmap', 'file': file, 'ascent': 8, 'height': 9, 'chars': [char]})
font_path.write_text(json.dumps(font, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
