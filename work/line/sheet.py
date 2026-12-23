import json,sys,cv2,numpy as np
from model import *; from ink import load
Z,_,_=load(); F=json.load(open(sys.argv[1]));F=[f for f in F if len(sys.argv)<4 or f['inst'] in sys.argv[3]]; CAL=json.load(open('cal.json')); pre=sys.argv[2]
k=6; rows=[]
for f in F:
    b=f['box']; p=f['psf'] or [CAL['s'],CAL['a']]
    m=f['A']*render(b,f['strokes'],f['quads'],f['wv'],f['wh'],p[0],p[1],3.)+f['b']; z=Z[b[2]:b[3],b[0]:b[1]]
    X,Y=grid(*b,ss=k); D=sdf(X,Y,f['strokes'],f['quads'],f['wv'],f['wh'])
    up=lambda a:cv2.resize(np.clip(a,0,255).astype(np.uint8),None,fx=k,fy=k,interpolation=2)
    a=cv2.cvtColor(up(z*2+30),8); e=(np.abs(D)*k<.6); a[e]=(0,255,0)
    d=cv2.cvtColor(up((z-m)*3+128),8)
    im=np.hstack([a,d]); cv2.putText(im,f['inst']+' '+f['name'],(3,14),0,.45,(0,255,255)); rows.append(im)
for i in range(0,len(rows),6):
    r=rows[i:i+6]; pr=[r[j:j+2] for j in range(0,len(r),2)]; out=[]
    for q in pr:
        H=max(x.shape[0] for x in q); out.append(np.hstack([cv2.copyMakeBorder(x,0,H-x.shape[0],0,8,0) for x in q]))
    W=max(o.shape[1] for o in out); cv2.imwrite(f'{pre}{i//6}.png',np.vstack([cv2.copyMakeBorder(o,0,6,0,W-o.shape[1],0) for o in out]))
