#!/usr/bin/env python3
"""Extract the supplied chest reference into an 18×18 transparent icon."""
from collections import deque
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
icon = Image.open(root / 'design/reference-icons/chest-reference.png').convert('RGBA')
pixels = icon.load()
queue = deque([(0, 0)])
seen = set()
while queue:
    x, y = queue.popleft()
    if (x, y) in seen or not (0 <= x < icon.width and 0 <= y < icon.height):
        continue
    seen.add((x, y))
    r, g, b, _ = pixels[x, y]
    if b > 175 and g > 155 and b > r * 1.08:
        pixels[x, y] = (0, 0, 0, 0)
        queue.extend(((x-1, y), (x+1, y), (x, y-1), (x, y+1)))
icon = icon.crop(icon.getbbox()).resize((18, 18), Image.LANCZOS)
icon.save(root / 'assets/minecraft/textures/icons/chest.png')
