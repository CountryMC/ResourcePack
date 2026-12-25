"""Build all test town tabs from the supplied town artwork."""
from pathlib import Path
import generate_town_icons
import town_forest
import town_resources
import town_frame
import json
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
textures = root/'assets/civland/textures/font'
fonts = root/'assets/civland/font'
source = Image.open(root/'design/town-reference.png').convert('RGB')
accent = '#00e4b4'
white = '#f6f7fa'
muted = '#bcbcc5'
ink = '#08181c'
providers = [dict(type='space', advances={chr(0xe800+360+i):i for i in range(-360,361)})]
# Keep the atlas order stable across regenerations.
alphabet = ''.join(map(chr, range(33, 127))) + ''.join(map(chr, range(0x400, 0x460))) + '⛀₭'
treasury_icon = "treasury"
icons = [None,(553,442,616,494),(976,443,1060,493),
         (132,713,190,772),(554,708,626,771),(972,710,1054,773)]


def bitmap(name, image, rows, height=9, ascent=7):
    assert max(image.size) <= 256
    file = 'town_view_'+name+'.png'
    image.save(textures/file)
    return dict(type='bitmap',file='civland:font/'+file,height=height,ascent=ascent,chars=rows)


# A fixed ink width keeps Adventure cursor compensation exact.
glyphs = {}
# The next opaque bitmap row covers anything below nine game pixels.
# Keep the original advances and fit the entire ink box inside that row.
height = 9
for advance, size in [(5,16),(6,19),(7,19),(9,26),(11,32)]:
    w,h = 2*(advance-1),2*height
    face = ImageFont.truetype('consolab.ttf' if advance == 5 else 'arialbd.ttf',size)
    parts = [dict(type='space',advances={' ':advance})]
    for start in range(0,len(alphabet),80):
        seq = alphabet[start:start+80]
        atlas = Image.new('RGBA',(w*10,h*((len(seq)+9)//10)))
        for j,c in enumerate(seq):
            tile = Image.new('RGBA',(w,h))
            scratch = Image.new('RGBA',(64,64))
            ImageDraw.Draw(scratch).text((32,32),c,font=face,anchor='mm',fill='white')
            box = scratch.getbbox()
            if box:
                mark = scratch.crop(box)
                if mark.width > w or mark.height > h:
                    mark = mark.resize((min(w,mark.width),min(h,mark.height)),Image.Resampling.LANCZOS)
                y = min(h-mark.height, max(0,box[1]-32+h//2-1))
                if advance >= 9:
                    # Align lowercase, digits and punctuation on one baseline.
                    y = min(h-mark.height, max(0,h+box[1]-face.getbbox('0',anchor='mm')[3]-32))
                tile.alpha_composite(mark,((w-mark.width)//2,y))
            if c in '⛀₭':
                symbol = 'coins' if c == '⛀' else 'kantri'
                coin = Image.open(root/f'assets/minecraft/textures/icons/{symbol}.png').convert('RGBA')
                tile = Image.new('RGBA',(w,h))
                size = min(w,h) if c == '⛀' else w
                tile.alpha_composite(coin.resize((size,size),Image.Resampling.NEAREST),((w-size)//2,(h-size)//2))
            tile.putpixel((w-1,0),(255,255,255,1))
            glyphs[advance,c] = tile
            atlas.paste(tile,(j%10*w,j//10*h))
        parts.append(bitmap(f'type_{advance}_{start}',atlas,
                            [seq[j:j+10].ljust(10,'\0') for j in range(0,len(seq),10)],height,7))
    (fonts/f'town_view_{advance}.json').write_text(json.dumps(dict(providers=parts),indent=2),'utf8')


def rect(x,y,r,b,fill,radius=0,line=None):
    draw.rounded_rectangle((2*x,2*y,2*r-1,2*b-1),radius*2,fill=fill,outline=line,width=1)


def text(x,y,s,size=8,color=white,center=False):
    face = ImageFont.truetype('segoeuib.ttf',round(size*2))
    draw.text((2*x,2*y),s,font=face,anchor='mm' if center else 'lm',fill=color)


def value(x,y,s,step=5,color=white):
    for c in s:
        if c in '⛀₭':
            panel.alpha_composite(glyphs[step,c],(2*x,2*y))
        elif c!=' ':
            mask=glyphs[step,c].getchannel('A')
            panel.paste(color,(2*x,2*y,2*x+mask.width,2*y+mask.height),mask)
        x+=step


# Use the original pack images without scaling or inheriting the amount color.
currency_colors = {'coins':'#a3a3a3','kantri':'#f4d03f'}
for code, symbol in enumerate(('coins','kantri'),0xe434):
    providers.append(dict(type='bitmap',file=f'minecraft:icons/{symbol}.png',
                          height=10,ascent=8,chars=[chr(code)]))


def amount(x,y,width,number,symbol,right=False):
    available = width - 14
    step = next(s for s in (7,6,5) if len(number)*s <= available)
    start = x + available - len(number)*step if right else x
    value(start,y,number,step,currency_colors[symbol])
    icon = Image.open(root/f'assets/minecraft/textures/icons/{symbol}.png').convert('RGBA')
    panel.alpha_composite(icon,(2*(start+len(number)*step+4),2*y-2))


def right_value(right,y,s,step=5,color=white):
    start = right - len(s)*step
    value(start,y,s,step,color)
    return start


def button(left,right,y,title,primary=False):
    rect(left,y+1,right,y+17,accent if primary else '#303b4b',2,
         '#56ffdc' if primary else '#435064')
    text((left+right)/2,y+8.5,title,7.7,ink if primary else white,True)


def card(x,y,width,title,icon,height=61):
    rect(x,y,x+width,y+height,'#191d21',4,'#2b3137')
    if isinstance(icon,int):
        sprite = source.crop(icons[icon])
        sprite.thumbnail((39,29),Image.Resampling.LANCZOS)
        panel.paste(sprite,(x*2+32-sprite.width//2,2*y+24-sprite.height//2))
    else:
        sprite = Image.open(generate_town_icons.folder/f'{icon}.png')
        if icon != treasury_icon:
            sprite = sprite.resize((32,32),Image.Resampling.NEAREST)
        panel.alpha_composite(sprite,(x*2+32-sprite.width//2,2*y+24-sprite.height//2))
    size = 16
    while ImageFont.truetype('segoeuib.ttf',size).getlength(title) > (width-44)*2:
        size -= 1
    text(x+26,y+11.5,title,size/2,muted)


def export_hints(first, positions):
    # Split the right half of each header so only the icon carries a hover event.
    info = Image.open(generate_town_icons.folder/'info.png')
    for index,pos in enumerate(positions,first):
        column = pos%3
        y = 18*(9 if pos < 3 else 16)
        x = 2*(105+118*column)
        panel.alpha_composite(info,(x+2,y+1))
        left = 120*(2*column+1)
        edges = [left,x,x+20,left+120]
        for part,(start,end) in enumerate(zip(edges,edges[1:])):
            crop = panel.crop((start,y,end,y+18))
            assert crop.getbbox()==(0,0,crop.width,18)
            providers.append(bitmap(f'hint_{index}_{part}',crop,[chr(0xe700+index*3+part)]))



def header(active=0):
    rect(0,0,360,207,'#101316',4,'#384149')
    sky=source.crop((798,82,1376,322)).resize((345,104),Image.Resampling.LANCZOS)
    # Fade into the title area and leave the close control in the artwork.
    mask=Image.new('L',sky.size)
    for x in range(sky.width):
        ImageDraw.Draw(mask).line((x,0,x,103),min(255,int(x*1.65)))
    panel.paste(sky,(373,2),mask)
    shield=source.crop((110,135,247,291)).resize((68,77),Image.Resampling.LANCZOS)
    panel.paste(shield,(21,15))
    for x in range(373,572):
        for y in range(64,99):
            a = min(1,(572-x)/70)*min(1,(y-64)/8,(99-y)/8)*0.63
            panel.putpixel((x,y),tuple(round(v*(1-a)+14*a) for v in panel.getpixel((x,y))[:3])+(255,))
    rect(127,14,181,30,'#102526',2,'#25746d')
    rect(1,54,359,72,'#15181d')
    for i,tab in enumerate(['Главная','Экономика','Уровень','Разделы']):
        text(45+90*i,62,tab,9.5,white if i == active else muted,True)
    rect(1,71,359,72,'#30353d')
    rect(11+90*active,70,79+90*active,72,accent,1)


def home():
    for i,title in enumerate(['Казна','Территория','Жители','Государство','Здания','Инвентарь города']):
        card(5+i%3*118,76+i//3*64,114,title,treasury_icon if i == 0 else i)
    button(10,59,117,'Пополнить',True)
    button(62,113,117,'Снять')
    button(130,230,117,'Карта и участки')
    button(247,349,117,'Все жители')
    button(10,59,180,'Создать',True)
    button(62,113,180,'Найти')
    button(130,230,180,'Все здания')
    button(247,349,180,'Открыть инвентарь')


def caption(name, code, width, title=None):
    image = Image.new('RGBA', (2*width,18))
    brush = ImageDraw.Draw(image)
    if title:
        brush.text((0,9),title,font=ImageFont.truetype('segoeuib.ttf',15),anchor='lm',fill=muted)
    else:
        brush.rounded_rectangle((0,4,9,13),4,fill='#00e598')
    image.putpixel((2*width-1,0),(255,255,255,1))
    providers.append(bitmap(name,image,[chr(code)]))
    return image


def counter(x,y,count,suffix):
    value(x,y,count,7)
    start = x + len(count)*7 + 5
    panel.alpha_composite(suffix,(2*start,2*y))
    return start + suffix.width//2


def export():
    for start,end in ((0,12),(12,23)):
        for col in range(0,6,2):
            tile=panel.crop((col*120,start*18,(col+2)*120,end*18))
            rows=[''.join(chr(0xe000+c*23+r) for c in (col,col+1)) for r in range(start,end)]
            providers.append(bitmap(f'0_{start}_{col}',tile,rows))
    for col in range(4):
        providers.append(bitmap(f'tabs_0_{col}',panel.crop((180*col,108,180*(col+1),144)),
                                [chr(0xe400+col*2+i) for i in range(2)]))


panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
generate_town_icons.generate()
header()
home()
export_hints(0,range(6))
export()
for i,(l,r) in enumerate([(600,672),(672,720)]):
    providers.append(bitmap(f'corner_{i}',panel.crop((l,0,r,36)),[chr(0xe480+i*2+j) for j in range(2)]))

region=panel.crop((0,360,240,396))
button(10,59,180,'Открыть',True)
providers.append(bitmap('nation',panel.crop((0,360,120,396)),['\ue420','\ue421']))
panel.paste(region,(0,360))
built = caption('built',0xe430,40,'построено')
occupied = caption('occupied',0xe431,26,'занято')
dot = caption('online',0xe432,5)
amount(12,99,100,'4 000.00','coins')
value(130,99,'1/19',7)
value(248,99,'1/6',7)
value(318,99,'онлайн',5,muted)
online_x = right_value(313,99,'1',7,muted)
panel.alpha_composite(dot,(2*(online_x-9),198))
value(12,162,'Без государства',5)
counter(130,162,'0/27',built)
counter(248,162,'0/18',occupied)
def preview_header():
    value(51,9,'ssd',11)
    value(131,18,'Уровень',5,accent)
    right_value(177,18,'1',7,accent)
    info = 'Мэр thed1ller_  -  Основан '
    value(51,36,info,5,muted)
    value(51+5*len(info),36,'25.12.2026',7,muted)


preview_header()
panel.save(root/'design/town-view-home.png')


panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(1)
card(5,76,232,'Казна города',treasury_icon)
card(241,76,114,'Биржа заказов','orders')
text(248,103,'Комиссия',7.4,muted)
button(10,117,117,'Пополнить',True)
button(123,231,117,'Снять')
button(247,349,117,'Открыть биржу')
for i,(title,icon,note) in enumerate([
        ('Дневной налог','daily_tax','Списывается из казны'),
        ('Подоходный налог','income_tax','С доходов жителей'),
        ('До сбора','collection','На момент открытия')]):
    x = 5+118*i
    card(x,140,114,title,icon)
    rect(x+7,177,x+107,178,'#2b3137')
    text(x+7,188,note,7.4,muted)

def export_page(name,tab_base,base):
    for col in range(4 if tab_base is not None else 0):
        providers.append(bitmap(f'{name}_tabs_{col}',panel.crop((180*col,108,180*(col+1),144)),
                                [chr(tab_base+col*2+i) for i in range(2)]))
    for start,end in ((8,16),(16,23)):
        for col in range(0,6,2):
            tile=panel.crop((col*120,start*18,(col+2)*120,end*18))
            rows=[''.join(chr(base+c*15+r-8) for c in (col,col+1)) for r in range(start,end)]
            providers.append(bitmap(f'{name}_{start}_{col}',tile,rows))


export_hints(6,[1,2,3,4,5])
export_page('eco',0xe410,0xe600)
# Optional button for residents with balance access.
rect(121,78,179,90,'#10332f',3,'#267e70')
text(150,83.5,'История',8,accent,True)
providers.append(bitmap('eco_history',panel.crop((240,144,360,180)),['\uf780','\uf781']))
# The base card keeps its caption for viewers without tax editing rights.
rect(129,176,232,198,'#191d21')
button(130,230,180,'Изменить налог')
providers.append(bitmap('eco_edit_tax',panel.crop((240,360,480,396)),
                        ['\ue660\ue662','\ue661\ue663']))
preview_header()
amount(12,99,218,'4 000.00','coins')
right_value(348,99,'2.5%',7,'#ffca52')
amount(12,162,100,'150.00','coins')
value(130,162,'5%',7,'#ffca52')
value(248,162,'12ч 35м 8с',7,accent)
panel.save(root/'design/town-view-eco.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(2)
rect(5,76,240,202,'#191d21',4,'#314547')
# Match row 9's counter baseline, allowing for Cyrillic descenders.
level_title_y=84.5
text(12,level_title_y,'Карта развития',9.5)
terrain=town_forest.forest()
mask=Image.new('L',terrain.size)
pen=ImageDraw.Draw(mask)
pen.rounded_rectangle((0,0,469,201),8,255)
pen.rectangle((0,0,469,12),255)
panel.paste(terrain,(10,202),mask)
rect(243,76,355,202,'#191d21',4,'#2b3137')
text(250,level_title_y,'Уровень',9.5)
rect(250,98,348,99,'#333a41')
text(250,112,'Из казны',7.4,muted)
button(249,349,162,'Требования')
export_hints(11,[1,2])
export_page('levels',0xe440,0xe100)
digits = town_forest.digit_atlas()
providers.append(bitmap('map_digits',digits,[''.join(chr(0xe570+i) for i in range(10))],ascent=8))
for i,(col,row,x) in enumerate(town_forest.NODES):
    city=town_forest.settlement(i+1)
    city.save(generate_town_icons.folder/f'city_{i+1}.png')
    variants=[]
    for state in range(3):
        tile=town_forest.marker(panel,i,state,city)
        code=0xe580+i*15+state*5
        providers.append(bitmap(f'level_{i}_{state}',tile,[chr(code+j) for j in range(5)]))
        variants.append(tile)
    active=1 if i==1 else 0 if i==0 else 2
    panel.paste(variants[active],(col*120,row*18))
    mask=digits.crop(((i+1)*12,0,(i+2)*12,18)).getchannel('A')
    y=(row+4)*18-2
    panel.paste(ink if active==1 else accent if active==0 else white,(x*2-6,y,x*2+6,y+18),mask)
button(249,349,180,'Повысить',True)
providers.append(bitmap('upgrade',panel.crop((480,360,720,396)),['\ue540\ue542','\ue541\ue543']))
preview_header()
value(99,81,'1/6',7,accent)
value(296,81,'2',7,white)
amount(288,108,60,'800.00','coins',True)
value(250,135,'или',5,muted)
amount(288,135,60,'450','kantri',True)
panel.save(root/'design/town-view-levels.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(3)
for i,(title,icon,one,two) in enumerate([
        ('Управление','access','Права доступа','Флаги города'),
        ('Власть и оборона','defence','Политика','Военное дело'),
        ('Владения','district','Квартиры','Лагеря'),
        ('Хозяйство','storage','Здания','Инвентарь'),
        ('Город','district_map','Карта и участки','Жители'),
        ('Навигация','sections','Главная','Обычное меню')]):
    x,y=5+i%3*118,76+i//3*64
    card(x,y,114,title,icon)
    top=99 if i<3 else 162
    button(x+6,x+108,top,one)
    button(x+6,x+108,top+18,two,i==5)
export_hints(15,range(6))
export_page('sections',0xe450,0xe200)
preview_header()
panel.save(root/'design/town-view-sections.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header()
card(5,76,350,'Государства','nations',125)
text(216,86,'Страница',7.4,muted)
for i in range(4):
    rect(12,95+18*i,348,96+18*i,'#2b3137')
rect(180,96,181,167,'#2b3137')
button(130,230,180,'На главную',True)
export_hints(21,[2])
export_page('nations',None,0xe300)
preview_header()
panel_before_nav=panel.copy()
for col,title,code in [(0,'Предыдущая',0xe550),(4,'Следующая',0xe554)]:
    button(10+col*60,110+col*60,180,title)
    providers.append(bitmap(f'nations_{col}_button',panel.crop((120*col,360,120*col+240,396)),
                            [chr(code+i)+chr(code+i+2) for i in range(2)]))
panel=panel_before_nav
draw=ImageDraw.Draw(panel)
right_value(330,81,'1/1',7,accent)
value(15,99,'Пока нет государств',5,muted)
panel.save(root/'design/town-view-nations.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(2)
rect(5,76,240,202,'#191d21',4,'#314547')
text(12,level_title_y,'Ресурсы',9.5)
text(126,level_title_y,'Страница',7.4,muted)
for i in range(5):
    rect(12,98+i*18,232,99+i*18,'#2b3137')
rect(121,99,122,170,'#2b3137')
rect(243,76,355,202,'#191d21',4,'#2b3137')
text(250,level_title_y,'Уровень',9.5)
rect(250,98,348,99,'#333a41')
text(250,112,'Из казны',7.4,muted)
button(249,349,180,'К уровням',True)
empty_requirements=panel.copy()
export_hints(13,[1,2])
export_page('requirements',None,0xeb00)
plain=panel.copy()
for col,title,code in [(0,'Предыдущая',0xeb80),(2,'Следующая',0xeb84)]:
    button(10+col*60,110+col*60,180,title)
    providers.append(bitmap(f'requirements_{col}_button',panel.crop((120*col,360,120*col+240,396)),
                            [chr(code+i)+chr(code+i+2) for i in range(2)]))
panel=plain
draw=ImageDraw.Draw(panel)
resources={}
for i,name in enumerate(town_resources.MATERIALS):
    sprite=town_resources.sprite(name)
    sprite.save(generate_town_icons.folder/f'resource_{name}.png')
    atlas=Image.new('RGBA',(28,36))
    atlas.paste(sprite,(0,4))
    for y in (0,18):
        atlas.putpixel((27,y),(255,255,255,1))
    resources[name]=sprite
    providers.append(bitmap('resource_'+name,atlas,[chr(0xec00+i*2),chr(0xec01+i*2)]))
sample=[
    ('cobblestone','Булыжник',64,192),('carrot','Морковь',128,128),
    ('sweet_berries','Сладкие ягоды',32,128),('gravel','Гравий',80,128),
    ('sand','Песок',144,128),('copper_ingot','Медный слиток',8,40),
    ('raw_iron','Необр. железо',0,24),('bread','Хлеб',16,16)]


def preview_requirements(name,items):
    preview_header()
    right_value(215,81,'1/1',7,accent)
    value(296,81,'2',7,white)
    amount(288,108,60,'800.00','coins',True)
    value(250,135,'или',5,muted)
    amount(288,135,60,'450','kantri',True)
    for i,(key,label,have,need) in enumerate(items):
        x,y=12+i%2*114,99+i//2*18
        panel.alpha_composite(resources[key],(2*x-2,2*y+4))
        value(x+16,y,label,5)
        value(x+16,y+9,f'{have}/{need}',7,accent if have>=need else '#ffca52')
    panel.save(root/f'design/town-view-{name}.png')


preview_requirements('requirements',sample)
panel=empty_requirements
draw=ImageDraw.Draw(panel)
rect(10,79,124,94,'#191d21')
text(12,level_title_y,'Не хватает',9.5)
export_hints(22,[1,2])
export_page('missing',None,0xed00)
button(249,349,162,'Купить за кантрикоины')
providers.append(bitmap('buy_level',panel.crop((480,324,720,360)),
                        [chr(0xeb88+i)+chr(0xeb8a+i) for i in range(2)]))
preview_requirements('missing',[entry for entry in sample if entry[2]<entry[3]])

def management_title(title):
    header(3)
    rect(5,76,355,202,'#191d21',4,'#2b3137')
    draw.line([(32,161),(24,169),(32,177)],fill=accent,width=3)
    text(22,84,title,9)


def management_icon(name,x,y):
    with Image.open(generate_town_icons.folder/f'{name}.png') as icon:
        panel.alpha_composite(icon.resize((26,26),Image.Resampling.NEAREST),(2*x,2*y-13))


def toggle(x,y,on):
    rect(x-21,y-6,x+21,y+6,'#103a35' if on else '#282e37',4,'#1c7664' if on else '#414a57')
    center=x+(12 if on else -12)
    draw.ellipse((2*center-7,2*y-7,2*center+6,2*y+6),fill=accent if on else '#87909f')
    text(x+(-6 if on else 6),y-.5,'Вкл' if on else 'Выкл',7,accent if on else muted,True)


def switch_tiles(name,col,row,x,base):
    background=panel.crop((120*col,18*row,120*(col+1),18*(row+2)))
    for state in range(2):
        toggle(x,9*row+9,state)
        tile=panel.crop((120*col,18*row,120*(col+1),18*(row+2)))
        providers.append(bitmap(f'{name}_{state}',tile,[chr(base+2*state+i) for i in range(2)]))
        panel.paste(background,(120*col,18*row))


panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
management_title('Права доступа')
for j,label in enumerate(['Ставить','Ломать','Механизмы','Предметы']):
    text(150+j*60,84,label,7.6,muted,True)
for i,label in enumerate(['Жители','Друзья города','Государство','Союзники','Чужаки','Друзья жителя']):
    y=99+18*i
    rect(11,y-9,118,y-8,'#2b3137')
    management_icon(f'group_{i}',11,y)
    text(29,y-.5,label,8)
export_hints(24,[0])
export_page('permissions',None,0xee00)
switch_tiles('permission',2,10,150,0xeef0)
switch_tiles('permission_edge',5,10,330,0xeef4)
preview_header()
for i,states in enumerate(['1111','0000','0000','0000','0000','1111']):
    for j,state in enumerate(states):
        toggle(150+60*j,99+18*i,state=='1')
panel.save(root/'design/town-view-permissions.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
management_title('Флаги города')
text(229,84,'Наведи на флаг для подсказки',7.4,muted)
rect(180,99,181,189,'#314047')
flags=[('pvp','Бои между игроками'),('fire','Распространение огня'),
       ('explosion','Разрушения от взрывов'),('villager','Торговля с жителями'),
       ('exp','Опыт за мобов'),('spawner','Разрушение спавнеров'),
       ('friendly_fire','Огонь по своим'),('public','Телепорт для гостей'),
       ('open','Свободное вступление'),('mob_harm','Урон мирным мобам')]
for i,(icon,label) in enumerate(flags):
    x,y=12+i//5*175,108+18*(i%5)
    rect(x,y-9,x+108,y-8,'#2b3137')
    management_icon('flag_'+icon,x,y)
    text(x+18,y-.5,label,7.6)
export_hints(25,[0])
export_page('flags',None,0xef00)
for side in range(2):
    switch_tiles('flag_'+str(side),2+3*side,11,150+side*180,0xeff0+4*side)
preview_header()
for i in range(10):
    toggle(150+180*(i//5),108+18*(i%5),i in (3,4))
panel.save(root/'design/town-view-flags.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(3)
for i,(title,icon,action) in enumerate([
        ('Друзья города','town_friends','Список друзей'),
        ('Враги города','town_enemies','Список врагов'),
        ('Пакты','treaty','Все пакты'),
        ('Политический строй','political_system','Выбрать строй'),
        ('Форма правления','government','Выбрать форму'),
        ('Санкции','sanctions','Все санкции')]):
    x=5+i%3*118
    card(x,76+i//3*64,114,title,icon)
    button(x+6,x+108,117 if i<3 else 180,action)
text(248,166,'Введено',7.4,muted)
text(248,175,'Против нас',7.4,muted)
export_hints(26,range(6))
export_page('politics',None,0xf100)
preview_header()
value(12,99,'4/10',7,accent)
value(130,99,'2',7,white)
value(248,99,'3/7',7,accent)
value(12,162,'Либерализм',7)
value(12,171,'Смена доступна',5,accent)
value(130,162,'Республика',7)
value(130,171,'Смена: 3д 12ч',5,'#ffca52')
right_value(348,162,'1/10',7,white)
right_value(348,171,'2',7,'#ff8585')
panel.save(root/'design/town-view-politics.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(3)
for i,(title,icon) in enumerate([('Рейды','raids'),('Войны','wars'),('Влияние','influence')]):
    card(5+i*118,76,114,title,icon,125)
    rect(12+i*118,96,112+i*118,97,'#2b3137')
for i,label in enumerate(['До атаки','Защита от рейда','Помощь в рейде']):
    text(12,103+27*i,label,7.5,muted)
text(130,103,'До следующей войны',7.5,muted)
text(130,130,'Нейтралитет',7.5,muted)
button(11,113,180,'Список рейдов')
button(129,231,162,'Список войн')
button(129,231,180,'Нейтралитет',True)
for i,region in enumerate(['Сев. Америка','Юж. Америка','Европа','Африка','Азия','Австралия']):
    text(248,103+18*i,region,7.6,muted)
    if i<5:
        rect(248,113+18*i,348,114+18*i,'#2b3137')
export_hints(32,[0,1,2])
export_page('military',None,0xf200)
preview_header()
value(12,108,'2ч 15м 9с',7,'#ffca52')
value(12,135,'Уже доступно',7,accent)
value(12,162,'Уже доступно',7,accent)
value(130,108,'Уже доступно',7,accent)
value(130,135,'03д 12ч 45м 08с',6,accent)
for i,points in enumerate(['12.5','2.0','135.0','0.0','84.0','6.5']):
    right_value(348,99+18*i,points,7,accent)
panel.save(root/'design/town-view-military.png')

# Shared nested screens. Keep the 360px advance for every row, including the map.
list_icons=['group_0','raids','district','town_friends','town_enemies','treaty','district_map',
            'sanctions','political_system','government','raids','wars','orders','treasury','nations','storage']
badges=[]
for i,name in enumerate(list_icons):
    sprite=Image.open(generate_town_icons.folder/f'{name}.png').convert('RGBA')
    sprite.thumbnail((20,18),Image.Resampling.NEAREST)
    badge=Image.new('RGBA',(20,18))
    badge.alpha_composite(sprite,((20-sprite.width)//2,(18-sprite.height)//2))
    badge.putpixel((19,0),(255,255,255,1))
    providers.append(bitmap('badge_'+str(i),badge,[chr(0xf600+i)]))
    badges.append(badge)

# Button labels are drawn last, starting 5 pixels above the second row.
actions=[dict(type='space',advances={' ':5})]
for start in range(0,len(alphabet),80):
    seq=alphabet[start:start+80]
    atlas=Image.new('RGBA',(80,28*((len(seq)+9)//10)))
    for j,c in enumerate(seq):
        atlas.paste(glyphs[5,c],(8*(j%10),28*(j//10)))
    actions.append(bitmap(f'action_{start}',atlas,
                          [seq[k:k+10].ljust(10,'\0') for k in range(0,len(seq),10)],14,12))
(fonts/'town_action.json').write_text(json.dumps(dict(providers=actions),indent=2),'utf8')


for step in (6,7):
    parts=[dict(type='space',advances={' ':step})]
    w=2*(step-1)
    for start in range(0,len(alphabet),80):
        seq=alphabet[start:start+80]
        atlas=Image.new('RGBA',(w*10,28*((len(seq)+9)//10)))
        for j,c in enumerate(seq):
            atlas.paste(glyphs[step,c],(w*(j%10),28*(j//10)))
        parts.append(bitmap(f'choice_{step}_{start}',atlas,
                            [seq[k:k+10].ljust(10,chr(0)) for k in range(0,len(seq),10)],14,12))
    (fonts/f'town_choice_{step}.json').write_text(json.dumps(dict(providers=parts),indent=2),'utf8')


panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(1)
rect(5,76,355,202,'#191d21',4,'#2b3137')
button(130,230,180,'Назад',True)
for i in range(5):
    y=90+18*i
    if i:
        rect(16,y,344,y+0.5,'#2b333b')
export_hints(39,[2])
export_page('history',None,0xf800)

# Each transparent icon is drawn from the second strip, seven pixels above its origin.
directions=[]
for i,(bg,fg) in enumerate([('#39282b','#f49a94'),('#283039',muted),('#17372f','#66d8b8')]):
    badge=Image.new('RGBA',(28,28))
    pen=ImageDraw.Draw(badge)
    pen.rounded_rectangle((2,2,25,25),7,fill=bg)
    if i==1:
        pen.rectangle((8,13,19,15),fill=fg)
    else:
        pen.line((9,18,18,9),fill=fg,width=3)
        pen.rectangle((9,8,19,10),fill=fg)
        pen.rectangle((17,8,19,18),fill=fg)
        if i==2:
            badge=badge.transpose(Image.Transpose.ROTATE_180)
    badge.putpixel((27,0),(255,255,255,1))
    directions.append(badge)
    providers.append(bitmap(f'history_direction_{i}',badge,[chr(0xf860+i)],14,14))

preview_header()
panel.alpha_composite(badges[13],(24,162))
value(28,81,'История баланса',7)
right_value(330,81,'Стр. 1',5,muted)
for i,(label,stamp,delta) in enumerate([
        ('Присоединение территории','25.12 22:20','-1.178'),
        ('Присоединение территории','25.12 22:20','-1.166'),
        ('Пополнение казны','25.12 22:19','+500.00'),
        ('Присоединение территории','25.12 22:19','-1.14'),
        ('Присоединение территории','25.12 21:17','-1.128')]):
    y=90+18*i
    value(17,y+4,stamp,5,'#a2afbb')
    income=delta.startswith('+')
    panel.alpha_composite(directions[2 if income else 0],(166,2*y+4))
    value(103,y+4,label,6,'#e0e6eb')
    right_value(343,y+4,delta,6,'#66d8b8' if income else '#f49a94')
button(250,350,180,'Следующая')
panel.save(root/'design/town-view-history.png')


def nested_header():
    header(3)
    rect(5,76,355,202,'#191d21',4,'#2b3137')
    rect(12,95,348,96,'#314047')
    button(130,230,180,'Назад',True)


def sample_button(col,row,label):
    x=col*60
    button(x+10,x+110,row*9,'')
    value(x+(120-5*len(label))//2,row*9+4,label,5)


panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
nested_header()
export_hints(35,[2])
export_page('list',None,0xf300)
list_base=panel.copy()
preview_header()
panel.alpha_composite(badges[0],(24,162))
value(28,81,'Жители города',7)
right_value(330,81,'1/2',7,accent)


def list_cell(side,row):
    x,y=side*180,row*9
    left,right=(x+10,x+178) if side==0 else (x+5,x+170)
    rect(left,y,right,y+17,'#212930',2,'#303a43')
    rect(left+3,y+4,left+5,y+13,'#269884',1)
    draw.line([(2*right-18,2*y+12),(2*right-13,2*y+17),(2*right-18,2*y+22)],fill='#9caebd',width=2)


for i,(label,note) in enumerate([('theD1ller','Мэр'),('Мира','Заместитель мэра'),('Виктор','Житель'),
                                  ('Иван','Строитель'),('Анна','Житель'),('Глеб','Житель'),
                                  ('Роман','Житель'),('София','Житель')]):
    side,row=i%2,11+2*(i//2)
    list_cell(side,row)
    if i<2:
        for col in range(3):
            start=120*(side*3+col)
            code=0xf660+i*6+col*2
            providers.append(bitmap(f'entry_{i}_{col}',panel.crop((start,198,start+120,234)),
                                    [chr(code),chr(code+1)]))
    x=195 if side else 20
    value(x,row*9,label,6)
    value(x,row*9+9,note,5,muted)
sample_button(4,20,'Следующая')
panel.save(root/'design/town-view-list.png')
for filename,title,badge,items in [
    ('system','Политический строй',8,['Коммунизм','Либерализм','Капитализм','Либертарианство','Фашизм','Консерватизм','Социализм','Сбросить политический строй']),
    ('government','Форма правления',9,['Монархия','Демократия','Республика','Теократия','Олигархия','Диктатура','Технократия','Военная хунта']),
    ('buildings','Здания города',15,['Общественные здания','Технологические','Военные здания','Экономические','Производящие здания','Очереди строительства','Информация']),
    ('ranks','Ранг: thed1ller_',0,['Житель','Заместитель мэра','Воин','Строитель','Фермер','Рыболов','Военачальник','Духовенство'])]:
    panel=list_base.copy()
    draw=ImageDraw.Draw(panel)
    preview_header()
    panel.alpha_composite(badges[badge],(24,162))
    value(28,81,title,7)
    if filename in ('government','ranks'):
        right_value(330,81,'1/2',7,accent)
        sample_button(4,20,'Следующая')
    for i,name in enumerate(items):
        side,row=i%2,11+2*(i//2)
        list_cell(side,row)
        step=min(7,139//len(name))
        assert step>=5
        value(195 if side else 20,row*9+4,name,step)
    panel.save(root/f'design/town-view-{filename}.png')


panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
nested_header()
export_hints(36,[2])
export_page('detail',None,0xf400)
plain=panel.copy()
for row in (18,20):
    for col in (0,4):
        code=0xf620+int(col==4)*4+int(row==18)*8
        sample_button(col,row,'')
        x,y=col*120,row*18
        providers.append(bitmap(f'control_{col}_{row}',panel.crop((x,y,x+240,y+36)),
                                [chr(code+i)+chr(code+i+2) for i in range(2)]))
panel=plain
draw=ImageDraw.Draw(panel)
preview_header()
resident=panel.copy()
panel.alpha_composite(badges[11],(24,162))
value(28,81,'Нейтралитет',7)
for i,label in enumerate(['Осталось: 03д 12ч 45м 08с','','Срок покупки: 3 дн.     Общий лимит: 14 дн.',
                          '','Стоимость: 750.00 ⛀','Цена за день: 250.00 ⛀']):
    key,sep,data=label.partition(': ')
    value(14,99+9*i,key+sep,5,muted)
    value(14+5*len(key+sep),99+9*i,data,5,accent)
for col,row,label in [(0,18,'- 1 день'),(4,18,'+ 1 день'),(0,20,'Купить'),(4,20,'Сбросить')]:
    sample_button(col,row,label)
panel.save(root/'design/town-view-detail.png')
panel=resident
draw=ImageDraw.Draw(panel)
panel.alpha_composite(badges[0],(24,162))
value(28,81,'thed1ller_',7)
value(14,99,'Мэр',5)
for i,(key,data) in enumerate([('Последний онлайн','25.12.2026 18:17'),('Вступил','25.12.2026 01:08'),
                               ('Баланс','9995700.00 ⛀'),('Статус','В сети'),('Возможность полёта','Да')]):
    value(14,108+9*i,key+':',5,muted)
    value(24+5*len(key),108+9*i,data,5,accent)
sample_button(0,20,'Изменить ранг')
sample_button(4,20,'Исключить')
panel.save(root/'design/town-view-resident.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(3)
rect(5,76,240,202,'#191d21',4,'#314547')
rect(243,76,355,202,'#191d21',4,'#2b3137')
text(12,84,'Карта участков',9.5)
text(250,84,'Обозначения',8.5)
button(249,349,180,'Назад',True)
legend=[('Вы здесь','#f6f7fa','#475770'),('Ваш город',accent,'#155747'),
        ('Дом','#ffdc78','#715627'),('Лагерь','#f4ac63','#673d29'),
        ('Чужой город','#ff8989','#622f3b'),('Свободно','#91a3b8','#293543')]
def map_symbol(i,cx,cy,color):
    def polygon(points):
        draw.polygon([(cx+x,cy+y) for x,y in points],color)
    if i==0:
        polygon([(0,-10),(-8,9),(0,5),(8,9)])
    elif i==2:
        polygon([(-9,0),(0,-9),(9,0)])
        draw.rectangle((cx-6,cy,cx+5,cy+7),color)
    elif i==3:
        polygon([(-10,7),(0,-8),(10,7)])
    else:
        radius=2 if i==5 else 4
        draw.rounded_rectangle((cx-radius,cy-radius,cx+radius-1,cy+radius-1),2,color)

for i,(label,color,bg) in enumerate(legend):
    y=101+i*13
    rect(250,y-6,264,y+6,bg,2,color)
    map_symbol(i,514,2*y,color)
    text(269,y,label,8.5,white if i==0 else muted)
export_hints(37,[2])
export_page('map',None,0xf500)
providers.append(bitmap('map_edge',panel.crop((0,180,12,216)),[chr(0xf640),chr(0xf641)]))
cells=[]
for i,(_,color,bg) in enumerate(legend):
    rect(6,90,32,108,'#191d21')
    rect(7,91,31,107,bg,2,color if i!=5 else '#394959')
    map_symbol(i,38,198,color)
    tile=panel.crop((12,180,64,216))
    cells.append(tile)
    providers.append(bitmap('map_cell_'+str(i),tile,[chr(0xf642+i*2+j) for j in range(2)]))
preview_header()
for row,line in enumerate(['555551155','551111555','551211155','551101554','555335444','555555544']):
    for col,c in enumerate(line):
        panel.paste(cells[int(c)],(12+52*col,180+36*row))
panel.save(root/'design/town-view-map.png')

panel=Image.new('RGBA',(720,414))
draw=ImageDraw.Draw(panel)
header(3)
rect(5,76,355,202,'#191d21',4,'#2b3137')
text(12,84,'Инвентарь',9)
rect(11,95,348,96,'#314047')
for row in range(4):
    for x in (13,188):
        rect(x-2,99+row*18,x+157,116+row*18,'#212930',2,'#303a43')
rect(249,77,348,93,accent,2,'#56ffdc')
text(298,84,'Открыть сундук',7.7,ink,True)
button(130,230,180,'Назад',True)
export_hints(38,[1])
export_page('storage',None,0xf700)
preview_header()
value(80,81,'5/18',7,accent)
for i,(key,label,count) in enumerate([('stripped_oak_wood','Обтёс. древесина дуба','128'),('oak_planks','Дубовые доски','64'),
                                      ('stripped_oak_log','Обтёсанный дуб','64'),('oak_log','Дубовое бревно','64')]):
    x,y=13+175*(i%2),99+i//2*18
    panel.alpha_composite(resources[key],(2*x,2*y+4))
    value(x+19,y+4,label,6 if len(label)*6<=128-len(count)*6 else 5)
    right_value(x+153,y+4,count,6,accent)
panel.save(root/'design/town-view-storage.png')

panel=Image.new('RGBA',(480,90),'#101316')
draw=ImageDraw.Draw(panel)
sky=source.crop((798,82,1298,322)).resize((254,88),Image.Resampling.LANCZOS)
mask=Image.new('L',sky.size)
for x in range(254):
    ImageDraw.Draw(mask).line((x,0,x,87),min(255,x*2))
panel.paste(sky,(225,1),mask)
panel.paste(source.crop((110,135,247,291)).resize((54,62),Image.Resampling.LANCZOS),(16,14))
text(44,17,'Управление',10)
text(44,29,'городом',10,accent)
for side in range(2):
    providers.append(bitmap(f'input_{side}',panel.crop((240*side,0,240*side+240,90)),
                            [chr(0xf760+side+2*i) for i in range(5)]))
panel.save(root/'design/town-view-input.png')

# Render the caption above the slots. The two adjacent items share the click action.
items=fonts.parent/'items'
models=fonts.parent/'models/item'
icons=textures.parent/'item'
for directory in (items,models,icons):
    directory.mkdir(parents=True,exist_ok=True)
(items/'town_blank.json').write_text(json.dumps({'model':{'type':'minecraft:empty'}},indent=2),'utf8')
(items/'town_return.json').write_text(json.dumps({'model':{'type':'minecraft:model','model':'civland:item/town_return'}},indent=2),'utf8')
(models/'town_return.json').write_text(json.dumps({
    'parent':'minecraft:item/generated',
    'textures':{'layer0':'civland:item/town_return'},
    'display':{'gui':{'scale':[3,3,1]}}
},indent=2),'utf8')
caption=Image.new('RGBA',(128,128))
pen=ImageDraw.Draw(caption)
pen.line([(22,54),(12,64),(22,74)],fill=ink,width=5)
pen.text((73,62),'Назад',font=ImageFont.truetype('segoeuib.ttf',26),anchor='mm',fill=ink)
caption.save(icons/'town_return.png')

chest=[dict(type='space',advances={chr(0xe000):-8})]
for rows in range(2,7):
    h=114+18*rows
    img=Image.new('RGBA',(176,h),'#101316')
    g=ImageDraw.Draw(img)
    g.rectangle((0,0,175,h-1),outline='#43545d')
    g.rectangle((1,1,174,15),fill='#192428')
    icon=Image.open(generate_town_icons.folder/'storage.png').convert('RGBA')
    icon.thumbnail((12,12),Image.Resampling.NEAREST)
    img.alpha_composite(icon,(7,8-icon.height//2))
    g.text((23,8),'Инвентарь города',font=ImageFont.truetype('segoeuib.ttf',9),anchor='lm',fill=white)
    def slots(y,nav=False):
        for col in range(9):
            x=7+18*col
            if nav and 3<=col<=5: continue
            g.rounded_rectangle((x,y,x+17,y+17),2,fill='#1c252c' if nav else '#26313b',
                                outline='#394752')
    for row in range(rows):
        slots(17+row*18,row==rows-1)
    nav_y=17+18*(rows-1)
    g.rounded_rectangle((61,nav_y,114,nav_y+17),3,fill=accent,outline='#56fbd7')
    for row in range(4):
        slots(h-83+18*row+(4 if row==3 else 0))
    g.line((8,h-90,167,h-90),fill='#35444a')
    chest.append(bitmap(f'chest_{rows}',img,[chr(0xe000+rows)],h,13))
    if rows==3:
        preview=img.resize((352,h*2),Image.Resampling.NEAREST)
        preview.alpha_composite(caption.resize((96,96),Image.Resampling.NEAREST),(128,2*nav_y-30))
        preview.save(root/'design/town-view-chest.png')
(fonts/'town_chest.json').write_text(json.dumps(dict(providers=chest),indent=2),'utf8')

panel=Image.new('RGBA',(184,40))
draw=ImageDraw.Draw(panel)
rect(0,0,92,20,'#252f3c',3,'#48566a')
text(46,9.5,'Закрыть',9,white,True)
providers.append(bitmap('close',panel,['\ue470'],20,13))
providers.append(town_frame.generate(fonts))
(fonts/'town_view.json').write_text(json.dumps(dict(providers=providers),indent=2),'utf8')
