#!/usr/bin/env python3
"""Extract the supplied clock icon and register its font character."""
import json
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
icon = Image.open(ROOT / 'design/clock-icon/reference.png').convert('RGBA')
queue = deque([(0, 0)])
seen = set()
while queue:
    x, y = queue.popleft()
    if (x, y) in seen or not (0 <= x < icon.width and 0 <= y < icon.height):
        continue
    seen.add((x, y))
    r, g, b, _ = icon.getpixel((x, y))
    if (r < 45 and g < 35 and b < 65 and b > r + 5) or max(r, g, b) < 8:
        icon.putpixel((x, y), (0, 0, 0, 0))
        queue.extend(((x-1, y), (x+1, y), (x, y-1), (x, y+1)))
icon.save(ROOT / 'assets/minecraft/textures/icons/clock_notice.png')

path = ROOT / 'assets/minecraft/font/default.json'
font = json.loads(path.read_text(encoding='utf-8'))
file = 'minecraft:icons/clock_notice.png'
font['providers'] = [p for p in font['providers'] if p.get('file') != file]
font['providers'].append({'type': 'bitmap', 'file': file, 'ascent': 10, 'height': 12, 'chars': ['\ue106']})
path.write_text(json.dumps(font, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
