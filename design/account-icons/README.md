# Account icons

The three `*-reference.png` files are the user-provided references. The saved
`upright-source.png` is reference-based artwork prepared with the built-in
image generation tool. It straightens the objects and excludes neighbouring
fragments. The reference composition and shading guide the result; it is not
a pixel-identical extraction of the screenshots.

Generation prompt: Prepare a faithful pixel-art sprite sheet with exactly three
separate icons in one horizontal row: a single gray player bust from reference
1, a tan/brown tied money bag with a dollar sign from reference 2, and golden
stacked coins with red/orange edges from reference 3. Preserve the reference
silhouettes, colors, shading and details as closely as possible. Exclude the
backgrounds and clipped neighbours. Make every object upright with a level base,
without rotation or tilt. Use hard square pixel blocks, a transparent background,
equal cells and separate gutters. Add no labels or extra objects.

Run `python3 tools/generate_account_icons.py` to export the transparent 16×16
textures and `previews/account-icons.png`. The export removes the source's
near-white backdrop, uses nearest-neighbour sampling, and tightly fills both
dimensions without empty border rows or columns. Transparent silhouette corners
remain. No smoothing or rotation is applied during export.

Existing font mappings and metrics for `nick` (`Ꭲ`, U+13A2) and `coin`
(`Ꭸ`, U+13A8) are preserved. `balance` uses `\uE10B` (``) in the default font,
with height 8 and ascent 8, matching the existing account icons. The 16×16
texture size is separate from the font's displayed height of 8.
