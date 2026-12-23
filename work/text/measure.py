import ufoLib2,pathops,numpy as np,pickle,os,json
from scipy import ndimage as ndi
os.chdir(os.path.dirname(os.path.abspath(__file__)))
f=ufoLib2.Font.open('../../sources/Sathiyam-Text.ufo')
bad=[];wn=[]
for g in f:
    for c in g:
        if any(p.x!=int(p.x) or p.y!=int(p.y) for p in c.points): bad.append(g.name)
        if c.open: bad.append(g.name)
    if len(g):
        p=pathops.Path();g.draw(p.getPen());q=pathops.Path();g.draw(q.getPen());q.simplify(fix_winding=True)
        if len(list(p.contours))!=len(list(q.contours)) or abs(abs(p.area)-abs(q.area))>.004*abs(p.area): wn.append((g.name,len(list(p.contours)),len(list(q.contours)),round(abs(p.area)),round(abs(q.area))))
print('non-integer/open',set(bad),'overlap/winding issues',wn)
from fontTools.pens.freetypePen import FreeTypePen; from fontTools.misc.transform import Transform
s=.25
def R(n): p=FreeTypePen(None);f[n].draw(p);return p.array(width=400,height=420,transform=Transform(s,0,0,s,20,110),contain=False)>.5
def rowr(m,y): r=m[int(420-110-y*s)]; z=np.diff(np.r_[0,r.astype(int),0]); return [( (a-20)/s,(b-20)/s) for a,b in zip(np.where(z==1)[0],np.where(z==-1)[0])]
def colr(m,x): r=m[:,int(20+x*s)]; z=np.diff(np.r_[0,r.astype(int),0]); return [((420-110-b)/s,(420-110-a)/s) for a,b in zip(np.where(z==1)[0],np.where(z==-1)[0])][::-1]
F=lambda L:' '.join(f'{a:.0f}..{b:.0f}({b-a:.0f})' for a,b in L)
for n in ('pa-tamil','aasign-tamil','ya-tamil','ma-tamil','ra-tamil','na-tamil'): m=R(n); print(n,'rows y=150',F(rowr(m,150)),'| y=350',F(rowr(m,350)))
b=lambda n:f[n].getBounds(f)
m=R('aasign-tamil'); B=b('aasign-tamil'); print('aasign head bar at mid/overhang', F(colr(m,(B.xMin+B.xMax)/2-20)),'|',F(colr(m,B.xMax-60)),'bounds',B)
m=R('pa-tamil');B=b('pa-tamil');print('pa foot bar',F(colr(m,(B.xMin+B.xMax)/2)),B)
for n in ('ka-tamil','ca-tamil','ta-tamil','ta_isign-tamil','ta_pulli-tamil','ra-tamil','ra_pulli-tamil','ssa_pulli-tamil','tta_isign-tamil','ca_isign-tamil','ca_iisign-tamil','ja_isign-tamil','ra_isign-tamil','va_isign-tamil','ca_usign-tamil','nnna_aasign-tamil.old','la_aisign-tamil.old','comma','period','eesign-tamil','aisign-tamil','esign-tamil','nna-tamil','nnna_pulli-tamil','sa_pulli-tamil','e-tamil','a-tamil'):
    B=b(n); g=f[n]; print(f'{n:22s} x {B.xMin:.0f}..{B.xMax:.0f} w {B.xMax-B.xMin:.0f} y {B.yMin:.0f}..{B.yMax:.0f} adv {g.width:.0f} lsb {B.xMin:.0f} rsb {g.width-B.xMax:.0f}')
print('pulli (separate contour) boxes:')
for n in f.keys():
    if 'pulli' in n and '.small' not in n and '.pict' not in n and '.bold' not in n:
        for c in f[n]:
            q=c.getBounds(f); 
            if q.yMin>560 and q.xMax-q.xMin>120: print('  ',n,'w %.0f h %.0f y %.0f..%.0f'%(q.xMax-q.xMin,q.yMax-q.yMin,q.yMin,q.yMax))
            elif q.yMin>640 : print('     eye',n,'w %.0f h %.0f cy %.0f'%(q.xMax-q.xMin,q.yMax-q.yMin,(q.yMin+q.yMax)/2))
import collections
bs=[g for g in f if '.' not in g.name and len(g)]
print('points/contour median',np.median([len([p for p in c.points if p.type]) for g in bs for c in g]))
print('asc/desc',f.info.ascender,f.info.descender,'n glyphs',len(f),'kern',len(f.kerning),'space',f['space'].width)
