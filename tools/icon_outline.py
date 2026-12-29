"""Add one dark contour pixel without resizing or repainting sprite details."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def thicken_outline(icon, name):
    settings = json.loads((ROOT / "design/chat-icon-outline.json").read_text())
    if name not in settings["icons"] or not settings["extra_pixels"]:
        return icon
    assert settings["extra_pixels"] == 1
    alpha = icon.getchannel("A")
    result = icon.copy()
    for y in range(icon.height):
        for x in range(icon.width):
            if alpha.getpixel((x, y)):
                continue
            adjacent = [icon.getpixel((x + dx, y + dy))
                        for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                        if 0 <= x + dx < icon.width and 0 <= y + dy < icon.height
                        and alpha.getpixel((x + dx, y + dy))]
            if adjacent:
                # Extend the darkest neighbouring outline color; if an exposed
                # highlight has no dark neighbour, shade its own material color.
                color = min(adjacent, key=lambda pixel: sum(pixel[:3]))
                scale = min(1, settings["dark_channel_limit"] / max(1, max(color[:3])))
                result.putpixel((x, y), tuple(round(c * scale) for c in color[:3]) + (255,))
    # Growth stops at the fixed 16x16 canvas. Existing artwork remains exact.
    return result
