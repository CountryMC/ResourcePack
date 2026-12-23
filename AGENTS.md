# Resource-pack conventions

Use the local [main-gui skill](.agents/skills/main-gui/SKILL.md) for the main menu.
Keep the detailed
layout and implementation guidance in that skill; use the checkout's generator
and manifest as the source of truth. Write new technical guidance in English.

## Terminology

- **Hero artwork**: decorative illustration above the menu.
- **Title plaque**: framed strip carrying the menu title.
- **Menu canvas**: patterned panel behind the controls.
- **Action card**: illustrated button with a label band and patterned body.
- **Tab bar**: bottom navigation with active and inactive states.
- **Click region**: inventory slots assigned to an action, separate from its art.
- **Bitmap glyph layer**: image rendered through an inventory-title character.

## Typography

- Match the compact, angular pixel lettering in the references; the current menu
  uses a 6-pixel height. Keep Cyrillic recognizable, especially `Д` and its feet.
- Use white label faces. Darken only the active tab's label, whichever tab it is.
- Place every text shadow strictly one logical pixel down: `(0, +1)`, never diagonal.
- Keep label bands quiet and dark enough to separate text from decorative patterns.

## Essential constraints

- Preserve the existing hero artwork, title plaque, and menu canvas unless asked
  to change them. Keep narrow edits scoped to the requested elements.
- Modify generator inputs, then regenerate; generated PNGs alone are not the source.
- A bitmap glyph must not exceed 256×256 source pixels. Export this menu's glyphs
  at 176×208, preserving existing font metrics and integration IDs for visual edits.
- Validate and rebuild with `python3 tools/validate_menu.py` and `python3 build.py`.
  Generation uses `python3 tools/generate_main_menu.py` and requires Pillow.
- Resource-pack artwork does not implement server click handling. Distinguish
  preview/build checks from an actual in-game rendering check.
