"""Render the RTP bitmap layer and slot previews from repeatable source assets."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]


def generate_rtp(text):
    spec = json.loads((ROOT / 'design/rtp-layout.json').read_text())
    gui = ROOT / 'assets/politmenu/textures/gui'
    im = Image.open(gui / 'menu_6.png').convert('RGBA')
    text(im, 'РАНДОМ ТЕЛЕПОРТ', 81)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((7, 93, 168, 201), radius=3, fill='#201b21', outline='#765738')
    d.rectangle((9, 95, 166, 199), fill='#123059')
    atlas = Image.open(ROOT / 'design/rtp-world-map.png').convert('RGB')
    atlas = atlas.resize((158, 105), Image.NEAREST)
    im.paste(atlas, (9, 95))
    d = ImageDraw.Draw(im)
    d.line((10,94,165,94), fill='#ead5a0')
    # One shared, pixel-exact red location pointer for every destination.
    pin = Image.new('RGBA', (11, 14))
    p = ImageDraw.Draw(pin)
    p.polygon([(3,0),(7,0),(10,3),(10,7),(6,12),(5,13),(4,12),(0,7),(0,3)], fill='#fff4d8')
    p.polygon([(3,1),(7,1),(9,3),(9,7),(5,12),(1,7),(1,3)], fill='#651f35')
    p.polygon([(3,2),(7,2),(8,3),(8,6),(5,10),(2,6),(2,3)], fill='#e94748')
    p.line((3,2,6,2), fill='#ff9a85')
    p.rectangle((4,4,6,6), fill='#681e32')
    p.point((4,4), fill='#fff1d8')
    pin.save(ROOT / 'design/rtp-pin.png')
    for zone in spec['zones']:
        x,y = zone['marker']
        im.alpha_composite(pin, (x-5,y-6))
    im.save(gui / 'rtp_menu.png')
    preview = im.copy()
    back = Image.open(ROOT / 'assets/politmenu/textures/item/button_back.png').convert('RGBA')
    back.thumbnail((16,16), Image.NEAREST)
    preview.alpha_composite(back, (153+(16-back.width)//2,95+(16-back.height)//2))
    preview.resize((704,832), Image.NEAREST).save(ROOT / 'previews/rtp_menu.png')
    overlay = preview.copy()
    grid = ImageDraw.Draw(overlay)
    for zone in spec['zones']:
        for slot in zone['slots']:
            x=8+18*(slot%9); y=94+18*(slot//9)
            grid.rectangle((x,y,x+17,y+17), outline='#ffcd75')
    overlay.resize((704,832), Image.NEAREST).save(ROOT / 'previews/rtp_click_regions.png')
    (ROOT / 'examples/rtp_menu.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2)+'\n')
