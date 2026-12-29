#!/usr/bin/env python3
"""Extract the supplied status and population icons into tight 16×16 textures."""
from pathlib import Path
from collections import deque

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "design/status-population-icons"

# Keep the original status colours and the supplied population silhouette.
OUTLINES = {
    "status": None,
    "population": [
        (12, 4), (21, 4), (21, 6), (27, 6), (27, 9),
        (30, 9), (30, 15), (32, 15), (32, 27), (6, 27),
        (6, 25), (4, 25), (4, 13), (6, 13), (6, 7), (12, 7),
    ],
}


def main():
    icons = []
    for name, outline in OUTLINES.items():
        if name == "status":
            icon = Image.open(SOURCES / "status-exact-reference.png").convert("RGBA")
            # This is the original extraction, without recolouring or redrawing.
            remaining = {(x, y) for y in range(icon.height)
                         for x in range(icon.width)
                         if icon.getpixel((x, y))[3] > 230
                         and max(icon.getpixel((x, y))[:3]) >= 110}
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
            body = max(components, key=len)
            alpha = Image.new("L", icon.size)
            for point in body:
                alpha.putpixel(point, 255)
            icon.putalpha(alpha)
        else:
            icon = Image.open(SOURCES / f"{name}-reference.png").convert("RGBA")
            mask = Image.new("L", icon.size)
            ImageDraw.Draw(mask).polygon(outline, fill=255)
            icon.putalpha(mask)
        icon = icon.crop(icon.getbbox()).resize((16, 16), Image.NEAREST)
        # Downsampling may skip a thin extremity; remove any resulting margin.
        icon = icon.crop(icon.getbbox()).resize((16, 16), Image.NEAREST)
        assert icon.getbbox() == (0, 0, 16, 16), name
        icon.save(ROOT / f"assets/minecraft/textures/icons/{name}.png")
        icons.append(icon)

    preview = Image.new("RGBA", (40, 20), "#29252f")
    for x, icon in zip((2, 22), icons):
        preview.alpha_composite(icon, (x, 2))
    preview.resize((480, 240), Image.NEAREST).save(SOURCES / "preview.png")
    status_preview = Image.new("RGBA", (160, 192), "#29252f")
    status_preview.alpha_composite(icons[0].resize((128, 128), Image.NEAREST), (16, 16))
    status_preview.alpha_composite(icons[0], (72, 164))
    status_preview.save(SOURCES / "status-preview.png")


if __name__ == "__main__":
    main()
