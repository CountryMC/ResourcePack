# Installed chat icon outlines

`chat-icon-outline.json` controls the optional additional dark outline for
`nick`, `coin`, `balance`, `city`, and `gos` only. It is currently disabled
(`extra_pixels: 0`), restoring the approved original artwork.

`tools/icon_outline.py` expands the alpha silhouette by one pixel in the eight
neighbour directions, filling only previously transparent pixels with a dark
local outline color. All original opaque pixels remain unchanged, including
the dollar sign, windows, roof highlights, and flag. Growth stops at the fixed
16×16 canvas boundary. Font characters, height and ascent remain unchanged.

Both generators apply the effect once to the saved original artwork, so repeated
generation does not accumulate extra thickness:

```sh
python3 tools/generate_account_icons.py
python3 tools/generate_civic_icons.py
python3 tools/validate_menu.py
python3 build.py --no-copy
```

The original review candidates in `civic-icon-candidates` are preserved.
