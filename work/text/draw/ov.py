"""clean master over every scan instance of the letter (registered by translation)"""
import sys; sys.path.insert(0,'draw')
from kit import *; import letters as Lt, ufoLib2, json
from fontTools.pens.freetypePen import FreeTypePen; from fontTools.misc.transform import Transform
from reg import register,dist_stats
f=ufoLib2.Font.open('crops/phase1.ufo'); s=.25; W,Hh=640,420; OX,OY=120,120
def rast(name):
    b=f[name].getBounds(f); p=FreeTypePen(None); f[name].draw(p); return (p.array(width=W,height=Hh,transform=Transform(s,0,0,s,OX-b.xMin*s,OY),contain=False)[::-1]).astype(np.float32).copy()
def xmin(st): return min(sample(q[0] if isinstance(q,tuple) else q)[:,0].min() for q in st)-50
def clean(st,w):
    a,x0,y0=ink(st,w); return cv2.warpAffine(a.astype(np.float32),np.float32([[G*s,0,OX+(x0-xmin(st))*s],[0,G*s,OY+y0*s]]),(W,Hh),flags=cv2.INTER_LINEAR)
def model(n):
    if n in Lt.M: d=Lt.M[n]; return d['st'],d['w']
    b,k=n.rsplit('_',1); d=Lt.M[b]; st=list(d['st'])
    if k=='pulli': st+=Lt.pulli(d['px'])
    if k=='isign': st+=Lt.isign(*d['i'])
    if k=='iisign': st+=Lt.iisign(*d['i'])
    return st,d['w']
IN=json.load(open('instances.json'))
def cast_inst(n):
    g=n+'-tamil' if not n.endswith('.old') else n[:-4]+'-tamil.old'
    t=IN.get(g,{}).get('instances',[]); r=[(g+(f'.alt{i+1}' if len(t)>1 else ''),a[0]) for i,a in enumerate(t)]
    return [x for x in r if x[1] in('c1','c2','c3','c4')] or r
def report(names,fn,out=None):
    tiles=[]
    for n in names:
        st,w=model(n); c=clean(st,w); A=[]; I=cast_inst(n); R=[]
        for nm,L in I:
            r=rast(nm); dx,dy=register(c,r); r=cv2.warpAffine(r,np.float32([[1,0,dx],[0,1,dy]]),(W,Hh)); R.append(r); A.append(dist_stats(c>.5,r>.5)[0]*8/s)
        pw=[dist_stats(R[i]>.5,R[j]>.5)[0]*8/s for i in range(len(R)) for j in range(i)]
        l=f"{n:14s} clean->instances {np.round(A).astype(int).tolist()} mean {np.mean(A):.1f}u | inst-inst {np.mean(pw) if pw else float('nan'):.1f}u"; print(l)
        if out is not None: out.append((n,A,pw))
        v=np.full((Hh,W,3),255.)
        for r in R: v*=1-(.75/len(R)**.7)*r[...,None]*np.array([.25,.45,.75])
        v=v.astype(np.uint8); cs,_=cv2.findContours((c>.5).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,cs,-1,(0,0,220),1)
        v=v[::-1]; xs=np.where((c>.3).any(0))[0]; v=v[:,max(xs.min()-40,0):xs.max()+40].copy()
        for y in(0,600): cv2.line(v,(0,int(Hh-OY-y*s)),(v.shape[1],int(Hh-OY-y*s)),(200,150,0),1)
        cv2.putText(v,n,(3,12),0,.4,(0,0,0),1); tiles.append(v)
    rows=[];cur=[];w_=0
    for t in tiles:
        if w_+t.shape[1]>1800: rows.append(cur);cur=[];w_=0
        cur.append(t);w_+=t.shape[1]
    rows.append(cur); cv2.imwrite(fn,np.vstack([np.pad(np.hstack(r),((0,0),(0,1800-sum(t.shape[1] for t in r)),(0,0)),constant_values=255) for r in rows]))
NAMES='aasign pa ma ya ra na ca ka ta va e la_isign nnna_pulli nna sa_pulli ssa_pulli ja aisign esign eesign a ca_isign ca_iisign ta_isign ra_isign va_isign pa_isign ja_isign ta_pulli pa_pulli ra_pulli'.split()
if __name__=='__main__': report(NAMES,'crops/ov.png')
