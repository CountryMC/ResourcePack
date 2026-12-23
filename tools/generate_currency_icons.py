"""Generate review candidates for currency icons; do not install them."""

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
        "...XhhhhhhhhX...",
        "..XhhllllllhsX..",
        ".XhhsddddddshsX.",
        "XhhsbbbbbbbbslsX",
        "XhlsMMbbbMMbslsX",
        "XhlsMMMbMMMbslsX",
        "XhlsMMbMbMMbslsX",
        "XhlsMMbsbMMbslsX",
        "XhlsMMbbbMMbslsX",
        "XhlsMMbbbMMbslsX",
        "XslsssbbbsssslsX",
        ".XslsssssssslsX.",
        "..XsllllllllsX..",
        "...XssssssssX...",
        "....XXXXXXXX....",
    ],
}

# Native 20px drawing: the rim keeps its original pixel thickness.
# The М has two-pixel stems and two-pixel diagonals, without image scaling.
SPRITE_20 = [
    "." * 5 + "X" * 10 + "." * 5,
    "." * 4 + "X" + "h" * 10 + "X" + "." * 4,
    "." * 3 + "Xhh" + "l" * 8 + "hsX" + "." * 3,
    "." * 2 + "Xhhs" + "d" * 8 + "shsX" + "." * 2,
    ".Xhhs" + "b" * 10 + "slsX.",
    "Xhls" + "b" * 12 + "slsX",
    "XhlsbMMbbbbbbMMbslsX",
    "XhlsbMMMbbbbMMMbslsX",
    "XhlsbMMMMbbMMMMbslsX",
    "XhlsbMMbMMMMbMMbslsX",
    "XhlsbMMbbMMbbMMbslsX",
    "XhlsbMMbbssbbMMbslsX",
    "XhlsbMMbbbbbbMMbslsX",
    "XhlsbMMbbbbbbMMbslsX",
    "XhlsbssbbbbbbssbslsX",
    ".Xsl" + "s" * 12 + "lsX.",
    "..Xsl" + "s" * 10 + "lsX..",
    "...Xs" + "l" * 10 + "sX...",
    "....X" + "s" * 10 + "X....",
    "." * 5 + "X" * 10 + "." * 5,
]

COUNTRY_PALETTE = {
    **PALETTE,
    "X": "#3b2e12",
    "s": "#80651c",
    "d": "#b4932b",
    "b": "#f4d03f",
    "l": "#ffe681",
    "h": "#fff4c2",
    "K": "#ffffff",
}

# Eight-pixel-high Cyrillic К with a two-pixel stem and diagonal strokes.
COUNTRY_LETTER = [
    "KK....KK",
    "KK...KK.",
    "KK..KK..",
    "KKKK....",
    "KKKK....",
    "KK..KK..",
    "KK...KK.",
    "KK....KK",
]


def country_sprite():
    rows = [list(row) for row in SPRITE_20]
    # Clear only the central face, retaining the shared silhouette and rim.
    for y in range(5, 15):
        rows[y][4:16] = ["b"] * 12
    letter = {(x + 6, y + 6) for y, row in enumerate(COUNTRY_LETTER)
              for x, pixel in enumerate(row) if pixel == "K"}
    for x, y in letter:
        rows[y + 1][x] = "s"
    for x, y in letter:
        rows[y][x] = "K"
    image = Image.new("RGBA", (20, 20))
    image.putdata([ImageColor.getcolor(COUNTRY_PALETTE[p], "RGBA")
                   if isinstance(COUNTRY_PALETTE[p], str) else COUNTRY_PALETTE[p]
                   for row in rows for p in row])
    return image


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

    # Keep the approved 16px source and render the independent 20px map.
    approved = sprites[2]
    assert len(SPRITE_20) == 20 and all(len(row) == 20 for row in SPRITE_20)
    enlarged = Image.new("RGBA", (20, 20))
    enlarged.putdata([ImageColor.getcolor(PALETTE[p], "RGBA") if isinstance(PALETTE[p], str) else PALETTE[p] for row in SPRITE_20 for p in row])
    enlarged.save(OUTPUT / "coins-v3-20x20.png")
    enlarged.resize((320, 320), Image.NEAREST).save(PREVIEWS / "coins-v3-20x20-preview.png")
    country = country_sprite()
    country.save(OUTPUT / "countrycoin-20x20.png")
    country.resize((320, 320), Image.NEAREST).save(PREVIEWS / "countrycoin-20x20-preview.png")
    pair = Image.new("RGB", (440, 290), "#20242c")
    pair_draw = ImageDraw.Draw(pair)
    pair_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    for index, (icon, label) in enumerate(((enlarged, "Монеты"), (country, "Кантрикоины"))):
        left = 28 + index * 200
        pair_draw.text((left, 12), label, font=pair_font, fill="white")
        zoomed = icon.resize((160, 160), Image.NEAREST)
        pair.paste(zoomed, (left, 48), zoomed)
        pair.paste(icon, (left, 244), icon)
    pair.save(PREVIEWS / "currency-pair-20x20.png")
    with ZipFile(OUTPUT / "currency-pair-20x20.zip", "w") as archive:
        for filename in ("coins-v3-20x20.png", "countrycoin-20x20.png"):
            archive.write(OUTPUT / filename, filename)
    comparison = Image.new("RGB", (440, 290), "#20242c")
    comparison_draw = ImageDraw.Draw(comparison)
    comparison_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    for index, icon in enumerate((approved, enlarged)):
        left = 28 + index * 200
        label = f"{icon.width} x {icon.height}"
        comparison_draw.text((left, 12), label, font=comparison_font, fill="white")
        zoomed = icon.resize((icon.width * 8, icon.height * 8), Image.NEAREST)
        comparison.paste(zoomed, (left, 48), zoomed)
        comparison.paste(icon, (left, 244), icon)
    comparison.save(PREVIEWS / "coins-v3-size-comparison.png")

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
