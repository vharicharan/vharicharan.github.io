import sys,io,contextlib;sys.path.insert(0,'work/display')
with contextlib.redirect_stdout(io.StringIO()):
    import make_ufo as M
import numpy as np,cv2
from scipy.spatial import cKDTree
G=M.G
def ras(Cs,s=.5,pad=60):
    lo,hi,_=M.bbox(Cs);w,h=((hi-lo)*s+2*pad*s).astype(int);m=np.zeros((h,w),np.uint8)
    P=[np.round((M.area(S)[1]-lo+pad)*s*16).astype(np.int32) for S in Cs];cv2.fillPoly(m,P,1,shift=4);return m,lo-pad,s
def scan(n,y=None,x=None):
    m,o,s=ras(G[n],1);r=m.astype(int);r=r[int(y-o[1])] if y is not None and 0<=y-o[1]<len(m) else np.zeros(3,int) if y is not None else r[:,int(x-o[0])]
    d=np.diff(np.r_[0,r,0]);a=np.where(d==1)[0];b=np.where(d==-1)[0];k=o[0] if y is not None else o[1]
    return [(int(p+k),int(q-p)) for p,q in zip(a,b)]
def cmp(A,B,sel=None):
    a=np.vstack([M.area(S)[1] for S in A]);b=np.vstack([M.area(S)[1] for S in B])
    if sel:a=a[sel(a)];
    t=np.array([b[:,0].mean()-a[:,0].mean(),b[:,1].mean()-a[:,1].mean()]);K=cKDTree(b)
    for _ in range(60):
        d,i=K.query(a+t);g=d<np.percentile(d,85)+1;t=t+np.median((b[i]-(a+t))[g],axis=0)*.8+(b[i]-(a+t))[g].mean(0)*.2
    d=K.query(a+t)[0];return t.round(1),np.round([d.mean(),np.percentile(d,95),d.max()],1)
for n in G:
    lo,hi,_=M.bbox(G[n]);print(f'{n:20s} x {hi[0]-lo[0]:5.0f}  y {lo[1]:5.0f}..{hi[1]:5.0f}  y=300 strokes {[w for _,w in scan(n,y=300)]}  y=150 {[w for _,w in scan(n,y=150)]} y=450 {[w for _,w in scan(n,y=450)]}')
low=M.low
ta=G['ta_pulli-tamil'];ta=low(ta)
print('ta(th.pulli) -> ti',cmp(ta,G['ta_isign-tamil']));print('ta(th.pulli) -> lo ta',cmp(ta,G['ta-tamil']))
print('ta counters thu',cmp(ta,G['ta_usign-tamil'],lambda a:(a[:,1]>0)&(a[:,0]-a[:,0].min()<900)))
print('ya -> ya.alt',cmp(G['ya-tamil'],G['ya-tamil.alt']));print('ya.alt->ya',cmp(G['ya-tamil.alt'],G['ya-tamil']))
print('triangle',cmp(G['pulli-tamil'],M.high(ta)) if M.high(ta) else cmp(G['pulli-tamil'],M.high(G['ta_pulli-tamil'])))
print('ring',cmp(M.high(G['ka_pulli-tamil']),M.high(G['nnna_pulli-tamil'])));print('ka in kpulli',cmp(low(G['ka_pulli-tamil']),G['ka-tamil']))
for n in('ma_pulli-tamil','ta_pulli-tamil','ka_pulli-tamil','nnna_pulli-tamil'):
    lo,hi,_=M.bbox(M.high(G[n]));print('pulli',n,(hi-lo).round(),'bottom',lo[1].round(),'top',hi[1].round())
for S in M.high(G['ma_pulli-tamil'])+M.high(G['ta_pulli-tamil']):print('tri',[tuple(np.round(s[0])) for s in S])
def cuts(n,xs):
    for x in xs:print('  col',n,x,scan(n,x=x))
for n in('i-tamil','ta_usign-tamil','ca-tamil','ta_pulli-tamil','ta_isign-tamil','ma_pulli-tamil','ka-tamil','ta-tamil','aasign-tamil','llla_usign-tamil','ra_usign-tamil','ya-tamil','question'):
    lo,hi,_=M.bbox(G[n]);cuts(n,[int(lo[0]+f*(hi[0]-lo[0])) for f in(.2,.35,.5,.65,.8)])
# self-intersection + thinnest wall
def inter(P,Q,same):
    a=P;b=np.roll(P,-1,0);c=Q;d=np.roll(Q,-1,0);cr=lambda u,v:u[...,0]*v[...,1]-u[...,1]*v[...,0]
    A,B,C,D=a[:,None],b[:,None],c[None],d[None]
    h=(cr(B-A,C-A)*cr(B-A,D-A)<0)&(cr(D-C,A-C)*cr(D-C,B-C)<0);return int(h.sum())
import ufoLib2
from fontTools.pens.recordingPen import RecordingPen
u=ufoLib2.Font.open('sources/Sathiyam-Display.ufo');bad=[]
for g in u:
    Ps=[]
    for c in g:
        p=RecordingPen();c.draw(p);S=[];cur=None
        for op,a in p.value:
            if op=='moveTo':cur=st=a[0]
            elif op=='lineTo':S.append((cur,a[0]));cur=a[0]
            elif op=='curveTo':S.append((cur,)+a);cur=a[-1]
        if cur!=st:S.append((cur,st))
        ar,P=M.area([tuple(np.array(q,float) for q in s) for s in S]);Ps.append(P)
        for s in S:
            if len(s)==4:
                s=np.array(s,float);t=np.linspace(0,1,60)[:,None];B=(1-t)**3*s[0]+3*(1-t)**2*t*s[1]+3*(1-t)*t*t*s[2]+t**3*s[3]
                o=max((np.minimum(s[0],s[3])-B.min(0)).max(),(B.max(0)-np.maximum(s[0],s[3])).max())
                if o>3:bad.append((g.name,'extremum miss',round(o,1)))
    for i in range(len(Ps)):
        for j in range(i,len(Ps)):
            k=inter(Ps[i],Ps[j],i==j)
            if k:bad.append((g.name,'intersect',i,j,k))
print('BAD',bad);print('points',{g.name:sum(p.segmentType is not None for c in g for p in c) for g in u})
