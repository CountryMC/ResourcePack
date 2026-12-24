# Иконки главного меню

Режим: встроенный imagegen. Референсы: первые два скриншота пользователя.
Источник для генератора: `main-menu-icons.png`.

## Исходный промпт

Use case: stylized-concept. Asset type: ONE unified pixel-art sprite atlas for a Minecraft inventory menu. Reference images are the two provided screenshots: match the tiny decorative inventory object sprites near button corners, with crisp black outline, pale ivory outer highlight, saturated gold and shaded pixel clusters. Create a transparent canvas with exactly 10 evenly spaced sprites in a strict 5-column by 2-row grid, each sprite centered in its own equal cell, no overlap, no text labels, no border panels. Top row left to right: 1) small brown merchant chest with gold clasp and a couple of coins; 2) golden crown resting above stacked gold coins; 3) red and golden wrapped gift box with bow; 4) miniature Minecraft player head and shoulder portrait with brown hair, tan face, teal tunic; 5) emerald green ender teleport pearl with bright pale highlight. Bottom row left to right: Telegram white paper plane on blue medallion; VK white recognizable VK mark on blue medallion; YouTube white play triangle on red medallion; TikTok recognizable musical note black medallion with cyan and pink accents; Discord recognizable white controller mascot on violet medallion. Low-resolution pixel-art only, each sprite designed on a roughly 24x24 logical pixel grid enlarged with nearest-neighbor square pixels. Use deliberate pixel clusters, 1 logical pixel black outlines and ivory keyline, 3-4 tone shading per material. Silhouettes must be readable at 24px, no fine noise, no antialias, no soft glow, no realistic 3D rendering. Genuine transparent background. All ten cells same size and spacing, generous transparent margins.

## Промпт очистки

Edit this sprite atlas only: preserve the exact ten sprites, their design, pixel art, colors, order and 5 columns by 2 rows placement. Clean the transparency thoroughly: remove ALL scattered white and gold speckles, grunge, noise, dust and stray pixels surrounding the ten sprites. Each sprite should retain only its own compact smooth stepped ivory pixel-art outer keyline, black outline and solid colored interior. Outside each sprite's contiguous silhouette the alpha must be exactly zero. Empty space between sprites must be completely clean and fully transparent. Keep each sprite centered in equal sized 5x2 grid cells. No text. Do not add detail or anything else. Crisp nearest neighbor pixels.


## Значки медиа без обводки

Режим: встроенный imagegen. Результат: `media-icons.png`.
В меню используются только пять нижних значков этого атласа.

Edit this pixel art sprite atlas. Preserve the top row five item sprites EXACTLY unchanged (chest, crown, gift, portrait, pearl). Edit only bottom row five social icons: remove ALL gold medal rims, ivory outer borders, black outer outline rings, and all decorative framing. Replace them with clean recognizable official-style pixel logos, with no outline or stroke: Telegram white paper plane on solid blue circle, white VK letters on solid blue rounded square, YouTube white play triangle on solid red rounded rectangle, TikTok cyan pink and white musical note with NO surrounding black disc or border, Discord white controller mark on solid violet rounded square. Keep same centers, order, equal cell positions and approximately same total size as original bottom row icons. Crisp pixel art with flat filled silhouettes, no border, no gold, no white keyline, no shadows around icons. Empty space fully transparent without speckles. Output same 5 columns by 2 rows layout. Top row unchanged. No text labels.

## Mechanics icons

Generated sprite atlas: six isolated Minecraft pixel-art objects, trophy, medieval city hall, crafting workbench, crossed swords, quest scroll, and folded world map with compass; crisp pixels, dark outline, transparent background. Source: `design/mechanics-icons.png`.

Current mechanics atlas revision: six separated inventory icons for a trophy,
small town building, crafting table, crossed swords, quest scroll, and folded
world map; designed for a 20×20 pixel grid with broad shapes, few colors, and
strong outlines. The generator adds the light keyline at the final pixel scale.

## RTP world map

Source: `rtp-world-map.png`, generated with the built-in imagegen tool.
Prompt: Flat rectangular pixel art world map, aspect ratio 3:2, deep navy ocean.
Recognizable real Earth continents: North America upper left, South America lower
left, Greenland top, Europe upper center-right, Africa below Europe, Asia upper
right, Australia lower right. No Antarctica. Classic Minecraft fantasy pixel art,
stepped pale cyan coastlines, cream beaches, green grass, forests, golden Sahara,
gray mountains and small wave marks. Low resolution appearance, limited palette,
no blur, no perspective, no frame, text, labels, pins or UI. Resize to inventory
scale with nearest-neighbor sampling. Pins are generated separately from one
shared pixel sprite by `tools/generate_rtp_menu.py`.

## Warp card icons

Source: `warps-icons.png`, generated with built-in imagegen. Seven equal horizontal
cells: End portal frame, crossed iron swords, purple/gold ender loot chest, paired
PvP cages with red/blue banners, golden bell, ivory skull, gold trophy. Transparent
background, isolated chunky pixel-art objects, dark outlines and ivory keylines,
restrained shading, readable at inventory size, no labels, glow or particles.
The generator trims each cell and reduces it to 14 or 20 logical pixels according
to label height. Second-row card anchors are 18, 20, 23 and 25 for symmetry.

## Warp globe icon

Source: `warps-globe.png`, generated with built-in imagegen. Isolated round Earth
globe, chunky 20×20 pixel-art appearance, deep blue ocean, green Eurasia and Africa,
tan desert, white arctic ice, dark navy outline and ivory keyline. Transparent
background, no pedestal, frame, text, glow or surrounding elements.
Warp cards use solid palette fills without hatching. Icons are centered in the
body beneath the label band; two-line cards use 12px icons to keep labels clear.
