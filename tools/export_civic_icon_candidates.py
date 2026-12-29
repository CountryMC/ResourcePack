#!/usr/bin/env python3
"""Export generated city/state review candidates; do not install them."""

from collections import deque
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "design/civic-icon-candidates"
NAMES = [f"{kind}-{index}" for kind in ("city", "state") for index in (1, 2, 3)]


def sprite(path):
    image = Image.open(path).convert("RGBA")
    pixels = image.load()
    queue = deque((x, y) for x in range(image.width) for y in (0, image.height - 1))
    queue.extend((x, y) for y in range(image.height) for x in (0, image.width - 1))
    seen = set()
    # Preserve interior highlights. Only clear edge-connected near-white
    # backdrop pixels when a generation includes a matte instead of clean alpha.
    while queue:
        x, y = queue.popleft()
        if (x, y) in seen or not (0 <= x < image.width and 0 <= y < image.height):
            continue
        seen.add((x, y))
        r, g, b, a = pixels[x, y]
        if a < 128 or (min(r, g, b) >= 215 and max(r, g, b) - min(r, g, b) < 30):
            pixels[x, y] = (0, 0, 0, 0)
            queue.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
    image.putdata([(r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
                   for r, g, b, a in image.getdata()])
    image = image.crop(image.getbbox()).resize((16, 16), Image.NEAREST)
    image = image.crop(image.getbbox()).resize((16, 16), Image.NEAREST)
    assert image.getbbox() == (0, 0, 16, 16), path
    return image


def main():
    preview = Image.new("RGB", (672, 532), "#24212d")
    draw = ImageDraw.Draw(preview)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    for index, name in enumerate(NAMES):
        image = sprite(DESIGN / f"{name}-source.png")
        image.save(DESIGN / f"{name}.png")
        column, row = index % 3, index // 3
        x, y = 24 + column * 224, 18 + row * 266
        label = f"{'Город' if row == 0 else 'Государство'} {column + 1}"
        draw.text((x, y), label, font=font, fill="#ffffff")
        enlarged = image.resize((160, 160), Image.NEAREST)
        preview.paste(enlarged, (x + 8, y + 34), enlarged)
        preview.paste(image, (x + 8, y + 212), image)
        draw.text((x + 34, y + 212), "16 × 16", font=small, fill="#c7c3d0")
    preview.save(DESIGN / "comparison.png")
    with ZipFile(DESIGN / "civic-icons-16x16.zip", "w", ZIP_DEFLATED) as archive:
        for name in NAMES:
            archive.write(DESIGN / f"{name}.png", f"{name}.png")
        archive.write(DESIGN / "comparison.png", "comparison.png")
    print(DESIGN / "comparison.png")


if __name__ == "__main__":
    main()
