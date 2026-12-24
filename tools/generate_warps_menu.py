"""Generate warp cards using the shared menu frame and illustrated assets."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]

def generate_warps(text,panel,palettes,sprite):
    spec=json.loads((ROOT/'design/warps-layout.json').read_text())
    im=Image.open(ROOT/'assets/politmenu/textures/gui/menu_6.png').convert('RGBA')
    text(im,'ВАРПЫ',81)
    atlas=Image.open(ROOT/'design/warps-icons.png').convert('RGBA')
    icons=['portal','pvp','case','cabins','skup','anarchy','tops']
    for c in spec['buttons']:
        w,h=c['size'][0]*18-2,34
        card=panel(w,h,palettes[c['palette']],c['slot']%3)
        # Keep all text, including second lines, above a quiet label band.
        draw=ImageDraw.Draw(card)
        draw.rectangle((3,13,w-4,h-4),fill=palettes[c['palette']][1])
        bottom=19 if len(c['lines'])==2 else 11
        draw.rectangle((2,3,w-3,bottom),fill=palettes[c['palette']][0])
        draw.line((3,bottom+1,w-4,bottom+1),fill=palettes[c['palette']][2])
        if c['id']=='rtp':
            art=Image.open(ROOT/'design/warps-globe.png').convert('RGBA')
            alpha=art.getchannel('A').point(lambda a:255 if a>=192 else 0)
            art.putalpha(alpha)
            art=art.crop(alpha.getbbox())
            art.thumbnail((20,20),Image.LANCZOS)
            art.putalpha(art.getchannel('A').point(lambda a:255 if a>=128 else 0))
            card.alpha_composite(art,((w-art.width)//2,13+(20-art.height)//2))
        else:
            index=icons.index(c['id'])
            tile=atlas.crop((index*atlas.width//7,0,(index+1)*atlas.width//7,atlas.height))
            alpha=tile.getchannel('A').point(lambda a:255 if a>=192 else 0)
            tile.putalpha(alpha)
            box=alpha.getbbox()
            if box:tile=tile.crop(box)
            limit=12 if len(c['lines'])==2 else 20
            tile.thumbnail((limit,limit),Image.LANCZOS)
            tile.putalpha(tile.getchannel('A').point(lambda a:255 if a>=128 else 0))
            body_top=bottom+2
            card.alpha_composite(tile,((w-tile.width)//2,body_top+(h-1-body_top-tile.height)//2))
        for i,label in enumerate(c['lines']):
            band=Image.new('RGBA',(w+2,20))
            text(band,label,4)
            card.alpha_composite(band,(-1,i*8))
        im.alpha_composite(card,(8+c['slot']%9*18,94+c['slot']//9*18))
    im.save(ROOT/'assets/politmenu/textures/gui/warps_menu.png')
    back=Image.open(ROOT/'assets/politmenu/textures/item/button_back.png').convert('RGBA')
    back.thumbnail((16,16),Image.NEAREST);im.alpha_composite(back,(153,95))
    im.resize((704,832),Image.NEAREST).save(ROOT/'previews/warps_menu.png')
    (ROOT/'examples/warps_menu.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
