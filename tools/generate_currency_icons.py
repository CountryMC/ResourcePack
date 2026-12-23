"""Generate review candidates for 16px currency icons; do not install them."""

from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageColor, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "design/currency-icons"
PREVIEWS = ROOT / "previews/currency-icons"
PALETTE = {
    ".": (0, 0, 0, 0),
    "X": "#292929",  # Silhouette.
    "s": "#555555",  # Metal edge and letter shadow.
    "d": "#777777",  # Recessed rim.
    "b": "#a3a3a3",  # Requested base metal.
    "l": "#cccccc",  # Raised edge.
    "h": "#eeeeee",  # Small specular accents.
    "M": "#ffffff",  # Raised Cyrillic capital М.
}

# Every character is one source pixel. These maps are the editable sources.
SPRITES = {
    "coins-v1": [
        "................",
        "...XXXXXXXXXX...",
        "..XhhhhhhhhllX..",
        ".XhddddddddddsX.",
        ".XldbblbbbbbdsX.",
        ".XldbMbbbMbbdsX.",
        ".XldbMMbMMbbdsX.",
        ".XldbMbMbMbbdsX.",
        ".XldbMbsbMbbdsX.",
        ".XldbMbsbMbbdsX.",
        ".XldbMbsbMbbdsX.",
        ".XldbbsbbsbbdsX.",
        ".XsddddddddddsX.",
        "..XssssssssssX..",
        "...XXXXXXXXXX...",
        "................",
    ],
    "coins-v2": [
        ".....XXXXXX.....",
        "...XXhhhhllXX...",
        "..XhhllbbbdssX..",
        ".XhlbbbbbbbbdsX.",
        ".XlbbbbbbbbbbdX.",
        "XhlbbMbbbMbbbdsX",
        "XlbbbMMbMMbbbbdX",
        "XlbbbMbMbMbbbbdX",
        "XbbbbMbsbMbbbbdX",
        "XbbbbMbsbMbbbdsX",
        "XdbbbMbsbMbbbdsX",
        ".XdbbbsbbsbbdsX.",
        ".XsdbbbbbbbdssX.",
        "..XssddddddssX..",
        "...XXssssssXX...",
        ".....XXXXXX.....",
    ],
    "coins-v3": [
        "....XXXXXXXX....",
        "...XhhhhhhllX...",
        "..XhlddddddsdX..",
        ".XhldbbbbbbdsdX.",
        "XhldbbbbbbbbdsdX",
        "XldbbMbbbMbbbdsX",
        "XldbbMMbMMbbbdsX",
        "XldbbMbMbMbbbdsX",
        "XldbbMbsbMbbbdsX",
        "XldbbMbsbMbbbdsX",
        "XldbbMbsbMbbbdsX",
        "XsddbbsbbsbbddsX",
        ".XsddbbbbbbddsX.",
        "..XsddddddddsX..",
        "...XssssssssX...",
        "....XXXXXXXX....",
    ],
}


def generate():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    sprites = []
    for name, rows in SPRITES.items():
        assert len(rows) == 16 and all(len(row) == 16 for row in rows), (name, [len(r) for r in rows])
        image = Image.new("RGBA", (16, 16))
        image.putdata([ImageColor.getcolor(PALETTE[p], "RGBA") if isinstance(PALETTE[p], str) else PALETTE[p] for row in rows for p in row])
        image.save(OUTPUT / f"{name}.png")
        sprites.append(image)
        image.resize((256, 256), Image.NEAREST).save(PREVIEWS / f"{name}-16x.png")

    sheet = Image.new("RGB", (672, 300), "#20242c")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    for i, sprite in enumerate(sprites):
        left = 32 + 224 * i
        for y in range(160):
            for x in range(160):
                sheet.putpixel((left + x, 48 + y), (49, 54, 64) if (x // 10 + y // 10) % 2 else (43, 48, 57))
        sheet.paste(sprite.resize((160, 160), Image.NEAREST), (left, 48), sprite.resize((160, 160), Image.NEAREST))
        draw.text((left, 16), f"0{i + 1}", fill="#f1f1f1", font=font)
        sheet.paste(sprite, (left, 235), sprite)
        draw.text((left + 28, 235), "16 x 16", fill="#c4c6cc", font=small)
    sheet.save(PREVIEWS / "coins-three-variants.png")
    with ZipFile(OUTPUT / "coins-three-variants.zip", "w") as archive:
        for name in SPRITES:
            archive.write(OUTPUT / f"{name}.png", f"{name}.png")


if __name__ == "__main__":
    generate()
