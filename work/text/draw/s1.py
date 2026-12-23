import sys;sys.path.insert(0,'draw')
from gridsheet import *; import ufoLib2
f=ufoLib2.Font.open('crops/phase1.ufo')
G=['a','e','eesign','esign','aisign','aasign','ka','ca','ta','na','pa','ma','ya','ra','va','ja','nna','nnna_pulli','sa_pulli','ssa_pulli','tta_isign','tta','ca_isign','ca_iisign','ta_isign','ra_isign','va_isign','pa_isign','la_isign','ja_isign','ca_usign','ta_pulli','pa_pulli','la_aisign.old','nnna_aasign.old','nna_aasign.old','nnna_aisign.old','nga_pulli']
T=[]
for g in G:
    n=g.replace('.old','')+'-tamil'+('.old' if g.endswith('.old') else ''); b=f[n].getBounds(f); T.append(tile(f,n,g,b.xMin-30,b.xMax+30,min(b.yMin-30,-40),max(b.yMax+20,640),.55))
for i in range(0,3): sheet(T[i*13:(i+1)*13],f'crops/cg{i}.png')
from fontTools.ttLib import TTFont
