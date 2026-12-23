"""UFO outline vs compiled TTF outline: area difference catches curves lost by overlap removal."""
import ufoLib2,sys; from fontTools.ttLib import TTFont; from fontTools.pens.areaPen import AreaPen; from fontTools.pens.freetypePen import FreeTypePen; from fontTools.misc.transform import Transform; import numpy as np
f=ufoLib2.Font.open('../../sources/Sathiyam-Text.ufo'); t=TTFont(sys.argv[1] if len(sys.argv)>1 else '../../fonts/Sathiyam-Text.ttf'); gs=t.getGlyphSet(); bad=[]
for g in f:
    if not len(g): continue
    r=[]
    for d,o in((g,f),(gs[g.name],gs)):
        p=FreeTypePen(o); d.draw(p); r.append(p.array(width=500,height=400,transform=Transform(.25,0,0,.25,90,140),contain=False)>.5)
    from scipy.ndimage import binary_erosion
    x=(r[0]^r[1]); n=binary_erosion(x).sum()
    if n>0: bad.append((g.name,int(x.sum()),int(n)))
print('glyphs whose TTF differs from UFO:',bad)
