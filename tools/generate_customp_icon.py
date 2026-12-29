#!/usr/bin/env python3
"""Export the selected star gemstone reference as a compact rank icon."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
source = Image.open(ROOT / "design/reference-icons/customp-reference.png").convert("RGBA")
# Ignore nearly transparent generation artifacts when locating the silhouette.
mask = source.getchannel("A").point(lambda value: 255 if value > 220 else 0)
icon = source.crop(mask.getbbox()).resize((13, 13), Image.NEAREST)
icon.putalpha(icon.getchannel("A").point(lambda value: 255 if value >= 128 else 0))
icon.save(ROOT / "assets/minecraft/textures/icons/customp.png")
