"""Town icons and the original silver treasury from the supplied reference."""
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

design = Path(__file__).resolve().parents[1]/'design'
folder = design/'town-icons'
colors = dict(k='101521', b='384259', s='7085a0', l='b8d5e0', w='fffceb',
              a='fff4a8', y='ffcc49', o='ea8b24', d='995022', f='623329',
              h='aaffea', t='23e3bc', g='08998e', m='165566',
              p='f6d69d', n='cd9760', r='ff6555', v='b53741')

sprites = {
'orders': """
......kkkk......
...kkkyllykkk...
..kgghyaayghgk..
.ktwppyyyyppgtk.
.ktwwwwwwwwngtk.
.ktwsbbbbwwngtk.
.ktwwwwwwwwngtk.
.ktwsbbbbbwngtk.
.ktwwwwwwkkkgtk.
.ktwsbbkkayaykk.
.ktwwwkawyyyydk.
.ktpppkyyaayodk.
.kggggkoyyyoodk.
..kmmmmkddddkk..
...kkkkkkkkkk...
................
""",
'daily_tax': """
..kkkkkkkkkkk...
.kawwwwwwwwwnk..
.kwwppppppppnk..
.kwbbbbbbbwpnk..
.kwwwwwwwwwpnk..
.kwbbbbwwwypnk..
.kwwwwwwwwwpnk..
.kwbbbbbbwwpnk..
.kwwwwwwwvvvnk..
.kwpppppvrwrvk..
.kwnnnnnvrrrvk..
.kpppppppvvvnk..
.kpnkpnkvpvrvk..
.knk.knkvkkvvk..
.k...k..k..kk...
................
""",
'income_tax': """
................
..kkkkk.....kk..
.kwhhhtk...khhk.
.khgmgtk..khtgk.
.ktmkmgk.khtgk..
.ktgmggkkhtgk...
..kgggkkhtgk....
...kkkkhtgkkkk..
.....khtgkhhhtk.
....khtgkhgmgtk.
...khtgkktmkmgk.
..khtgk.ktgmggk.
.khtgk...kgggk..
.kggk.....kkk...
..kk............
................
""",
'collection': """
.....kkkkkk.....
...kkayyyyokk...
..kayoottooook..
.kaymhhhhhhmyok.
.kymhttwttthmok.
kymhttkwtttthmok
kymhttkwtttthmok
kymhttkwwttthmok
komhttkkwwtthmok
komhtttkkwtthmok
.kymhttttkthmok.
.koymhhhhhhmydk.
..koymmmmmyydk..
...kkoyyyydkk...
.....kkkkkk.....
................
"""
}


def navigation_icons():
    def reset():
        nonlocal icon, brush
        icon = Image.new('RGBA',(16,16))
        brush = ImageDraw.Draw(icon)

    def save(name):
        icon.save(folder/f'{name}.png')

    def box(x,y,r,b,c):
        brush.rectangle((x,y,r,b),'#'+colors[c])

    def line(points,c,width=1):
        brush.line(points,'#'+colors[c],width)

    def poly(points,c):
        brush.polygon(points,'#'+colors[c])

    icon = brush = None
    reset()
    for x in (1,12):
        box(x,3,x+2,6,'o')
        box(x+1,4,x+1,5,'k')
    box(6,9,9,12,'o')
    box(4,12,11,14,'d')
    box(5,12,10,12,'y')
    poly([(3,2),(12,2),(12,7),(9,10),(6,10),(3,7)],'y')
    line([(3,2),(12,2)],'a')
    line([(4,3),(4,6),(6,8)],'w')
    line([(11,3),(11,7),(9,9)],'o')
    save('levels')
    reset()
    for h,c in [(4,'m'),(2,'g'),(0,'h')]:
        poly([(1,6+h),(6,6+h),(6,1+h),(9,1+h),(9,6+h),(14,6+h),
              (14,9+h),(9,9+h),(9,13+h),(6,13+h),(6,9+h),(1,9+h)],c)
    save('bonus')
    reset()
    for y,c in [(7,'g'),(2,'t')]:
        poly([(1,y+5),(7,y),(8,y),(14,y+5),(14,y+7),(8,y+3),(7,y+3),(1,y+7)],c)
        line([(1,y+5),(7,y),(8,y),(14,y+5)],'h')
    save('upgrade')
    reset()
    box(4,1,11,8,'l')
    box(6,3,9,7,'k')
    box(2,6,13,14,'d')
    box(2,6,12,12,'y')
    box(3,6,11,6,'a')
    box(6,8,9,10,'d')
    box(7,9,8,12,'k')
    save('access')
    reset()
    poly([(1,3),(7,1),(8,1),(14,3),(13,10),(8,15),(7,15),(2,10)],'l')
    poly([(3,4),(7,3),(8,3),(12,4),(11,10),(8,13),(7,13),(4,10)],'v')
    line([(7,4),(7,11)],'y',2)
    box(5,6,10,7,'y')
    save('defence')
    reset()
    for x,y,c in [(1,5,'g'),(7,1,'o')]:
        box(x,y,x+7,14,c)
        box(x,y,x+7,y,'a')
        for j in range(y+2,13,4):
            for i in (x+1,x+4):
                box(i,j,i+1,j+1,'m')
                box(i,j,i+1,j,'l')
    save('district')
    reset()
    box(1,5,14,13,'d')
    box(2,6,13,12,'n')
    box(1,3,14,8,'f')
    box(2,3,13,6,'o')
    box(2,3,13,3,'a')
    box(6,6,9,10,'b')
    box(7,6,8,9,'w')
    save('storage')
    reset()
    poly([(1,3),(5,1),(10,3),(14,1),(14,12),(10,14),(5,12),(1,14)],'p')
    box(5,3,5,11,'n')
    box(10,4,10,12,'n')
    line([(2,10),(4,7),(8,9),(12,5)],'g',2)
    line([(8,3),(12,7)],'v',2)
    line([(12,3),(8,7)],'r',2)
    save('district_map')
    reset()
    for x in (1,9):
        for y in (1,9):
            box(x,y,x+5,y+5,'m')
            box(x,y,x+4,y+4,'t')
            box(x,y,x+4,y,'h')
    save('sections')
    reset()
    box(2,1,3,14,'s')
    box(2,1,2,14,'l')
    box(1,0,4,2,'y')
    box(4,3,9,9,'t')
    box(4,3,9,3,'h')
    box(9,5,14,11,'g')
    box(9,5,9,10,'m')
    box(10,5,14,5,'t')
    save('nations')
    reset()
    brush.ellipse((0,0,15,15),fill='#22363c',outline='#72d5c6',width=2)
    box(7,3,8,4,'h')
    box(6,6,8,7,'h')
    box(7,7,8,11,'h')
    box(6,11,9,12,'h')
    save('info')


    # Management group badges.
    for index,(coat,trim) in enumerate([('g','h'),('o','a'),('m','t'),('s','l'),('b','s'),('v','r')]):
        reset()
        box(3,10,12,14,coat)
        box(5,9,10,10,trim)
        box(5,3,10,8,'p')
        box(4,2,11,4,coat)
        box(5,2,10,2,trim)
        box(6,6,6,6,'k')
        box(9,6,9,6,'k')
        if index in (1,5):
            poly([(9,10),(10,9),(12,10),(14,9),(15,11),(12,14)],'r')
        if index==2:
            poly([(3,0),(6,2),(8,0),(10,2),(12,0),(11,4),(4,4)],'y')
        if index==3:
            poly([(10,9),(15,9),(15,12),(12,15),(10,12)],'t')
        if index==4:
            box(4,5,11,8,'k')
            box(6,6,6,6,'l')
            box(9,6,9,6,'l')
        save('group_'+str(index))

    for name in ('pvp','friendly_fire'):
        reset()
        for x,dx in [(2,1),(13,-1)]:
            line([(x,13),(x+11*dx,2)],'s',3)
            line([(x,12),(x+11*dx,1)],'w')
            line([(x+dx,8),(x+5*dx,12)],'y',2)
        if name=='friendly_fire':
            poly([(4,7),(6,5),(8,7),(10,5),(12,7),(8,12)],'r')
        save('flag_'+name)
    reset()
    poly([(1,10),(4,4),(5,7),(9,0),(14,9),(12,14),(4,14)],'r')
    poly([(4,11),(8,5),(11,11),(9,14),(6,14)],'y')
    box(7,11,8,14,'a')
    save('flag_fire')
    reset()
    box(2,3,13,14,'v')
    for x in (3,7,11):
        box(x,3,x+1,13,'r')
    box(2,7,13,10,'w')
    for x in (4,7,10):
        box(x,8,x+1,9,'k')
    save('flag_explosion')
    reset()
    box(3,1,12,12,'n')
    box(4,2,11,8,'p')
    box(4,5,11,6,'f')
    box(5,7,6,8,'g')
    box(9,7,10,8,'g')
    box(7,7,8,11,'d')
    box(2,13,13,15,'f')
    save('flag_villager')
    reset()
    brush.ellipse((2,2,13,13),'#83d53e','#487c25',2)
    brush.ellipse((4,4,10,10),'#cfff43')
    box(5,5,7,7,'w')
    save('flag_exp')
    reset()
    box(1,1,14,14,'k')
    box(5,6,10,11,'o')
    box(7,4,8,9,'y')
    for x in (1,5,10,14):
        box(x,1,x,14,'s')
        box(1,x,14,x,'s')
    save('flag_spawner')
    reset()
    poly([(8,0),(15,8),(11,8),(11,14),(5,14),(5,8),(1,8)],'t')
    box(7,5,8,11,'h')
    box(2,14,13,15,'g')
    save('flag_public')
    reset()
    box(2,1,11,15,'n')
    box(4,3,10,15,'f')
    poly([(3,2),(8,4),(8,13),(3,15)],'o')
    box(6,8,7,9,'a')
    line([(9,8),(15,8)],'t',2)
    poly([(12,5),(15,8),(12,11)],'t')
    save('flag_open')
    reset()
    box(1,3,14,13,'r')
    box(2,4,13,11,'p')
    for x in (3,11):
        box(x,6,x+1,7,'k')
    box(5,8,10,12,'r')
    for x in (6,9):
        box(x,9,x,10,'v')
    save('flag_mob_harm')


    # Diplomacy and defence.
    reset()
    for x,body,face in [(0,'m','n'),(7,'g','p')]:
        box(x,9,x+8,14,body)
        box(x+2,3,x+6,8,face)
        box(x+1,2,x+7,4,'d')
        box(x+3,6,x+3,6,'k')
        box(x+5,6,x+5,6,'k')
    poly([(5,10),(7,9),(8,10),(10,9),(11,11),(8,14)],'r')
    save('town_friends')
    reset()
    poly([(0,2),(4,2),(7,5),(5,7),(2,6)],'v')
    poly([(15,2),(11,2),(8,5),(10,7),(13,6)],'v')
    box(3,3,12,10,'l')
    box(5,2,10,3,'w')
    box(5,11,10,13,'s')
    for x in (4,9):
        box(x,6,x+2,8,'k')
        box(x,7,x+1,8,'r')
    box(7,9,8,10,'b')
    for x in (5,7,9):
        box(x,11,x,13,'w')
    save('town_enemies')
    reset()
    box(3,2,13,13,'n')
    box(4,2,12,12,'p')
    box(2,1,13,3,'a')
    box(2,12,13,14,'a')
    for y in (5,7,9):
        box(5,y,9 if y==9 else 11,y,'d')
    box(10,11,13,15,'v')
    brush.ellipse((9,8,14,13),'#ff6655')
    box(11,10,12,11,'y')
    save('treaty')
    reset()
    box(2,2,3,14,'n')
    box(1,13,6,14,'y')
    box(2,0,3,1,'a')
    box(4,2,9,9,'r')
    poly([(10,4),(15,4),(13,7),(15,11),(10,11)],'v')
    box(5,3,8,3,'p')
    box(10,9,11,10,'f')
    save('political_system')
    reset()
    poly([(0,4),(5,7),(8,1),(11,7),(15,4),(13,12),(2,12)],'y')
    box(2,11,13,13,'o')
    box(2,11,13,11,'a')
    box(7,7,9,9,'g')
    box(7,7,8,8,'h')
    for x,y in [(0,3),(7,1),(14,3)]:
        box(x,y,x+1,y+1,'a')
    save('government')
    reset()
    box(2,2,12,13,'n')
    box(3,2,11,12,'p')
    for y in (4,6,8,10):
        box(4,y,10,y,'d')
    brush.ellipse((5,5,15,15),'#602232','#ff6555',2)
    line([(7,13),(13,7)],'r',2)
    save('sanctions')
    reset()
    poly([(1,6),(8,1),(14,5),(13,10),(7,14),(7,9),(3,11)],'s')
    poly([(1,6),(7,2),(13,5),(7,7)],'l')
    box(4,6,11,7,'w')
    box(7,8,8,12,'l')
    poly([(4,4),(5,0),(11,0),(13,4),(9,2)],'r')
    box(11,1,13,3,'v')
    save('raids')
    reset()
    for x,dx in [(2,1),(13,-1)]:
        line([(x,13),(x+11*dx,2)],'s',3)
        line([(x,12),(x+11*dx,1)],'w')
        line([(x+dx,8),(x+5*dx,12)],'y',2)
    poly([(3,5),(12,5),(11,11),(8,14),(4,11)],'y')
    poly([(5,6),(10,6),(10,10),(8,12),(5,10)],'v')
    box(7,7,8,10,'r')
    save('wars')
    reset()
    brush.ellipse((1,1,14,14),'#156790','#9deaff')
    poly([(3,4),(7,2),(8,5),(5,8),(3,7)],'t')
    poly([(6,9),(9,8),(10,10),(7,13)],'g')
    poly([(10,4),(13,6),(13,9),(10,8)],'t')
    line([(0,10),(2,12),(10,9),(15,5)],'y')
    box(13,4,14,5,'a')
    save('influence')


def generate():
    folder.mkdir(parents=True,exist_ok=True)
    navigation_icons()
    reference = design/'town-reference.png'
    with Image.open(reference) as source:
        treasury = source.convert('RGB').crop((130,443,184,494))
        treasury.thumbnail((39,29),Image.Resampling.LANCZOS)
        treasury.convert('RGBA').save(folder/'treasury.png')
    for name, art in sprites.items():
        rows = art.strip().splitlines()
        assert len(rows)==16 and all(len(row)==16 for row in rows), (name,[(r,len(r)) for r in rows if len(r)!=16])
        icon = Image.new('RGBA',(16,16))
        for y,row in enumerate(rows):
            for x,c in enumerate(row):
                if c != '.':
                    icon.putpixel((x,y),ImageColor.getrgb('#'+colors[c]))
        icon.save(folder/f'{name}.png')


if __name__ == '__main__':
    generate()
