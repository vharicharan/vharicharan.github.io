"""stroke thickness (2 x distance transform on the skeleton), traced vs drawn"""
import sys,os;sys.path.insert(0,'work/poster')
import ufoLib2,numpy as np,cv2,view
from skimage.morphology import skeletonize
f=ufoLib2.Font.open('sources/Sathiyam-Poster.ufo')
def th(n):
    m=view.raster(view.polys(f,f[n]),200,1200,.5,900,950,1)>127 if 0 else view.raster([p for p in view.polys(f,f[n])],150,620,.5,900,860,1)>127
    d=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5);s=skeletonize(m);return 4*d[s]
T=['ta-tamil','ka-tamil','aasign-tamil','ra_usign-tamil','a-tamil','llla_usign-tamil','nnna-tamil','ya-tamil']
q=lambda a:'p10 %.0f  median %.0f  p90 %.0f'%tuple(np.percentile(a,[10,50,90]))
print('traced ',q(np.concatenate([th(n) for n in T])))
D=[g.name for g in f if '-tamil' in g.name and 'alt' not in g.name and g.name not in T and 'pulli' not in g.name and g.name!='anusvara-tamil'];R={n:th(n) for n in D}
print('drawn  ',q(np.concatenate(list(R.values()))))
o=sorted(R,key=lambda n:np.median(R[n]));print('lightest',[(n,round(float(np.median(R[n])))) for n in o[:8]]);print('heaviest',[(n,round(float(np.median(R[n])))) for n in o[-8:]])

import collections,json
fam=collections.defaultdict(dict)
for n,v in R.items():fam[n.replace('-tamil','').replace('.old','').split('_')[0] if not n.startswith('ka_ssa') else 'ka_ssa'][n.replace('-tamil','')]=float(np.median(v))
for n in T:fam[n.replace('-tamil','').split('_')[0]][n.replace('-tamil','')+'*']=float(np.median(th(n)))
lo,hi=94*.92,94*1.08
print('family medians (* = traced); band %.1f-%.1f'%(lo,hi))
rows=[]
for k,d in fam.items():
    m=np.median(list(d.values()));out={a:round(b) for a,b in d.items() if not lo<=b<=hi};rows.append((k,len(d),m,out))
    print(f'{k:12s} n={len(d)} median {m:5.1f} {"" if lo<=m<=hi else "OUT"} {out or ""}')
