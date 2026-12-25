"""Cover the 1.21.11 FocusableTextWidget outline without moving text or hit regions."""
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen


def generate(folder):
    # The first line starts at (4,4) inside a 370x215 widget. The 360px
    # panel begins one pixel farther right. Split the long edges for the atlas.
    rectangles = [(-4,-4,1,211), (361,-4,366,211),
                  (1,-4,181,0), (181,-4,361,0),
                  (1,207,181,211), (181,207,361,211)]
    cmap = {0xf000+i: f'edge{i}' for i in range(len(rectangles))}
    glyphs = {'.notdef': TTGlyphPen(None).glyph()}
    metrics = {'.notdef': (512,0)}
    for name,(left,top,right,bottom) in zip(cmap.values(),rectangles):
        pen = TTGlyphPen(None)
        # 64 font units per pixel, Minecraft baseline at y=7.
        pen.moveTo((64*left,64*(7-bottom)))
        pen.lineTo((64*left,64*(7-top)))
        pen.lineTo((64*right,64*(7-top)))
        pen.lineTo((64*right,64*(7-bottom)))
        pen.closePath()
        glyphs[name] = pen.glyph()
        metrics[name] = (0,64*left)
    font = FontBuilder(1024,isTTF=True)
    font.setupGlyphOrder(list(glyphs))
    font.setupCharacterMap(cmap)
    font.setupGlyf(glyphs)
    font.setupHorizontalMetrics(metrics)
    font.setupHorizontalHeader(ascent=768,descent=-256)
    font.setupNameTable({'familyName':'CivLand Town Frame','styleName':'Regular'})
    font.setupOS2(sTypoAscender=768,sTypoDescender=-256,usWinAscent=768,usWinDescent=256)
    font.setupPost()
    font.font.recalcTimestamp = False
    font.font['head'].created = font.font['head'].modified = 3800000000
    font.save(folder/'town_frame.ttf')
    return dict(type='ttf',file='civland:town_frame.ttf',size=16,oversample=1,shift=[0,0])
