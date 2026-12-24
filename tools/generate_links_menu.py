"""Generate the headerless Links page and DeluxeMenus integration."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
ROOT = Path(__file__).resolve().parents[1]

def resource_icon(kind):
    """Draw crisp 16-pixel resource symbols; these inputs regenerate the art."""
    im=Image.new('RGBA',(16,16)); d=ImageDraw.Draw(im)
    if kind=='rules':
        d.rectangle((4,2,12,12),fill='#563b27')
        d.rectangle((3,3,11,13),fill='#efd69a',outline='#896534')
        d.line((4,3,10,3),fill='#fff3c9')
        for y in (5,7,9): d.line((5,y,9,y),fill='#87613b')
        d.rectangle((8,10,10,14),fill='#d14e50');d.point((9,11),fill='#ffb274')
    elif kind=='wiki':
        d.polygon([(2,3),(6,2),(8,4),(10,2),(13,3),(13,12),(9,12),(8,14),(6,12),(2,12)],fill='#327e68')
        d.polygon([(3,3),(6,3),(7,5),(7,11),(3,10)],fill='#f8e9be')
        d.polygon([(9,5),(10,3),(12,4),(12,10),(9,11)],fill='#d3c897')
        d.line((8,5,8,12),fill='#70c39b')
        for y in (5,7,9): d.line((4,y,5,y),fill='#a19a75')
    else:
        d.ellipse((2,1,13,13),fill='#399fe8',outline='#e5f7ff')
        d.arc((4,1,11,13),80,280,fill='#143b84')
        d.line((3,7,12,7),fill='#9de7ff')
        d.polygon([(4,3),(7,2),(8,4),(7,6),(4,5)],fill='#83db57')
        d.polygon([(9,7),(12,6),(12,9),(10,12),(8,11),(8,9)],fill='#5fbb48')
        d.point((4,2),fill='#ffffff')
        d.arc((1,0,14,14),0,90,fill='#192d50')
    return im


def generate_links(text):
    spec = json.loads((ROOT/'design/links-layout.json').read_text())
    atlas = Image.open(ROOT/'design/links-icons/source.png').convert('RGBA')
    gui = ROOT/'assets/politmenu/textures/gui'
    base = Image.open(gui/'menu_6.png').convert('RGBA')
    im = Image.new('RGBA', (176,208))
    # The title origin maps y=76 to the container top; row zero starts at y=94.
    # Keep the complete frame within the 176-pixel vanilla container width.
    bottom=94+18*spec['rows']+4
    im.paste(base.crop((0,94,176,bottom)), (0,94))
    im.paste(base.crop((0,94,176,112)), (0,76))
    d=ImageDraw.Draw(im)
    d.rectangle((0,76,175,bottom-1),outline='#634a31')
    d.line((1,76,174,76),fill='#fff5d5')
    d.line((1,77,1,bottom-2),fill='#fff5d5')
    d.line((1,bottom-2,174,bottom-2),fill='#edc98d')
    # Copy only the established plaque, leaving the full-width canvas intact.
    im.paste(base.crop((18,76,158,94)), (18,76))
    text(im,'ССЫЛКИ',81)
    # Union of complete 18x18 slot cells, never a hand-approximated contour.
    zone=Image.new('L',im.size)
    zd=ImageDraw.Draw(zone)
    for entry in spec['buttons']:
        slot=entry['slot']; x=8+18*(slot%9); y=94+18*(slot//9)
        zd.rectangle((x,y,x+17,y+17),fill=255)
    # Add the frame around the slot cells so it doesn't consume icon clearance.
    inner_rim=zone.filter(ImageFilter.MaxFilter(3))
    outer_rim=zone.filter(ImageFilter.MaxFilter(5))
    shadow=Image.new('L',im.size)
    shadow.paste(outer_rim,(0,1))
    im.paste('#966d45',(0,0,176,208),shadow)
    im.paste('#493725',(0,0,176,208),outer_rim)
    im.paste('#f0d496',(0,0,176,208),inner_rim)
    im.paste('#3c3024',(0,0,176,208),zone)
    d=ImageDraw.Draw(im)
    for y in (104,173):
        d.line((36,y,139,y),fill='#b99262')
        d.line((40,y+1,135,y+1),fill='#fff0c9')
        for x in (34,141):
            d.point((x,y),fill='#b99262')
            d.point((x,y-1),fill='#b99262')
    providers=[]
    for i,entry in enumerate(spec['buttons']):
        if 'atlas_box' in entry:
            # Keep the original reference art, sized for the slot.
            art=atlas.crop(entry['atlas_box'])
            art.thumbnail((14,14),Image.NEAREST)
            if entry['id'] != 'website':
                art = art.crop((1, 1, art.width - 1, art.height - 1))
                art = ImageEnhance.Color(art).enhance(1.85)
        else:
            art=resource_icon(entry['art'])
            art=art.crop(art.getbbox())
            art.thumbnail((12,12),Image.NEAREST)
        icon=Image.new('RGBA',(16,16))
        icon.alpha_composite(art,((16-art.width)//2,(16-art.height)//2))
        icon.save(ROOT/f"design/links-icons/{entry['id']}.png")
        icon.save(gui/f"link_{entry['id']}.png")
        slot=entry['slot']; px=8+18*(slot%9); py=94+18*(slot//9)
        im.alpha_composite(icon,(px+1,py+1))
        entry['glyph']=chr(0xe730+i)
        providers.append(dict(type='bitmap',file=f"politmenu:gui/link_{entry['id']}.png",height=9,ascent=8,chars=[entry['glyph']]))
    im.save(gui/'links_menu.png')
    regions=im.copy();rd=ImageDraw.Draw(regions)
    for entry in spec['buttons']:
        slot=entry['slot'];x=8+18*(slot%9);y=94+18*(slot//9)
        rd.rectangle((x,y,x+17,y+17),outline='#ff4040')
    regions.crop((0,76,176,bottom)).resize((704,(bottom-76)*4),Image.NEAREST).save(ROOT/'previews/links_click_regions.png')
    preview=im.copy()
    back=Image.open(ROOT/'assets/politmenu/textures/item/button_back.png').convert('RGBA')
    back.thumbnail((16,16),Image.NEAREST)
    preview.alpha_composite(back,(152,94))
    preview.resize((704,832),Image.NEAREST).save(ROOT/'previews/links_menu.png')
    preview.crop((0,70,176,bottom+1)).resize((704,(bottom+1-70)*4),Image.NEAREST).save(ROOT/'previews/links_menu_detail.png')
    (ROOT/'examples/links_menu.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
    def quote(s): return "'"+s.replace("'","''")+"'"
    lines=["# Generated from design/links-layout.json by tools/generate_links_menu.py.","menu_title: '&f'","open_command: links","register_command: true",f"size: {spec['rows']*9}","items:"]
    for entry in spec['buttons']:
        url=entry.get('url')
        lines += [f"  {entry['id']}:","    material: ECHO_SHARD","    model_data: 10004",f"    slot: {entry['slot']}","    display_name: "+quote('&f'+entry['glyph']+'  &#'+entry['color']+entry['label']),"    lore:","    - "+quote('&7Официальные ресурсы &fCountryMC'),"    - "+quote('&#'+entry['color']+(url.removeprefix('https://') if url else 'Ссылка пока не добавлена')),"    - ''","    - "+quote('&eНажмите, чтобы получить ссылку' if url else '&8Скоро здесь появится ссылка')]
        if url:
            msg={'text':'','extra':[{'text':entry['glyph']+' ','font':'minecraft:default','color':'white'},{'text':entry['label']+'  ›  ','color':'#'+entry['color']},{'text':url.removeprefix('https://'),'color':'white','underlined':True}],'clickEvent':{'action':'open_url','value':url},'hoverEvent':{'action':'show_text','contents':{'text':'Открыть '+entry['label'],'color':'yellow'}}}
            actions=['[close]','[json] '+json.dumps(msg,ensure_ascii=False,separators=(',',':'))]
            for click in ('left_click_commands','right_click_commands'):
                lines += ['    '+click+':']+['    - '+quote(a) for a in actions]
    lines += ['  back:', '    material: ECHO_SHARD', '    model_data: 10002', '    slot: 8', "    display_name: '&fНазад'", '    lore:', "    - '&7Вернуться в главное меню'", '    left_click_commands:', "    - '[openguimenu] main'", '    right_click_commands:', "    - '[openguimenu] main'"]
    used={8} | {e['slot'] for e in spec['buttons']}
    lines += ['  background:','    material: ECHO_SHARD','    model_data: 10004',"    display_name: ' '",'    slots:']+['    - '+str(s) for s in range(spec['rows']*9) if s not in used]
    (ROOT/'examples/links.yml').write_text('\n'.join(lines)+'\n')
    return providers
