#!/usr/bin/env python3
"""Export voice-chat variants and install the selected classic 16×18 pair."""
from collections import deque
from pathlib import Path
import json

from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "design/voice-chat-variants"
VARIANTS = ("classic", "compact", "speaker")


def classic_icon(state):
    # Match the actual 8×9 font raster exactly: each logical pixel becomes 2×2
    # source pixels. Both states share geometry and a clear right-hand column.
    master = json.loads((DIRECTORY / "classic-pixel-master.json").read_text())
    width, height = master["logical_size"]
    icon = Image.new("RGBA", (width, height))
    palette = master["palettes"][state]
    assert len(master["rows"]) == height
    for y, row in enumerate(master["rows"]):
        assert len(row) == width
        for x, symbol in enumerate(row):
            if symbol != ".":
                icon.putpixel((x, y), (*ImageColor.getrgb(palette[symbol]), 255))
    if state == "off":
        slash = master["mute_slash"]
        for x, y in slash["points"]:
            icon.putpixel((x, y), (*ImageColor.getrgb(slash["color"]), 255))
    scale = master["export_scale"]
    return icon.resize((width * scale, height * scale), Image.NEAREST)


def extract(source, size=(16, 16)):
    source = source.resize((128, 128), Image.NEAREST)
    remaining = {(x, y) for y in range(128) for x in range(128)
                 if source.getpixel((x, y))[3] > 230}
    components = []
    while remaining:
        queue = deque([remaining.pop()])
        component = set(queue)
        while queue:
            x, y = queue.popleft()
            for point in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if point in remaining:
                    remaining.remove(point)
                    component.add(point)
                    queue.append(point)
        components.append(component)
    # Retain separate state dots and sound arcs while removing faint speckles.
    minimum = max(3, max(map(len, components)) * .005)
    mask = Image.new("L", source.size)
    for component in components:
        if len(component) >= minimum:
            for point in component:
                mask.putpixel(point, 255)
    source.putalpha(mask)
    source = source.crop(source.getbbox()).resize(size, Image.NEAREST)
    source = source.crop(source.getbbox()).resize(size, Image.NEAREST)
    assert source.getbbox() == (0, 0, *size)
    return source


def main():
    preview = Image.new("RGB", (580, 532), "#262a35")
    draw = ImageDraw.Draw(preview)
    draw.text((24, 16), "VOICE CHAT / CLASSIC 16 x 18", fill="#ffffff")
    draw.text((170, 42), "ON", fill="#72eda3")
    draw.text((386, 42), "OFF", fill="#ff8e97")
    for row, name in enumerate(VARIANTS):
        source = Image.open(DIRECTORY / f"{name}-source.png").convert("RGBA")
        middle = source.width // 2
        pair = [source.crop((0, 0, middle, source.height)),
                source.crop((middle, 0, source.width, source.height))]
        draw.text((24, 82 + row * 150), f"{row + 1}. {name.upper()}", fill="#cbd4e5")
        for column, (state, half) in enumerate(zip(("on", "off"), pair)):
            icon = classic_icon(state) if name == "classic" else extract(half)
            icon.save(DIRECTORY / f"{name}-{state}.png")
            if name == "classic":
                icon.save(ROOT / f"assets/minecraft/textures/icons/micro_{state}.png")
            enlarged = icon.resize((icon.width * 7, icon.height * 7), Image.NEAREST)
            preview.paste(enlarged, (140 + column * 216, 72 + row * 150), enlarged)
            preview.paste(icon, (266 + column * 216, 160 + row * 150), icon)
    preview.save(DIRECTORY / "preview.png")
    selected = Image.new("RGB", (340, 292), "#262a35")
    labels = ImageDraw.Draw(selected)
    for column, state in enumerate(("on", "off")):
        icon = Image.open(DIRECTORY / f"classic-{state}.png").convert("RGBA")
        x = 26 + column * 170
        labels.text((x + 42, 16), state.upper(), fill="#dce4ef")
        enlarged = icon.resize((icon.width * 7, icon.height * 7), Image.NEAREST)
        selected.paste(enlarged, (x, 40), enlarged)
        selected.paste(icon, (x + 48, 170), icon)
    labels.text((26, 204), "ADJACENT / NO EXTRA SPACES", fill="#dce4ef")
    adjacent = Image.new("RGBA", (64, 9))
    for index in range(8):
        state = "on" if index % 2 == 0 else "off"
        icon = classic_icon(state).resize((8, 9), Image.NEAREST)
        adjacent.alpha_composite(icon, (index * 8, 0))
    enlarged = adjacent.resize((256, 36), Image.NEAREST)
    selected.paste(enlarged, (26, 225), enlarged)
    selected.paste(adjacent, (26, 275), adjacent)
    selected.save(DIRECTORY / "classic-preview.png")


if __name__ == "__main__":
    main()
