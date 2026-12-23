"""old ligatures: Poster next to the Text traces (read only), plus the scan crops"""
import sys;sys.path.insert(0,'work/poster')
import ufoLib2,view,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=ufoLib2.Font.open('sources/Sathiyam-Poster.ufo');X=ufoLib2.Font.open('sources/Sathiyam-Text.ufo')
L=['nna_aasign','nnna_aasign','rra_aasign','nna_aisign','la_aisign','lla_aisign','nnna_aisign']
W,H=620,430;im=Image.new('L',(W*3,H*len(L)),255);d=ImageDraw.Draw(im);ft=ImageFont.load_default(13)
for r,n in enumerate(L):
    c=[(P,n+'-tamil.old')]+[(X,k) for k in sorted(X.keys()) if k.startswith(n+'-tamil.old')][:2]
    if len(c)==1:d.text((W+10,r*H+200),'not in Text UFO',fill=90,font=ft)
    for i,(f,k) in enumerate(c):
        g=f[k];src=g.lib.get('org.sathiyam.source','') if hasattr(g,'lib') else ''
        if len(g) or g.components:
            m=view.raster(view.polys(f,g),20,290,.36,W-10,H-30);im.paste(0,(i*W,r*H),Image.fromarray(m))
        d.text((i*W+6,r*H+H-18),('Poster ' if f is P else 'Text ')+k+' '+str(src)[:50],fill=90,font=ft)
im.save('work/poster/proofs/g_oldforms.png')
print([k for k in sorted(X.keys()) if '.old' in k])
