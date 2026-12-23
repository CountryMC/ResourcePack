# Current menu specification

Use this baseline for the existing `politmenu` resource pack. Inspect the live
files before changing it; these values are project conventions, not universal
Minecraft UI requirements.

## Source of truth

- `tools/generate_main_menu.py`: letterforms, colors, motifs, icon extraction,
  placement, generated textures, font providers, and slot manifest.
- `tools/validate_menu.py`: source glyph limits and the current font metrics.
- `build.py`: validates and packages the resource pack as `dist/test.zip`.
- `assets/politmenu/textures/gui/menu_6.png`: existing hero artwork, title plaque,
  and menu canvas. Other `menu_*.png` files are shared frames; preserve them.
- `design/main-menu-icons.png`: illustrated object atlas.
- `design/media-icons.png`: the unframed social-logo atlas.
- `design/mechanics-icons.png`: the illustrated mechanics icon atlas.
- `design/currency-icons/`: the approved 20×20 currency icon sources.
- `design/prompts.md`: image-generation prompts and source notes.
- `assets/politmenu/font/main_menu.json` and `assets/minecraft/font/default.json`:
  the same main-menu glyphs registered in dedicated and default fonts.
- `assets/politmenu/models/item/menu_hitbox.json`: transparent item model.
- `assets/minecraft/models/item/echo_shard.json` and
  `assets/minecraft/items/echo_shard.json`: legacy and modern item mappings.
- `examples/{main,money,mechanics}_menu.json`: page click regions and titles.
- `previews/{main,money,mechanics}_menu.png`: page previews at 704×832.

## Vocabulary

- **Hero artwork**: decorative illustration above the menu body.
- **Title plaque**: framed title strip below the hero artwork.
- **Menu canvas**: the patterned panel supporting the controls.
- **Action card**: a large illustrated button with a label band and patterned body.
- **Tab bar**: bottom navigation with active and inactive tab states.
- **Click region**: inventory slots assigned to an action independently of its art.
- **Bitmap glyph layer**: title-rendered image used to compose the menu.

## Layout

Use 54 inventory slots: 6 rows of 9, indexed from zero. Sizes below are width ×
height in slots. Each slot spans 18 logical pixels. Card origins are
`(8 + column * 18, 94 + row * 18)` within the 176×208 menu glyph.

- Shop (`МАГАЗИН`): 3×2; columns 0–2, rows 0–1; click anchor 1;
  slots 0, 1, 2, 9, 10, 11.
- Donate (`ДОНАТ`): 3×3; columns 3–5, rows 0–2; anchor 3;
  slots 3, 4, 5, 12, 13, 14, 21, 22, 23.
- Free (`ХАЛЯВА`): 3×2; columns 6–8, rows 0–1; anchor 6;
  slots 6, 7, 8, 15, 16, 17.
- Media (`МЕДИА`): 3×2; columns 0–2, rows 2–3; anchor 18;
  slots 18, 19, 20, 27, 28, 29.
- Profile (`ПРОФИЛЬ`): 3×2; columns 6–8, rows 2–3; anchor 24;
  slots 24, 25, 26, 33, 34, 35.
- Teleport (`ТЕЛЕПОРТ`): 3×1; columns 3–5, row 3; anchor 30;
  slots 30, 31, 32.
- Slots 36–44 are a spacer row.
- Money (`ДЕНЮЖКИ`): slots 45–47.
- Main (`ОСНОВНОЕ`): slots 48–50; selected on the Main page.
- Mechanics (`МЕХАНИКИ`): slots 51–53.

Shop's slot 1 is an anchor inside the left card, not the top-left origin of a
3-wide block. This avoids overlap with Donate. The manifest's `slots` arrays are
the explicit click regions.

Cards are 52 logical pixels wide and `rows * 18 - 2` pixels high. Tab origins are
`(8 + index * 54, 184)`; each tab is 52×18. The preserved plaque title is
`ГЛАВНОЕ МЕНЮ`.

## Accepted visual details

- Label faces: `#FFFFFF`; text shadow: `#171719`, directly one logical pixel down.
- Active tab lettering: `#B87B49`; inactive lettering remains white.
- Active tabs use recessed darker orange styling; inactive tabs are raised and
  brighter. Labels move down one pixel in the pressed state.
- Font baseline: narrow 4×6 glyphs with naturally wider letters. The current `Д`
  bitmap is `01110/01010/01010/10001/11111/10001`.
- Card label bands remain dark and free of patterns. Patterns are tonal, not
  white, and remain below the separator.
- Broken paired diagonal hatching: Shop and Profile.
- Nested chevrons: Donate and Media.
- Open diamond lattice: Free and Teleport. Very little body is visible on the
  one-row Teleport card.

### Accepted icon placement

The generator draws internally at 2×. Coordinates in this subsection describe
that internal image unless explicitly marked as logical coordinates.

- Donate sprite: fit within 64×64; other illustrated card sprites: within 42×42.
  Align each at `(card_width - sprite_width - 2,
  card_height - sprite_height - 2)`. These are maximum sizes preserving aspect.
- Media logos fit within 26×26. Their logical top-left positions are Telegram
  `(2, 12)`, VK `(19, 12)`, YouTube `(36, 12)`, TikTok `(10, 21)`, and Discord
  `(28, 21)`. Multiply coordinates by 2 for internal compositing.
- Teleport pearl fits within 26×26 internally. Its global logical origin is
  `(105, 159)`; internally it is composited at `(210, 318)`. Its decorative
  extension into the spacer area is intentional.
- Mechanics icons use a one-logical-pixel ivory (`#FFF4D8`) outside keyline.
  The finished icon including the keyline fits within 42×42 internal pixels,
  aligned at the card's lower-right edge as above. The world-map icon fits
  within 24×24 internally to avoid covering its two-line label. These are
  maximum dimensions, not a requirement to stretch smaller artwork.
- Keep mechanics artwork crisp and readable at 176×208. Trim faint transparent
  specks before scaling; keep recognizable silhouettes and avoid tiny details.

Do not infer that the user wants all icon artwork inset: that trial was explicitly
reverted. Media logos remain unframed despite the object icons retaining keylines.

## Font composition and click items

The dedicated font ID is `politmenu:main_menu`. All six bitmap providers use
`height: 208`, `ascent: 89`, and a single 176×208 source image.

- `U+E724`: initial space advance −8.
- `U+E720`: main menu artwork, `politmenu:gui/main_menu.png`.
- `U+E726`: money page artwork, `politmenu:gui/money_menu.png`.
- `U+E727`: mechanics page artwork, `politmenu:gui/mechanics_menu.png`.
- `U+E725`: space advance −177 to overlay the tab bar.
- `U+E721`: Money-selected tab bar, `politmenu:gui/nav_money.png`.
- `U+E722`: Main-selected tab bar, `politmenu:gui/nav_main.png`.
- `U+E723`: Mechanics-selected tab bar, `politmenu:gui/nav_mechanics.png`.

The Main title is the four-character sequence
`\uE724\uE720\uE725\uE722`. In a plugin supporting legacy color codes it is
`&f`; for JSON components use white text and the relevant font.
Avoid extra spaces, bold, or italic styling, which disturb composition.

Replacing the final glyph changes only the tab bar, not the page content. The
transparent click item is `ECHO_SHARD`, CustomModelData 10004, mapped to
`politmenu:item/menu_hitbox`. In the modern component representation, use the
first `floats` entry. Preserve the fallback boundary at 10005 and existing
unrelated item mappings.

Server integration must supply actions and cancel item movement. The pack does
not implement a server menu handler. If editing a server configuration, inspect
the live configuration and use only verified destinations; do not invent commands.

## Money page

The Money title is `\uE724\uE726\uE725\uE721` (`&f`). Its
cards start at slots 0 (Countrycoins, 3×2), 3 (Exchange, 3×2), 6 (Coins,
3×2), 18 (Earnings, 3×1), 21 (World market, 3×2), 24 (Services, 3×1),
27 (Bets, 3×1), and 33 (Orders, 3×1). See `examples/money_menu.json` for
the exact click regions. Countrycoins and coins use matching 20×20 shapes,
with `#F4D03F` and `#A3A3A3` base colors and Cyrillic К and М respectively.
The coin card uses a silver palette; Exchange has centered opposing gold and
silver arrows. Keep two-line labels clear of artwork.

## Mechanics page

The mechanics page uses `politmenu:gui/mechanics_menu.png` at 176×208,
registered as U+E727 in both fonts. Its title is `\uE724\uE727\uE725\uE723`
(`&f` with legacy color). Its 3×2 cards start at slots 0 (Events),
3 (City), 6 (Crafts), 18 (Duels), 21 (World map), and 24 (Quests).
See `examples/mechanics_menu.json` for exact click regions and navigation.
The icon atlas is `design/mechanics-icons.png`; its prompt is in `design/prompts.md`.
Server-side menu actions remain separate from this artwork.
