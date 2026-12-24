#!/usr/bin/env python3
"""Deterministic pixel UI, using the existing politmenu frame. Requires Pillow."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / 'assets/politmenu/textures/gui'
# Narrow, square 4×6 lettering inspired by the reference menu labels.
# Wider letters keep their natural shapes instead of being squeezed to fit.
LETTERS = {
'А':'0110/1001/1111/1001/1001/1001',
'Б':'1111/1000/1110/1001/1001/1110',
'В':'1110/1001/1110/1001/1001/1110',
'Г':'1111/1000/1000/1000/1000/1000',
'Д':'01110/01010/01010/10001/11111/10001',
'Е':'1111/1000/1110/1000/1000/1111',
'Ж':'10101/10101/01110/10101/10101/10101',
'З':'1110/0001/0110/0001/0001/1110',
'И':'1001/1001/1011/1101/1001/1001',
'Й':'0110/1001/1011/1101/1001/1001',
'К':'1001/1010/1100/1010/1001/1001',
'Л':'0111/0101/0101/0101/0101/1001',
'М':'10001/11011/10101/10001/10001/10001',
'Н':'1001/1001/1111/1001/1001/1001',
'О':'1111/1001/1001/1001/1001/1111',
'П':'1111/1001/1001/1001/1001/1001',
'Р':'1110/1001/1110/1000/1000/1000',
'С':'1111/1000/1000/1000/1000/1111',
'Т':'11111/00100/00100/00100/00100/00100',
'У':'1001/1001/0111/0001/0001/1110',
'Ф':'00100/01110/10101/10101/01110/00100',
'Х':'1001/1001/0110/1001/1001/1001',
'Ц':'10010/10010/10010/10010/11111/00001',
'Ч':'1001/1001/1111/0001/0001/0001',
'Ш':'10101/10101/10101/10101/10101/11111',
'Щ':'101010/101010/101010/101010/111110/000001',
'Ы':'1001/1001/1101/1011/1011/1101',
'Ь':'1000/1000/1110/1001/1001/1110',
'Э':'1110/0001/0111/0001/0001/1110',
'Ю':'10010/10101/11101/10101/10101/10010',
'Я':'0111/1001/0111/0101/1001/1001',
' ':'00/00/00/00/00/00',
}


def text(im, label, y, center=None, color='#ffffff'):
    glyphs = [LETTERS[c].split('/') for c in label.upper()]
    width = sum(len(g[0])+1 for g in glyphs)-1
    assert width <= im.width-6, (label, width, im.width)
    x = ((im.width if center is None else center*2)-width)//2
    d=ImageDraw.Draw(im)
    # Thin letter faces with a shadow exactly one pixel down, without sideways offset.
    for offset,col in [(1,'#171719'),(0,color)]:
        xx=x
        for glyph in glyphs:
            for yy,row in enumerate(glyph):
                for dx,p in enumerate(row):
                    if p=='1':d.point((xx+dx,y+yy+offset),fill=col)
            xx+=len(glyph[0])+1

PALETTES = {
'shop':('#143c52','#37849c','#8ed8de'), 'donate':('#783100','#e58b0d','#ffe37c'),
'free':('#66301a','#b95b29','#ffc478'), 'media':('#30245d','#6654a4','#b6adf1'),
'profile':('#552148','#aa5683','#f9bad4'), 'teleport':('#284619','#679530','#c6eb75')}
PALETTES['silver']=('#424448','#a3a3a3','#e5e5e5')

def panel(w,h,palette,pattern=0):
    dark,base,light=palette
    im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),radius=3,fill='#211b19')
    d.rounded_rectangle((1,1,w-2,h-2),radius=2,fill=dark)
    d.rounded_rectangle((2,2,w-3,h-3),radius=1,fill=base)
    d.line((3,2,w-4,2),fill=light);d.line((2,3,2,h-4),fill=light)
    # Three distinct engraved hatch motifs, kept inside the card body.
    # Tonal highlights accompany the dark grooves without competing with labels.
    mid=tuple((a*3+b)//4 for a,b in zip(
        tuple(bytes.fromhex(base[1:])),tuple(bytes.fromhex(light[1:]))))
    for y in range(13,h-3):
        for x in range(3,w-3):
            if pattern==0:
                # Paired diagonal hatching with periodic breaks.
                stripe=(x+y)%16
                broken=((x-y)//6)%4!=0
                groove=broken and stripe in (0,1,5)
                highlight=broken and stripe in (2,6)
            elif pattern==1:
                # Nested chevrons, alternating direction in horizontal bands.
                ridge=abs((x%24)-12)
                stripe=(y+ridge)%12
                groove=stripe in (0,1,5)
                highlight=stripe in (2,6)
            else:
                # Woven diagonal lattice with open diamond centers.
                rising=(x+y)%18
                falling=(x-y)%18
                groove=rising in (0,1) or falling in (0,1)
                highlight=not groove and (rising==2 or falling==2)
            if groove:d.point((x,y),fill=dark)
            elif highlight:d.point((x,y),fill=mid)
    d.rectangle((3,3,w-4,11),fill=dark)
    d.line((3,12,w-4,12),fill=light)
    d.line((3,h-3,w-4,h-3),fill=dark)
    return im

def sprite(kind, size):
    """Extract a sprite from the imagegen atlas and fit it to inventory pixels."""
    names=['shop','donate','free','profile','teleport','telegram','vk','youtube','tiktok','discord']
    index=names.index(kind)
    source='media-icons.png' if index>=5 else 'main-menu-icons.png'
    atlas=Image.open(ROOT/'design'/source).convert('RGBA')
    # Explicit sprite bounds exclude unused cell margins in the generated atlas.
    boxes=[(58,94,416,396),(448,59,790,386),(816,62,1170,404),
           (1200,79,1538,399),(1577,73,1930,406),
           (92,460,378,746),(468,466,767,736),(838,492,1142,712),
           (1273,480,1466,718),(1593,467,1905,736)]
    box=boxes[index]
    tile=atlas.crop(tuple(round(v*(atlas.width/1983 if i%2==0 else atlas.height/793)) for i,v in enumerate(box)))
    if index>=5:
        # Clip the generated logos to their unframed brand silhouettes.
        # This keeps unused atlas pixels out of the small UI icons.
        mask=Image.new('L',tile.size)
        md=ImageDraw.Draw(mask)
        if kind=='telegram':
            md.ellipse((0,0,tile.width-1,tile.height-1),fill=255)
        elif kind=='tiktok':
            points=[(1366,480),(1401,480),(1401,507),(1433,530),(1465,530),
                    (1465,564),(1416,555),(1401,543),(1401,671),(1386,700),
                    (1360,716),(1320,716),(1290,694),(1273,668),(1273,636),
                    (1293,605),(1320,587),(1350,587),(1350,622),(1324,622),
                    (1310,639),(1310,657),(1327,676),(1349,676),(1366,658)]
            md.polygon([(round((x-box[0])*tile.width/(box[2]-box[0])),
                         round((y-box[1])*tile.height/(box[3]-box[1]))) for x,y in points],fill=255)
        else:
            md.rounded_rectangle((0,0,tile.width-1,tile.height-1),radius=tile.height//9,fill=255)
        from PIL import ImageChops
        tile.putalpha(ImageChops.multiply(tile.getchannel('A'),mask))
    tile.thumbnail((size,size),Image.NEAREST)
    return tile


def icon(im,kind):
    size=64 if kind=='donate' else 42
    tile=sprite(kind,size)
    im.alpha_composite(tile,(im.width-tile.width-2,im.height-tile.height-2))


def social(im):
    # Stagger the medallions like the decorative item clusters in the references.
    for name,x,y in [('telegram',2,12),('vk',19,12),('youtube',36,12),
                     ('tiktok',10,21),('discord',28,21)]:
        tile=sprite(name,26)
        im.alpha_composite(tile,(x*2,y*2))


def navigation(label,active):
    palette=('#6d2b08','#b74e0a','#e29539') if active else ('#9a410c','#f78421','#ffdc8a')
    im=panel(52,18,palette);d=ImageDraw.Draw(im)
    # Beveled edges match the raised / recessed orange reference tabs.
    d.line((4,3,47,3),fill='#6d2b08' if active else '#fff1be')
    d.line((3,4,3,13),fill='#6d2b08' if active else '#ffd694')
    d.line((4,15,47,15),fill='#eeaa4a' if active else '#9b3c05')
    d.rectangle((4,4,47,13),fill='#71300e' if active else '#a9450d')
    text(im,label,7 if active else 6,color='#b87b49' if active else '#ffffff')
    return im


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    base=Image.open(GUI/'menu_6.png').convert('RGBA')
    text(base,'ГЛАВНОЕ МЕНЮ',81)
    base=base.resize((352,416),Image.NEAREST)
    cards=[('shop','МАГАЗИН',0,0,2,1),('donate','ДОНАТ',3,0,3,3),('free','ХАЛЯВА',6,0,2,6),
           ('media','МЕДИА',0,2,2,18),('profile','ПРОФИЛЬ',6,2,2,24),('teleport','ТЕЛЕПОРТ',3,3,1,30)]
    buttons=[]
    patterns={'shop':0,'donate':1,'free':2,'media':1,'profile':0,'teleport':2}
    for kind,label,col,row,rows,anchor in cards:
        card=panel(52,rows*18-2,PALETTES[kind],patterns[kind]);text(card,label,5)
        card=card.resize((104,(rows*18-2)*2),Image.NEAREST)
        if kind=='media':social(card)
        elif kind!='teleport':icon(card,kind)
        card.save(GUI/f'card_{kind}.png')
        base.alpha_composite(card,((8+col*18)*2,(94+row*18)*2))
        if kind=='teleport':
            # Corner ornament extends into the spare row, without covering the label.
            tile=sprite('teleport',26)
            base.alpha_composite(tile,((8+col*18+43)*2,(94+row*18+11)*2))
        slots=[(row+dy)*9+col+dx for dy in range(rows) for dx in range(3)]
        buttons.append(dict(id=kind,label=label,slot=anchor,size=[3,rows],slots=slots))
    # A bitmap glyph must fit Minecraft's 256×256 glyph atlas page.
    base.resize((176,208),Image.NEAREST).save(GUI/'main_menu.png')
    tabs=[('money','ДЕНЮЖКИ'),('main','ОСНОВНОЕ'),('mechanics','МЕХАНИКИ')]
    for selected,(name,_) in enumerate(tabs):
        overlay=Image.new('RGBA',base.size)
        for col,(key,label) in enumerate(tabs):
            tab=navigation(label,col==selected)
            overlay.alpha_composite(tab.resize((104,36),Image.NEAREST),((8+col*54)*2,184*2))
            for active in (False,True):navigation(label,active).save(GUI/f'tab_{key}_{"active" if active else "inactive"}.png')
        overlay.resize((176,208),Image.NEAREST).save(GUI/f'nav_{name}.png')
        preview=base.copy();preview.alpha_composite(overlay)
        if name=='main':
            out=ROOT/'previews';out.mkdir(exist_ok=True)
            preview=preview.resize((176,208),Image.NEAREST)
            preview.resize((704,832),Image.NEAREST).save(out/'main_menu.png')
    # Money page uses its own full-frame glyph and the existing selected tab overlay.
    money=Image.open(GUI/'menu_6.png').convert('RGBA')
    text(money,'ГЛАВНОЕ МЕНЮ',81)
    money=money.resize((352,416),Image.NEAREST)
    money_cards=[('countrycoins','КАНТРИКОИНЫ',0,2,'donate',0),
                 ('exchange','ОБМЕННИК',3,2,'shop',1),
                 ('coins','МОНЕТЫ',6,2,'silver',2),
                 ('earnings','ЗАРАБОТОК',18,1,'teleport',0),
                 ('market','МИРОВОЙ РЫНОК',21,2,'shop',2),
                 ('services','УСЛУГИ',24,1,'media',1),
                 ('bets','СТАВКИ',27,1,'free',2),
                 ('orders','ОРДЕР',33,1,'profile',0)]
    money_buttons=[]
    for key,label,slot,rows,color,pattern in money_cards:
        col,row=slot%9,slot//9
        card=panel(52,rows*18-2,PALETTES[color],pattern)
        if key in ('countrycoins','market'):
            # Split long labels across two quiet bands without compressing glyphs.
            lines=('КАНТРИ','КОИНЫ') if key=='countrycoins' else ('МИРОВОЙ','РЫНОК')
            d=ImageDraw.Draw(card);d.rectangle((3,3,48,20),fill=PALETTES[color][0])
            d.line((3,21,48,21),fill=PALETTES[color][2])
            text(card,lines[0],4);text(card,lines[1],13)
        else:
            text(card,label,5)
        card=card.resize((104,(rows*18-2)*2),Image.NEAREST)
        if key in ('countrycoins','coins'):
            filename='countrycoin-20x20.png' if key=='countrycoins' else 'coins-v3-20x20.png'
            tile=Image.open(ROOT/'design/currency-icons'/filename).convert('RGBA').resize((32,32),Image.NEAREST)
            card.alpha_composite(tile,(card.width-tile.width-4,card.height-tile.height-4))
        elif key=='exchange':
            # Pixel-for-pixel exchange emblem, with a dark outline and metal bevels.
            from PIL import ImageFilter
            pixels=[
                '..............',
                '.........hh...',
                '..hhhhhhhhlh..',
                '.hggggggggglh.',
                '.hggggggggglhl',
                '..sssssssgllh.',
                '.........ssh..',
                '..............',
                '..ww..........',
                '.wllwwwwwwww..',
                'wllccccccccww.',
                '.wllccccccccw.',
                '..wwddddddddd.',
                '...dd.........',
            ]
            palette={'h':'#fff0aa','g':'#e5ad31','l':'#f8d45c','s':'#a66e16',
                     'w':'#f7f7f7','c':'#bcbcbc','d':'#777777'}
            emblem=Image.new('RGBA',(14,14))
            for y,pixel_row in enumerate(pixels):
                assert len(pixel_row)==14
                for x,pixel in enumerate(pixel_row):
                    if pixel!='.': emblem.putpixel((x,y),tuple(bytes.fromhex(palette[pixel][1:]))+(255,))
            mask=emblem.getchannel('A')
            outline=mask.filter(ImageFilter.MaxFilter(3))
            framed=Image.new('RGBA',emblem.size,'#25272a');framed.putalpha(outline)
            framed.alpha_composite(emblem)
            card.alpha_composite(framed.resize((28,28),Image.NEAREST),(38,37))
        elif rows==2:
            icon(card,'shop')
        money.alpha_composite(card,((8+col*18)*2,(94+row*18)*2))
        slots=[(row+dy)*9+col+dx for dy in range(rows) for dx in range(3)]
        money_buttons.append(dict(id=key,label=label,slot=slot,size=[3,rows],slots=slots))
    money.resize((176,208),Image.NEAREST).save(GUI/'money_menu.png')
    money_preview=money.copy()
    money_nav=Image.open(GUI/'nav_money.png').convert('RGBA').resize((352,416),Image.NEAREST)
    money_preview.alpha_composite(money_nav)
    money_preview.resize((176,208),Image.NEAREST).resize((704,832),Image.NEAREST).save(ROOT/'previews/money_menu.png')
    write_json(ROOT/'examples/money_menu.json',dict(rows=6,font='politmenu:main_menu',
        title='\ue724\ue726\ue725\ue721',title_color='white',slot_indexing='zero_based',
        transparent_item=dict(material='ECHO_SHARD',custom_model_data=10004),buttons=money_buttons,
        navigation=[dict(id='money',label='ДЕНЮЖКИ',slots=[45,46,47],title='\ue724\ue726\ue725\ue721'),
                    dict(id='main',label='ОСНОВНОЕ',slots=[48,49,50],title='\ue724\ue720\ue725\ue722'),
                    dict(id='mechanics',label='МЕХАНИКИ',slots=[51,52,53],title='\ue724\ue727\ue725\ue723')]))
    # Mechanics page: six 3x2 action cards, each with a separate click region.
    mechanics=Image.open(GUI/'menu_6.png').convert('RGBA')
    text(mechanics,'ГЛАВНОЕ МЕНЮ',81)
    mechanics=mechanics.resize((352,416),Image.NEAREST)
    atlas=Image.open(ROOT/'design/mechanics-icons.png').convert('RGBA')
    mechanics_cards=[('events','ИВЕНТЫ',0,'donate',0),('city','ГОРОД',3,'free',1),
                     ('crafts','КРАФТЫ',6,'shop',2),('duels','ДУЭЛИ',18,'profile',2),
                     ('world_map','КАРТА МИРА',21,'teleport',0),('quests','КВЕСТЫ',24,'media',1)]
    atlas_index={'events':0,'city':1,'crafts':2,'duels':3,'quests':4,'world_map':5}
    mechanics_buttons=[]
    for key,label,slot,color,pattern in mechanics_cards:
        col,row=slot%9,slot//9
        card=panel(52,34,PALETTES[color],pattern)
        if key=='world_map':
            d=ImageDraw.Draw(card);d.rectangle((3,3,48,20),fill=PALETTES[color][0])
            d.line((3,21,48,21),fill=PALETTES[color][2])
            text(card,'КАРТА',4);text(card,'МИРА',13)
        else:
            text(card,label,5)
        card=card.resize((104,68),Image.NEAREST)
        n=atlas_index[key]
        tile=atlas.crop((n*atlas.width//6,0,(n+1)*atlas.width//6,atlas.height))
        # Ignore faint generated background specks when trimming the sprite.
        alpha=tile.getchannel('A').point(lambda value: 255 if value >= 192 else 0)
        tile.putalpha(alpha)
        bbox=alpha.getbbox()
        if bbox: tile=tile.crop(bbox)
        # Reduce the illustration with area sampling before snapping it to the
        # logical pixel grid. Nearest sampling directly from the large atlas
        # aliases tiny highlights into noise at inventory scale.
        from PIL import ImageEnhance
        # Include the one-pixel keyline in the same 21px maximum used by
        # the other illustrated cards; the two-line map label needs less height.
        limit=10 if key=='world_map' else 19
        tile.thumbnail((limit,limit),Image.LANCZOS)
        tile=ImageEnhance.Contrast(tile).enhance(1.12)
        alpha=tile.getchannel('A').point(lambda value:255 if value>=110 else 0)
        tile.putalpha(alpha)
        # Add a one-logical-pixel ivory keyline outside the illustrated sprite.
        from PIL import ImageFilter
        padded=Image.new('RGBA',(tile.width+2,tile.height+2))
        padded.alpha_composite(tile,(1,1))
        outline=padded.getchannel('A').filter(ImageFilter.MaxFilter(3))
        framed=Image.new('RGBA',padded.size,'#fff4d8')
        framed.putalpha(outline)
        framed.alpha_composite(padded)
        tile=framed
        tile=tile.resize((tile.width*2,tile.height*2),Image.NEAREST)
        card.alpha_composite(tile,(card.width-tile.width-2,card.height-tile.height-2))
        mechanics.alpha_composite(card,((8+col*18)*2,(94+row*18)*2))
        slots=[(row+dy)*9+col+dx for dy in range(2) for dx in range(3)]
        mechanics_buttons.append(dict(id=key,label=label,slot=slot,size=[3,2],slots=slots))
    mechanics.resize((176,208),Image.NEAREST).save(GUI/'mechanics_menu.png')
    mechanics_preview=mechanics.copy()
    mechanics_preview.alpha_composite(Image.open(GUI/'nav_mechanics.png').convert('RGBA').resize((352,416),Image.NEAREST))
    mechanics_preview.resize((176,208),Image.NEAREST).resize((704,832),Image.NEAREST).save(ROOT/'previews/mechanics_menu.png')
    navigation_items=[dict(id='money',label='ДЕНЮЖКИ',slots=[45,46,47],title='\ue724\ue726\ue725\ue721'),
                      dict(id='main',label='ОСНОВНОЕ',slots=[48,49,50],title='\ue724\ue720\ue725\ue722'),
                      dict(id='mechanics',label='МЕХАНИКИ',slots=[51,52,53],title='\ue724\ue727\ue725\ue723')]
    write_json(ROOT/'examples/mechanics_menu.json',dict(rows=6,font='politmenu:main_menu',
        title='\ue724\ue727\ue725\ue723',title_color='white',slot_indexing='zero_based',
        transparent_item=dict(material='ECHO_SHARD',custom_model_data=10004),buttons=mechanics_buttons,navigation=navigation_items))
    from generate_rtp_menu import generate_rtp
    generate_rtp(text)
    from generate_warps_menu import generate_warps
    generate_warps(text,panel,PALETTES,sprite)
    from generate_links_menu import generate_links
    link_providers=generate_links(text)
    providers=[{'type':'space','advances':{'\ue724':-8,'\ue725':-177}}]
    for char,file in [('\ue72a','links_menu'),('\ue729','warps_menu'),('\ue728','rtp_menu'),('\ue727','mechanics_menu'),('\ue726','money_menu'),('\ue720','main_menu'),('\ue721','nav_money'),('\ue722','nav_main'),('\ue723','nav_mechanics')]:
        providers.append(dict(type='bitmap',file=f'politmenu:gui/{file}.png',ascent=89,height=208,chars=[char]))
    providers.extend(link_providers)
    write_json(ROOT/'assets/politmenu/font/main_menu.json',dict(providers=providers))
    default_path=ROOT/'assets/minecraft/font/default.json'
    default=json.loads(default_path.read_text(encoding='utf-8'))
    owned={'politmenu:gui/'+name+'.png' for name in ('links_menu','warps_menu','rtp_menu','main_menu','money_menu','mechanics_menu','nav_money','nav_main','nav_mechanics')}
    default['providers']=[p for p in default['providers'] if p.get('file') not in owned and not p.get('file','').startswith('politmenu:gui/link_') and not
        (p.get('type')=='space' and '\ue724' in p.get('advances',{}))]
    default['providers']=providers+default['providers']
    write_json(default_path,default)
    write_json(ROOT/'examples/main_menu.json',dict(rows=6,font='politmenu:main_menu',title='\ue724\ue720\ue725\ue722',
        title_color='white',slot_indexing='zero_based',transparent_item=dict(material='ECHO_SHARD',custom_model_data=10004),
        buttons=buttons,navigation=[dict(id=k,label=v,slots=list(range(45+i*3,48+i*3)),
        title=('\ue724\ue726\ue725\ue721' if k=='money' else ('\ue724\ue727\ue725\ue723' if k=='mechanics' else '\ue724\ue720\ue725'+chr(0xe721+i)))) for i,(k,v) in enumerate(tabs)]))
    Image.new('RGBA',(16,16)).save(ROOT/'assets/politmenu/textures/item/menu_hitbox.png')
    write_json(ROOT/'assets/politmenu/models/item/menu_hitbox.json',{'parent':'minecraft:item/generated','textures':{'layer0':'politmenu:item/menu_hitbox'}})

if __name__=='__main__':main()
