#!/usr/bin/env python3
"""Install the approved civic artwork without changing font registrations."""

import json

from export_civic_icon_candidates import DESIGN, ROOT, sprite
from icon_outline import thicken_outline


def main():
    selected = json.loads((DESIGN / "selected.json").read_text(encoding="utf-8"))
    for target, candidate in selected.items():
        output = ROOT / "assets/minecraft/textures/icons" / f"{target}.png"
        thicken_outline(sprite(DESIGN / f"{candidate}-source.png"), target).save(output)
        print(f"{candidate} -> {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
