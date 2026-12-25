"""Pixel art for the six settlement markers and the forest level map."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Column, first 9px row, absolute badge center (game pixels).
NODES = [(0,17,27),(1,16,79),(1,11,90),(2,12,152),(2,17,159),(3,13,210)]


def settlement(i):
    image = Image.new("RGBA",(52,34))
    draw = ImageDraw.Draw(image)
    x,y=25,28
    def block(u,v,w,h,c):
        draw.rectangle((x+u,y+v,x+u+w-1,y+v+h-1),c)
    def roof(u,v,r):
        for j in range(r+1):
            block(u-j,v+j,2*j+1,1,'#305576' if i>2 else '#a14c35')
            block(u-j,v+j,j+1,1,'#538caa' if i>2 else '#e69249')
        block(u-r-1,v+r+1,r*2+3,1,'#302b39')
    def tower(u,h,w,spire=True):
        block(u-w,-h,2*w+1,h,'#78809a')
        block(u-w,-h,w+1,h,'#c7c3b0')
        block(u-w,-h,1,h,'#ebe2c6')
        for v in range(-h+2,-1,4):
            block(u-1,v,2,3,'#454157')
            block(u-1,v,1,2,'#ffd56d')
        if spire: roof(u,-h-w-2,w+1)
        else:
            for j in range(-w,w+1,2): block(u+j,-h-2,1,2,'#dcd4bc')
    def pine(u,h):
        block(u,-h,1,h,'#815638')
        for j in range(3):
            for t in range(4):
                block(u-t,-h+2*j+t,2*t+1,1,'#175553')
                block(u-t,-h+2*j+t,t+1,1,'#449879')
    r=11+i*2
    for v in range(6):
        w=r-2*v
        block(-w,v,w*2,1,['#96c35f','#508c52','#416057','#56463e','#373440','#292d37'][v])
    pine(3-r,9+i);pine(r-3,11)
    if i>=3:
        tower(-6,10+i,3,i>=4)
        tower(6,10+i,3,i>=4)
    if i==6:
        for u in (-19,19):
            tower(u,12,2)
            block(u,-20,1,6,'#ffe07d')
            block(u+1,-20,4,2,'#ee6d42')
    if i>=5:
        tower(-13,10,2);tower(13,10,2)
    if i==6:
        tower(-9,17,2);tower(9,17,2)
    h=5+i*2
    if i>=2:
        block(0,-h-10,1,7,'#ebc775')
        block(1,-h-10,6,3,'#06cbaa' if i<6 else '#ffbf40')
        block(5,-h-9,3,3,'#078477')
    tower(0,h,4)
    if i>1:
        for sign in (-1,1):
            tower(sign*(4+i),4+i,3,i<4)
    if i>=4:
        block(-r+3,-5,2*r-5,5,'#879099')
        for u in range(-r+4,r-3,4):
            block(u,-4,1,3,'#4e586b')
            block(u,-4,1,1,'#ffcb70')
        for j in range(-r+3,r-2,3):block(j,-6,2,2,'#bebda9')
    block(-2,-4,5,4,'#604536');block(-1,-5,3,5,'#392937')
    block(-1,-3,1,3,'#c37535')
    block(-r+3,0,3,1,'#d7e586')

    if i==6:
        for u in (-9,9):
            block(u,-22,1,2,'#fff093')
    return image


def forest():
    rng = random.Random(421)
    im = Image.new('RGB',(235,101))
    b = ImageDraw.Draw(im)
    for y in range(101):
        for x in range(235):
            k=math.sin(.053*x+.062*y)+math.cos(.087*y)+.44*math.sin(x*.15-y*.24)+rng.random()*.28
            b.point((x,y),['#183942','#214c49','#28564b','#38644c','#407559'][min(4,max(0,int(k+2)))])
    def river(y):
        return int(121+15*math.sin((y+24)*.068)+3*math.sin(y*.19))
    for y in range(101):
        x=river(y)
        r=5+int(3*math.cos(.075*y))+max(0,y-85)//2
        for extra,c in [(4,'#567f65'),(3,'#377b81'),(1,'#276179'),(0,'#1d4b68')]:
            b.line((x-r-extra,y,x+r+extra,y),c)
        if not y%3:
            u=rng.randint(x-r,x+r)
            b.line((u,y,u+2,y),'#488b99')
    for x,y in sorted([(rng.randrange(235),rng.randrange(106)) for _ in range(480)],key=lambda p:p[1]):
        if abs(river(y)-x)<13: continue
        light=rng.choice(['#24604b','#28563c','#193f39'])
        for i in range(rng.randint(6,13)):
            r=int(i*.35)
            b.line((x-r,y+i-9,x+r,y+i-9),'#102e34')
            b.line((x-r,y+i-9,x,y+i-9),light)
    for x,y,h in [(19,23,20),(46,27,22),(32,30,30),(162,13,16),(178,16,22),(191,14,16),(221,91,22),(210,93,15)]:
        for j in range(h):
            r=int(j*.72)
            b.line((x-r,y-h+j,x+r,y-h+j),'#354958')
            b.line((x-r,y-h+j,x-j//5,y-h+j),'#637675')
            if j<h*.28:b.line((x-r,y-h+j,x+r,y-h+j),'#c3d6c9')
    pts=[(x-5,row*9+27-101) for col,row,x in NODES]
    for i,((x,y),(u,v)) in enumerate(zip(pts,pts[1:])):
        for j in range(14):
            t=j/14
            a=round(x+(u-x)*t+6*math.sin(math.pi*t))
            d=round(y+(v-y)*t+4*math.sin(2*math.pi*t))
            b.rectangle((a,d+1,a+1,d+2),'#193332')
            b.rectangle((a,d,a+1,d+1),'#ffe3a2')
    for x in range(104,129,3):
        y=25+int((x-104)*.3)
        b.rectangle((x,y-3,x+2,y+4),'#aa7049')
        b.line((x,y-3,x,y+4),'#583832')
        b.line((x+1,y-3,x+2,y-3),'#e9b46b')
    return im.resize((470,202),Image.Resampling.NEAREST)


def marker(panel, index, state, icon):
    col,row,x = NODES[index]
    left,top = col*120,row*18
    tile=panel.crop((left,top,left+120,top+90))
    cx=x*2-left
    sprite=icon.resize((104,68),Image.Resampling.NEAREST)
    if state==1:
        glow=Image.new('RGBA',tile.size)
        ImageDraw.Draw(glow).ellipse((cx-38,4,cx+38,78),fill='#00e4b468')
        tile.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)))
    halo=sprite.getchannel('A').filter(ImageFilter.MaxFilter(5))
    tile.paste('#00e4b4' if state==1 else '#10232b',(cx-50,2,cx+54,70),halo)
    tile.alpha_composite(sprite,(cx-50,2))
    fill=['#123933','#00e4b4','#16212c'][state]
    border=['#00e4b4','#aeffed','#8fa5af'][state]
    badge=Image.new('RGBA',(120,96))
    ImageDraw.Draw(badge).rounded_rectangle((0,0,119,95),47,fill,border,6)
    tile.alpha_composite(badge.resize((30,24),Image.Resampling.LANCZOS),(cx-15,65))
    return tile


def digit_atlas():
    # Keep a 6px advance before the spacing pixel. Center each numeral by its ink.
    font = ImageFont.truetype('segoeuib.ttf', 80)
    atlas = Image.new('RGBA',(120,18))
    for digit in range(10):
        mask = Image.new('L',(100,110))
        ImageDraw.Draw(mask).text((8,0),str(digit),font=font,fill=255)
        mark = mask.crop(mask.getbbox())
        width = min(12, 2 * round(7 * mark.width / mark.height))
        mark = mark.resize((width,14), Image.Resampling.LANCZOS)
        x = digit*12 + (12-width)//2
        atlas.paste((255,255,255,255),(x,0,x+width,14),mark)
        atlas.putpixel((digit*12+11,17),(255,255,255,1))
    return atlas
