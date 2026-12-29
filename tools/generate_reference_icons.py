#!/usr/bin/env python3
"""Extract the three supplied reference icons as transparent 18×18 textures."""
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
source = Image.open(ROOT / 'design/reference-icons/reference.png').convert('RGBA')
output = ROOT / 'assets/minecraft/textures/icons'

for name, box in {
    'skull': (23, 3, 68, 49),
    'land': (20, 52, 69, 103),
    'earth': (51, 108, 102, 156),
}.items():
    icon = source.crop(box)
    pixels = icon.load()
    queue = deque((x, y) for x in range(icon.width) for y in (0, icon.height - 1))
    queue.extend((x, y) for y in range(icon.height) for x in (0, icon.width - 1))
    seen = set()
    while queue:
        x, y = queue.popleft()
        if (x, y) in seen or not (0 <= x < icon.width and 0 <= y < icon.height):
            continue
        seen.add((x, y))
        r, g, b, _ = pixels[x, y]
        if r > 185 and g > 205 and b > 205:
            pixels[x, y] = (0, 0, 0, 0)
            queue.extend(((x-1, y), (x+1, y), (x, y-1), (x, y+1)))
    bounds = icon.getbbox()
    icon = icon.crop(bounds)
    if name in ('land', 'earth'):
        # The reference objects lean counterclockwise; straighten their bases.
        icon = icon.rotate(-10, resample=Image.BICUBIC, expand=True)
        icon = icon.crop(icon.getbbox())
    icon = icon.resize((18, 18), Image.LANCZOS)
    if name in ('land', 'earth'):
        # Tint the outer edge from nearby opaque artwork instead of adding a
        # white or black keyline. Keep translucent antialiasing intact.
        original = icon.copy()
        for y in range(icon.height):
            for x in range(icon.width):
                r, g, b, a = original.getpixel((x, y))
                if not a:
                    continue
                edge = any(
                    not (0 <= x + dx < icon.width and 0 <= y + dy < icon.height)
                    or original.getpixel((x + dx, y + dy))[3] < 100
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if not edge:
                    continue
                neighbours = [
                    original.getpixel((nx, ny))[:3]
                    for ny in range(max(0, y - 2), min(icon.height, y + 3))
                    for nx in range(max(0, x - 2), min(icon.width, x + 3))
                    if original.getpixel((nx, ny))[3] >= 220
                ]
                if neighbours:
                    color = tuple(max(1, int(sum(c[i] for c in neighbours) / len(neighbours) * .72)) for i in range(3))
                    icon.putpixel((x, y), (*color, a))
    icon.save(output / f'{name}.png')
