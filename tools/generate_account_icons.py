#!/usr/bin/env python3
"""Export upright account icons from the saved reference-based artwork."""

from pathlib import Path

from PIL import Image, ImageDraw

from icon_outline import thicken_outline

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "design/account-icons/upright-source.png"
OUTPUT = ROOT / "assets/minecraft/textures/icons"
PREVIEW = ROOT / "previews/account-icons.png"
NAMES = ("nick", "coin", "balance")


def generate():
    source = Image.open(SOURCE).convert("RGBA")
    preview = Image.new("RGB", (528, 230), "#25212c")
    draw = ImageDraw.Draw(preview)
    for index, name in enumerate(NAMES):
        # Equal source cells isolate each object from its neighbours.
        cell = source.crop((index * source.width // 3, 0,
                            (index + 1) * source.width // 3, source.height))
        # The generated sheet contains a translucent near-white backdrop.
        # Exclude it and keep a hard alpha edge for Minecraft pixel sprites.
        cell.putdata([
            (r, g, b, 255) if min(r, g, b) < 210 and a >= 128 else (0, 0, 0, 0)
            for r, g, b, a in cell.getdata()
        ])
        icon = cell.crop(cell.getbbox()).resize((16, 16), Image.NEAREST)
        # Crop once more at native resolution in case sampling lost an extremum.
        icon = icon.crop(icon.getbbox()).resize((16, 16), Image.NEAREST)
        assert icon.getbbox() == (0, 0, 16, 16), name
        icon = thicken_outline(icon, name)
        icon.save(OUTPUT / f"{name}.png")
        left = index * 176 + 24
        draw.text((left, 12), f"{name}.png", fill="white")
        enlarged = icon.resize((128, 128), Image.NEAREST)
        preview.paste(enlarged, (left, 40), enlarged)
        preview.paste(icon, (left + 56, 188), icon)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview.save(PREVIEW)


if __name__ == "__main__":
    generate()
