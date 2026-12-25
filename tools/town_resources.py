"""Original town material sprites, in TownTestLevelsDialog.Resource order."""
from random import Random
from PIL import Image, ImageDraw, ImageColor

MATERIALS = """
cobblestone carrot sweet_berries gravel sand
copper_ingot raw_iron bread jungle_log spruce_log
cherry_log andesite diorite granite coal
potato pumpkin apple tuff_bricks deepslate_bricks
glass bamboo_block glow_berries chorus_fruit melon_slice
iron_ingot gold_ingot diamond netherrack nether_bricks
pale_oak_log mangrove_log acacia_log enchanting_table emerald
golden_apple iron_block coal_block redstone_block end_stone_bricks
purpur_block chorus_flower emerald_block obsidian lapis_block
glowstone_dust netherite_ingot crate oak_log stripped_oak_log oak_wood stripped_oak_wood oak_planks
""".split()

BLOCKS = dict(oak_log='705638', stripped_oak_log='bf9860', oak_wood='705638',
              stripped_oak_wood='c4a570', oak_planks='bc965c', cobblestone='96989b', gravel='a29390', sand='efdca3',
              jungle_log='94653b', spruce_log='65452f', cherry_log='593c4c',
              pale_oak_log='827e77', mangrove_log='553835', acacia_log='847669',
              andesite='868889', diorite='e4e0dc', granite='b9755e', pumpkin='ee8420',
              tuff_bricks='727b73', deepslate_bricks='494754', glass='8ad7ed',
              bamboo_block='afc13b', netherrack='983739', nether_bricks='682632',
              iron_block='c6ced5', coal_block='343444', redstone_block='ed2829',
              end_stone_bricks='ebdea2', purpur_block='b177b8', emerald_block='2ee384',
              obsidian='362953', lapis_block='3052c4', crate='b97837')
ENDS = dict(oak_log='d7b57b', stripped_oak_log='eed096', jungle_log='df995e', spruce_log='ac7951', cherry_log='ffbcba',
            pale_oak_log='ebe3d9', mangrove_log='c45445', acacia_log='ef713f')


def shade(color, light):
    return tuple(min(255, int(c*light)) for c in ImageColor.getrgb('#'+color))


def block(name, rng):
    image = Image.new('RGBA',(28,28))
    for y in range(28):
        for x in range(28):
            dx = x-13.5
            top = y+.5 <= 13-abs(dx)*.46
            if top:
                u,v = int(y+.5+dx*.46),int(y+.5-dx*.46)
            else:
                u,v = int(abs(dx)),int(y-12.5+abs(dx)*.46)
            if not (0 <= u < 13 and 0 <= v < 15-int(top)*2):
                continue
            base = BLOCKS[name]
            light = 1.16 if top else .74 if dx>0 else .98
            edge = min(u,12-u,v,(12 if top else 14)-v)
            f = rng.uniform(.92,1.08)
            if name in ENDS:
                if top:
                    base=ENDS[name]
                    f = .6 if edge in (0,3,5) else 1.1
                else:
                    f *= (.7,1.25,1,.8,1.35)[(u+v//8)%5]
            elif name=='oak_planks':
                f *= .46 if v%4==0 or (u+5*(v//4))%12==0 else 1.18 if v%4==1 else 1
            elif name.endswith('_wood'):
                f *= (.74,1.15,.84,1.25,1)[(u+v//9)%5]
            elif name=='cobblestone' or name.endswith('bricks'):
                a,b=(u+3*(v//5))%7,v%5
                if name=='cobblestone':
                    a=(u+3*(v//5))%6
                    f*=rng.uniform(.82,1.16)
                f*=.47 if a==0 or b==0 or (name=='cobblestone' and a==1 and b==4) else 1.3 if b==1 else 1
            elif name=='glass':
                if edge and (u+v)%13 not in (4,5,8):
                    image.putpixel((x,y),(116,189,220,68))
                    continue
                f=1.6
            elif name in ('pumpkin','bamboo_block','crate'):
                f *= .65 if u%4==0 or v in (2,11) and name!='pumpkin' else 1.12
                if name=='pumpkin' and top and edge>3:
                    base='78952b'
            elif name.endswith('_block'):
                f = .66 if edge==0 else 1.4 if edge==1 or 5<u+v<8 else 1
            elif name!='sand':
                f *= rng.choice([.57,.82,1.05,1.28,1.45])
            image.putpixel((x,y),shade(base,light*f))
    return image


def sprite(name):
    rng=Random(name)
    if name in BLOCKS:
        return block(name,rng)
    img=Image.new('RGBA',(28,28))
    d=ImageDraw.Draw(img)
    poly,oval,line=d.polygon,d.ellipse,d.line
    if name=='carrot':
        poly([(1,26),(4,15),(10,6),(15,5),(22,12),(21,17),(12,23)],'#a43710')
        poly([(2,25),(5,14),(11,6),(16,7),(20,13),(15,18)],'#ff8215')
        line([(3,21),(8,11),(12,7)],'#ffd454',3)
        for x,y in [(6,16),(10,11),(12,19)]:
            line((x,y,x+3,y+2),'#d34b10',2)
        for x,y in [(16,0),(24,1),(27,7),(26,12)]:
            line((16,11,x,y),'#36872d',4)
            line((17,9,x,y),'#96df35',2)
    elif name.endswith('berries'):
        line([(12,12),(16,4),(24,2)],'#7eaa34',3)
        for x,y in [(0,3),(8,0),(23,5)]:
            poly([(14,7),(x,y),(x+3,y+5),(10,10)],'#47a735')
            line((14,6,x,y),'#b2df42',2)
        for x,y in [(2,9),(14,7),(9,16)]:
            oval((x,y,x+10,y+10),'#8f102b' if name=='sweet_berries' else '#d75808')
            oval((x,y,x+8,y+7),'#fa233b' if name=='sweet_berries' else '#ffba21')
            oval((x+2,y+1,x+4,y+3),'#fff4c0')
    elif name=='bread':
        poly([(0,17),(4,10),(17,3),(23,3),(27,7),(26,14),(12,24),(5,24),(0,21)],'#93421f')
        poly([(0,16),(4,10),(17,3),(23,3),(26,7),(24,12),(10,21),(3,21)],'#e79330')
        line([(1,16),(6,10),(17,4),(22,4)],'#ffde74',3)
        for x,y in [(6,11),(12,8),(18,5)]:
            line([(x,y),(x+4,y+2),(x+5,y+5)],'#ac5223',3)
            line((x,y-1,x+4,y+1),'#fff19c',2)
    elif name.endswith('_ingot'):
        c=dict(copper='f48b5e',gold='ffbe22',iron='c4d6e0',netherite='877781')[name.split('_')[0]]
        poly([(1,14),(16,5),(24,6),(27,14),(11,23),(0,19)],shade(c,.55))
        poly([(2,13),(16,4),(24,6),(10,16)],shade(c,1.28))
        poly([(10,16),(24,6),(26,12),(11,21)],shade(c,.88))
        poly([(2,13),(10,16),(11,21),(0,18)],shade(c,1.05))
        line([(2,13),(10,16),(24,6)],shade(c,1.65),2)
        line((9,10,15,12),shade(c,1.8),2)
    elif name in ('diamond','emerald'):
        c='41e7ed' if name=='diamond' else '3fe491'
        pts=[(2,10),(9,3),(19,3),(26,10),(14,26)] if name=='diamond' else [(6,6),(11,1),(18,1),(23,6),(23,21),(17,26),(11,26),(6,21)]
        for i,a in enumerate(pts):
            poly([pts[i-1],a,(14,13)],shade(c,[.82,1.45,1.22,.96,.58,.75,1,1.25][i]))
        if name=='diamond':
            poly([(8,11),(19,11),(14,24)],shade(c,1.28))
            line((3,10,25,10),'#eaffff',2)
        else:
            d.rectangle((10,6,18,21),'#27c778','#bcffba',2)
        line((8,7,12,4),'white',2)
    elif name.endswith('apple'):
        c='ef3334' if name=='apple' else 'ffc224'
        line((13,10,15,1),'#a66836',3)
        poly([(14,6),(18,1),(25,1),(21,5)],'#9bd03a')
        for x in [2,10]:
            oval((x,7,x+15,26),shade(c,.66))
            oval((x,7,x+14,22),shade(c,1.1))
        oval((6,10,9,14),'#fff1c8')
    elif name=='melon_slice':
        poly([(0,10),(26,3),(25,15),(19,22),(10,23),(4,19)],'#51aa38')
        poly([(0,10),(26,3),(23,14),(16,19),(8,19)],'#ddf993')
        poly([(0,10),(26,3),(21,14),(14,17),(8,16)],'#ff4845')
        for x,y in [(7,11),(13,12),(19,8)]:
            oval((x,y,x+2,y+2),'#4a1f21')
    elif name=='enchanting_table':
        d.rectangle((1,12,26,23),'#433159','#875478',2)
        d.rectangle((0,10,27,15),'#ce2441')
        for x in [0,22]:
            d.rectangle((x,10,x+5,16),'#6bfff9')
        poly([(4,2),(13,5),(23,2),(22,11),(13,14),(5,11)],'#ffe1a0')
        line((13,5,13,14),'#a66a42',2)
    else:
        c=dict(coal='515463',potato='cf914a',raw_iron='dea579',chorus_fruit='9357a3',
               chorus_flower='daabd6',glowstone_dust='ffb721')[name]
        if name=='potato':
            oval((1,5,26,23),'#945a2b')
            oval((1,5,24,20),'#ecaf58')
            line((5,11,14,7),'#ffdf84',3)
            for x,y in [(7,16),(15,11),(19,17)]:
                oval((x,y,x+2,y+1),'#ac662a')
        else:
            chunks=[(9,3),(4,8),(15,8),(1,14),(12,14),(7,17)]
            if name=='chorus_flower':
                chunks=[(8,0),(0,9),(17,9),(8,17),(8,8)]
            if name=='glowstone_dust':
                chunks=[(rng.randrange(18),rng.randrange(3,18)) for _ in range(17)]
            for x,y in chunks:
                f=rng.uniform(.8,1.14)
                poly([(x,y+4),(x+4,y),(x+9,y+1),(x+10,y+7),(x+5,y+10),(x,y+8)],shade(c,.57*f))
                poly([(x,y+4),(x+4,y),(x+9,y+1),(x+6,y+7),(x+1,y+7)],shade(c,1.1*f))
                line((x+1,y+4,x+4,y+1),shade(c,1.6*f),2)
    return img
