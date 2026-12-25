"""Check the bitmap rows and interaction areas used by TownTestDialog."""
import json
from town_forest import NODES
from town_resources import MATERIALS
from pathlib import Path
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1]
assets = root / 'assets/civland'
# Draw at the same origin and baseline used by Minecraft. No pixels should
# reach the 360x207 artwork, and all four edges must hide the focus outline.
frame=TTFont(assets/'font/town_frame.ttf')
mask=Image.new('L',(370,215))
for code in range(0xf000,0xf006):
    name=frame.getBestCmap()[code]
    glyph=frame['glyf'][name]
    assert frame['hmtx'][name]==(0,glyph.xMin)
    assert glyph.numberOfContours==1 and len(glyph.coordinates)==4
    assert all(x%64==0 and y%64==0 for x,y in glyph.coordinates)
    x,y=4+glyph.xMin//64,11-glyph.yMax//64
    w,h=(glyph.xMax-glyph.xMin)//64,(glyph.yMax-glyph.yMin)//64
    assert max(w,h)<=256 and 0<=x<=370-w and 0<=y<=215-h
    ImageDraw.Draw(mask).rectangle((x,y,x+w-1,y+h-1),fill=255)
assert mask.crop((5,4,365,211)).getbbox() is None
assert mask.histogram()[255]==370*215-360*207

glyphs = {}
for provider in json.loads((assets/'font/town_view.json').read_text('utf8'))['providers']:
    if provider['type'] != 'bitmap':
        continue
    namespace, path = provider['file'].split(':')
    atlas = Image.open(root/'assets'/namespace/'textures'/path).convert('RGBA')
    assert max(atlas.size) <= 256
    rows = provider['chars']
    w, h = atlas.width // len(rows[0]), atlas.height // len(rows)
    assert h == provider['height']*2 and w % 2 == 0
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            code = ord(char)
            assert code not in glyphs, hex(code)
            glyphs[code] = atlas.crop((x*w,y*h,(x+1)*w,(y+1)*h))


for code, symbol in enumerate(('coins','kantri'),0xe434):
    source = Image.open(root/f'assets/minecraft/textures/icons/{symbol}.png').convert('RGBA')
    assert glyphs[code].size == (20,20) and glyphs[code].tobytes() == source.tobytes()


def check_width(code, width):
    glyph = glyphs[code]
    assert glyph.size == (width*2,18), hex(code)
    assert glyph.getbbox()[2] == width*2, hex(code)


for code in range(0xec00, 0xec00 + 2*len(MATERIALS)):
    check_width(code,14)
for code in range(0xeb80,0xeb8c):
    check_width(code,60)

for start,count,width in [(0xf600,16,10),(0xf620,16,60),(0xf640,2,6),(0xf642,12,26),(0xf660,12,60)]:
    for code in range(start,start+count):
        check_width(code,width)
assert 6+9*26+2*60==360

# Verify the compact action label face and map geometry independently of the art previews.
for face,w in [('town_action',8),('town_choice_6',10),('town_choice_7',12)]:
    actions=json.loads((assets/f'font/{face}.json').read_text('utf8'))['providers']
    for provider in actions[1:]:
        atlas=Image.open(assets/'textures'/provider['file'].split(':')[1])
        assert max(atlas.size)<=256 and atlas.height==28*len(provider['chars'])
        assert provider['ascent']==12 and provider['height']==14
        for row,chars in enumerate(provider['chars']):
            for col,char in enumerate(chars):
                if char==chr(0): continue
                crop=atlas.crop((w*col,28*row,w*col+w,28*row+28))
                assert crop.getbbox()[2]==w and crop.getbbox()[3]<=18, char
banner=Image.new('RGBA',(480,90))
for code in range(0xf760,0xf76a):
    check_width(code,120)
    line,side=divmod(code-0xf760,2)
    banner.paste(glyphs[code],(240*side,18*line))
assert banner.tobytes()==Image.open(root/'design/town-view-input.png').convert('RGBA').tobytes()
chest=json.loads((assets/'font/town_chest.json').read_text('utf8'))['providers']
assert chest[0]['advances'][chr(0xe000)]==-8 and len(chest)==6
for rows,provider in enumerate(chest[1:],2):
    image=Image.open(assets/'textures'/provider['file'].split(':')[1])
    assert image.size==(176,114+rows*18) and provider['ascent']==13
    assert provider['chars']==[chr(0xe000+rows)]
map_preview=Image.open(root/'design/town-view-map.png').convert('RGBA')
for state in range(6):
    tile=Image.new('RGBA',(52,36))
    for line in range(2):
        tile.paste(glyphs[0xf642+state*2+line],(0,18*line))
    y=202+state*26
    assert map_preview.crop((504,y-10,524,y+10)).tobytes()==tile.crop((16,8,36,28)).tobytes()
for row in range(6):
    for col in range(9):
        x,y=12+52*col,180+36*row
        for line in range(2):
            box=(x,y+18*line,x+52,y+18*line+18)
            assert any(glyphs[0xf642+state*2+line].tobytes()==map_preview.crop(box).tobytes()
                       for state in range(6))

pages = [
    ('home',0xe000,0xe400,0,range(6)),
    ('eco',0xe600,0xe410,6,[1,2,3,4,5]),
    ('history',0xf800,0xe410,39,[2]),
    ('levels',0xe100,0xe440,11,[1,2]),
    ('requirements',0xeb00,0xe440,13,[1,2]),
    ('missing',0xed00,0xe440,22,[1,2]),
    ('permissions',0xee00,0xe450,24,[0]),
    ('flags',0xef00,0xe450,25,[0]),
    ('politics',0xf100,0xe450,26,range(6)),
    ('military',0xf200,0xe450,32,[0,1,2]),
    ('list',0xf300,0xe450,35,[2]),
    ('detail',0xf400,0xe450,36,[2]),
    ('map',0xf500,0xe450,37,[2]),
    ('storage',0xf700,0xe450,38,[1]),
    ('sections',0xe200,0xe450,15,range(6)),
    ('nations',0xe300,0xe400,21,[2]),
]
centers = set()
for name,base,tabs,first,positions in pages:
    preview = Image.open(root/f'design/town-view-{name}.png').convert('RGBA')
    for code in range(tabs,tabs+8):
        check_width(code,90)
    for code in range(base,base+(138 if name=='home' else 90)):
        check_width(code,60)
    for index,pos in enumerate(positions,first):
        row = 9 if pos < 3 else 16
        col = pos%3*2+1
        tile = base + (col*23+row if name=='home' else col*15+row-8)
        code = 0xe700+index*3
        start = 45-2*(pos%3)
        check_width(code,start)
        check_width(code+1,10)
        check_width(code+2,50-start)
        for i,x in enumerate((0,start,start+10)):
            part = glyphs[code+i]
            assert glyphs[tile].crop((x*2,0,x*2+part.width,18)).tobytes() == part.tobytes()
        x,y = (col*60+start)*2,row*18
        assert preview.crop((x,y,x+20,y+18)).tobytes()==glyphs[code+1].tobytes()
        centers.add(glyphs[code+1].tobytes())
assert len(centers)==1
for code in range(0xf860,0xf863):
    assert glyphs[code].size==(28,28) and glyphs[code].getbbox()[2]==28, hex(code)
economy=Image.open(root/'design/town-view-eco.png').convert('RGBA')
# The optional button only replaces rows 8 and 9. Row 10 stays unchanged in-game.
assert economy.crop((240,180,360,198)).tobytes()==glyphs[0xe600+2*15+2].tobytes(), 'History button spills into row 10'
for line in range(2):
    check_width(0xf780+line,60)
    y=144+line*18
    assert glyphs[0xf780+line].tobytes()==economy.crop((240,y,360,y+18)).tobytes()
for start,n in ((0xeef0,8),(0xeff0,8),(0xe580,90),(0xe540,4),(0xe550,8),(0xe660,4),(0xe420,2)):
    for code in range(start,start+n):
        check_width(code,60)
# Static controls must fit entirely inside their two-row click regions.
for page,base,buttons in [
        ('politics',0xf100,[(r,c) for r in (13,20) for c in (0,2,4)]),
        ('military',0xf200,[(20,0),(18,2),(20,2)])]:
    preview=Image.open(root/f'design/town-view-{page}.png').convert('RGBA')
    for row,col in buttons:
        for c in (col,col+1):
            for r in (row,row+1):
                tile=glyphs[base+c*15+r-8]
                crop=preview.crop((c*120,r*18,c*120+120,r*18+18))
                assert tile.tobytes()==crop.tobytes(),(page,r,c)
        assert preview.getpixel((col*120+30,row*18+12))[:3] in ((48,59,75),(0,228,180))

# Compare every switch with the preview, including the outer card border.
for page in ('permissions','flags'):
    preview=Image.open(root/f'design/town-view-{page}.png').convert('RGBA')
    for index in range(24 if page=='permissions' else 10):
        if page=='permissions':
            col,row=2+index%4,10+2*(index//4)
            base=0xeef4 if col==5 else 0xeef0
            enabled=index//4 in (0,5)
        else:
            col,row=2+3*(index//5),11+2*(index%5)
            base=0xeff0+4*(index//5)
            enabled=index in (3,4)
        for part in range(2):
            x,y=120*col,18*(row+part)
            expected=preview.crop((x,y,x+120,y+18))
            assert glyphs[base+2*enabled+part].tobytes()==expected.tobytes(),(page,index,part)
for n in range(10):
    check_width(0xe570+n,6)
    ink = glyphs[0xe570+n].getchannel('A').point(lambda alpha: 255 if alpha>24 else 0)
    left,top,right,bottom = ink.getbbox()
    assert left+right==12 and top+bottom==14, (n,ink.getbbox())
occupied = set()
preview = Image.open(root/'design/town-view-levels.png')
for i,(col,row,x) in enumerate(NODES):
    assert col < 4 and 11 <= row <= 17 and 8 <= x-60*col <= 52
    active = 1 if i==1 else 0 if i==0 else 2
    marker = Image.new('RGBA',(120,90))
    for j in range(5):
        assert (col,row+j) not in occupied
        occupied.add((col,row+j))
        marker.paste(glyphs[0xe580 + 15*i + 5*active + j],(0,18*j))
    # Reconstruct the entire marker: the digit extends into the preceding row.
    center = 2*x - col*120
    mask = glyphs[0xe570+i+1].getchannel('A')
    color = ['#00e4b4','#08181c','#f6f7fa'][active]
    marker.paste(color,(center-6,70,center+6,88),mask)
    left,top=120*col,18*row
    assert preview.crop((left,top,left+120,top+90)).tobytes()==marker.tobytes()
    for state in range(3):
        badge=glyphs[0xe580+i*15+state*5+4]
        # Opposite outline samples may blend with different terrain colors.
        upper = glyphs[0xe580+i*15+state*5+3]
        for a,b in [(badge.getpixel((center-15,4)),badge.getpixel((center+14,4))),
                    (upper.getpixel((center,11)),badge.getpixel((center,16)))]:
            assert max(abs(u-v) for u,v in zip(a,b))<=6, (i,state,a,b)
for step in (5,6,7,9,11):
    font=json.loads((assets/f'font/town_view_{step}.json').read_text('utf8'))
    chars=''.join(''.join(p.get('chars',[])) for p in font['providers'])
    assert all(chars.count(c)==1 for c in '₭⛀0123456789/%+.')
print(f'{len(pages)} pages, {sum(len(page[4]) for page in pages)} hover targets, {len(glyphs)} bitmap glyphs checked')
