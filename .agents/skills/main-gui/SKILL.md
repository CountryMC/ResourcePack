---
name: main-gui
description: Create or refine the Minecraft main inventory menu in the politmenu resource pack, including pixel typography, illustrated action cards, navigation states, bitmap glyphs, previews, and ZIP packaging. Use for this main menu rather than unrelated websites or generic GUI design.
---

# Main GUI

Maintain the established main menu while applying the user's requested changes.
Keep instructions and technical documentation in English; preserve the approved
Russian UI labels unless the user requests localization.

## Locate the implementation

Work from the resource-pack checkout containing `assets/politmenu/` and `build.py`.
Read its `AGENTS.md`, the generator, and the relevant integration files before
editing. If working elsewhere, locate the checkout rather than creating a second
menu implementation in the current directory.

Read [the current menu specification](references/current-menu.md) for layout,
asset paths, glyph mappings, icon positions, and accepted design details. This is
the established project baseline, not a universal template for other menus. A new
explicit user request takes precedence.

## Visual direction

Reuse the existing **hero artwork**, **title plaque**, and patterned **menu
canvas**. Preserve their identity when adding or changing action cards.

Use the checkout's `previews/main_menu.png` as the visual baseline for pixel
lettering, illustrated icons, tab states, and stepped card corners. Compare the
working result with that preview.

### Typography

- Use narrow, angular, single-pixel lettering matching the current menu. The current
  baseline is 6 pixels high, generally 4 pixels wide plus a 1-pixel gap; wide
  letters retain their natural shape. Avoid stretching text to fill a card.
- Ordinary labels and inactive tabs are pure white (`#FFFFFF`). Only the selected
  tab has darkened lettering; this applies to whichever tab is active, not always
  to the tab named Main.
- Every text shadow is exactly `(dx=0, dy=1)` in logical pixels. Never shift a
  shadow sideways. Keep text on a quiet, dark label band for contrast.
- Keep Cyrillic letterforms recognizable. In particular, `Д` needs a trapezoidal
  body, a lower crossbar, and two feet; do not reduce it to a box or a narrow `П`.
- Assess lettering at the actual 176-pixel-wide GUI size as well as an integer
  nearest-neighbor enlargement. A large preview alone does not establish legibility.

### Cards, icons, and patterns

- Keep pixel-stepped rounded corners and the existing colored card palettes.
- Use illustrated pixel objects with deliberate shading, dark outlines, and a
  light keyline, matching the current menu. Do not replace them with
  crude geometric placeholders.
- Mechanics icons have a one-logical-pixel light keyline. Include that keyline
  in the same 21×21 logical-pixel maximum as the ordinary card icons. Keep the
  world-map icon smaller to clear its two-line label. Preserve their accepted
  bottom-right placement; do not make them larger or add a general inset.
- Design illustrations to read at their actual menu size: use clear silhouettes
  and restrained detail. Check source transparency and crop stray faint pixels
  before scaling; inspect both the native GUI and an integer enlargement.
- The Media card contains Telegram, VK, YouTube, TikTok, and Discord. These five
  logos have no decorative outline, ivory keyline, gold rim, or medal frame.
- Preserve the accepted icon sizes and edge placement by default. The user
  explicitly reverted the smaller inset layout. Do not reintroduce a mandatory
  interior margin. Preserve the teleport pearl's size and position in a narrow
  edit unless the user specifically asks to change it.
- Alternate at least three distinguishable hatch motifs across action cards:
  broken paired diagonals, nested chevrons, and an open diamond lattice. Keep
  patterns below the label separator, away from letter faces.
- Reuse the saved icon atlases for ordinary changes. Use the available image
  generation workflow when new illustrated raster assets are actually needed;
  save the selected source and prompt in the project so regeneration is repeatable.

## Rendering and integration

The menu is rendered with bitmap glyphs in the inventory title. The transparent
item model provides click regions; it does not draw the visible cards.

- Edit `tools/generate_main_menu.py` rather than only modifying generated PNGs.
- A single bitmap glyph must fit within **256×256 source pixels**. Internal 2×
  drawing is acceptable, but this menu's exported glyph PNGs must be **176×208**.
  A 352×416 single glyph previously made the menu disappear in Minecraft.
- Preserve glyph codes, advances, font metrics, slot mapping, and model-data IDs
  for visual-only changes. Keep both font registrations synchronized without
  removing unrelated providers or model overrides.
- If a requested layout change affects integration, update the slot manifest and
  documentation with it. Treat visual overlap and click-region overlap as
  separate concerns; decorative icons may extend beyond a click region.
- Main, Money, and Mechanics have distinct page glyphs and title sequences;
  use the current manifest for each. Do not invent server commands or claim that
  a resource pack handles clicks, cancels item movement, or opens menus itself.

## Finish and verify

From the resource-pack root, after editing the generator or source assets:

```sh
python3 tools/generate_main_menu.py
python3 tools/validate_menu.py
python3 build.py
```

Generation requires Pillow; validation and packaging use the standard library.
Inspect the updated preview and any affected navigation states. For a narrow
change, check the relevant invariant, such as unchanged teleport placement,
vertical shadows, or the selected tab's label color. Do not add a broad test
suite for a simple visual adjustment.

Confirm the ZIP contains the latest generated files and passes an archive
integrity check. Deliver `dist/test.zip` and a preview link or image. State what
changed and whether an in-game check was performed; a successful PNG render or
ZIP build is not proof of Minecraft rendering. Preserve the current title string
unless its integration genuinely changed.
