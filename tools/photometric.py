"""Threshold-free weight check. Model per image: scan = bg_line + (ink-bg)*blur(font mask grown by d px).
sigma, ink and bg are shared by all lines of an image; d is free per line. usage: photometric.py <image prefix> [summary]"""
import sys,json; sys.path.insert(0,'tools')
import numpy as np, cv2, shape
from scipy.ndimage import distance_transform_edt as edt
cv2.setNumThreads(1)
UP=4; OFF=np.round(np.arange(-.6,.61,.1),2); SIG=np.round(np.arange(.6,3.01,.2),2)
rows=[r for r in json.load(open(sys.argv[2] if len(sys.argv)>2 else 'work/compare/summary.json')) if '/img/'+sys.argv[1] in r['image']]
lines={l['id']:l for l in json.load(open('tools/lines.json'))}
S={}
for r in rows:
    im=cv2.imread(r['image']).astype(np.float64); x0,y0,x1,y1=r['box']; crop=im[y0:y1,x0:x1]; h,w=crop.shape[:2]
    keep=np.ones((h,w),bool)
    for a,b,c,d in lines[r['id']].get('erase',[]): keep[max(0,b-y0-1):max(0,d-y0+1),max(0,a-x0-1):max(0,c-x0+1)]=False
    f=shape.load(r['font']); t=r['transform']
    cov=f.render(f.shape(r['text'],r['features']),t['scale_px_per_unit']*UP,((t['origin_x']-x0)*UP,(t['origin_y']-y0)*UP),(h*UP,w*UP),t['angle_deg_clockwise'],supersample=1)>.5
    sd=(edt(cov)-edt(~cov)).astype(np.float32)
    k=keep&(cv2.dilate((cv2.resize(cov.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)>0).astype(np.uint8),np.ones((13,13)))>0)
    Y=crop[k]
    for i,o in enumerate(OFF):
        m=np.clip(sd+o*UP+.5,0,1)
        for j,s in enumerate(SIG):
            b=cv2.resize(cv2.GaussianBlur(m,(0,0),float(s*UP)),(w,h),interpolation=cv2.INTER_AREA)[k].astype(float)
            A=np.c_[1-b,b]; S[r['id'],i,j]=(A.T@A,A.T@Y,(Y**2).sum(),Y.size)
ids=[r['id'] for r in rows]; z=int(np.argmin(abs(OFF)))
def fit(offs,j):
    P=[S[i,offs[i],j] for i in ids]; M=sum(p[0] for p in P); V=sum(p[1] for p in P); c=np.linalg.solve(M,V)
    return np.sqrt((sum(p[2] for p in P)-(V*c).sum())/sum(p[3] for p in P)),c
def lrss(i,o,j,c): M,V,q,n=S[i,o,j]; return q-2*(V*c).sum()+(c*(M@c)).sum()
def solve(j,free=True):
    o={i:z for i in ids}
    for _ in range(12 if free else 0):
        c=fit(o,j)[1]; n={i:min(range(len(OFF)),key=lambda q:lrss(i,q,j,c)) for i in ids}
        if n==o: break
        o=n
    return (*fit(o,j),o,j)
a=min((solve(j,False) for j in range(len(SIG))),key=lambda x:x[0]); b=min((solve(j) for j in range(len(SIG))),key=lambda x:x[0])
rgb=lambda v:[int(round(x)) for x in v[::-1]]
for n,x in(('as built',a),('best    ',b)): print(sys.argv[1],n,f"rms {x[0]:.2f} sigma {SIG[x[3]]}",'bg',rgb(x[1][0]),'ink',rgb(x[1][1]),{i:float(OFF[o]) for i,o in x[2].items()})
print(' harness ink',{r['id']:r['colours_rgb']['ink'] for r in rows}, 'bg',{r['id']:r['colours_rgb']['background'] for r in rows})
