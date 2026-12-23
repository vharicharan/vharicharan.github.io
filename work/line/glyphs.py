"""fit_cal.json (source px) -> averaged, regularised centre-line models in font units
-> stroked + unioned integer outlines -> sources/Sathiyam-Line.ufo"""
import json,sys,math,numpy as np,os
import pathops, ufoLib2
from scipy.optimize import lsq_linear
from spec import G
H=os.path.dirname(os.path.abspath(__file__)); UFO=H+'/../../sources/Sathiyam-Line.ufo'
S=18.15            # font units per source px
BASE={1:92.84,2:219.64}  # image y (pixel-centre) of y=0 per line
RISE=math.tan(math.radians(2.2))
OPT=dict(w=91,winit=107,snap=0.65)
FIT={f['inst']:f for f in json.load(open(H+'/fit_cal.json'))}
SPEC={g['inst']:g for g in G}
def vec(f):
    v=[]
    for s in f['strokes']:
        for p in s:
            if p!='Z': v+=list(p)
    for q in f['quads']: v+=q
    return np.array(v,float)
def kinds(g):
    k=[]
    for s in g['strokes']:
        for p in s:
            if p!='Z':k+=['x','y']+(['r'] if len(p)>2 else [])
    for q in g['quads']:k+=['x']*4+['y']*2
    return np.array(k)
def average(insts,part=None):
    """register instances by mean offset, average parameters.  returns model, per-instance (dx,dy)"""
    vs=[];off=[]
    for i in insts:
        g=dict(SPEC[i]);f=dict(FIT[i])
        if part is not None: g['strokes']=g['strokes'][:part];f['strokes']=f['strokes'][:part];g['quads']=[];f['quads']=[]
        k=kinds(g);v=vec(f);v[k=='y']-=BASE[SPEC[i]['line']]
        o=[v[k=='x'].mean(),v[k=='y'].mean()];v[k=='x']-=o[0];v[k=='y']-=o[1];vs.append(v);off.append(o)
    v=np.mean(vs,0);off=np.array(off); v[k=='y']+=off[:,1].mean()
    res=np.array(vs); resd=res-res.mean(0)
    return g,k,v,off,resd
def tomodel(g,k,v):
    v=v.copy(); v[k=='y']*=-1; v=v*S
    it=iter(v);St=[]
    for s in g['strokes']: St.append(['Z' if p=='Z' else [float(next(it)) for _ in p] for p in s])
    return St,[[float(next(it)) for _ in q] for q in g['quads']]
LOG=[]
def regularise(name,g,St):
    """exact verticals; bars with the common rise. A segment is left as measured when snapping
    would move an end by more than OPT['snap'] px."""
    tol=OPT['snap']*S
    for ax in (0,1):
        idx={};rows=[]
        for si,s in enumerate(St):
            for pi,p in enumerate(s):
                if p!='Z': idx[(si,pi)]=len(idx)
        p0=np.array([St[a][b][ax] for a,b in idx]);A=[];b=[]
        for si,(s0,s) in enumerate(zip(g['strokes'],St)):
            n=len([p for p in s if p!='Z']);m=n if s[-1]=='Z' else n-1
            for i in range(m):
                j=(i+1)%n;a0,b0=s0[i],s0[j]
                if ax==0 and (a0[0]==b0[0] or abs(a0[0]-b0[0])<=1): t=0
                elif ax==1 and abs(a0[1]-b0[1])<abs(a0[0]-b0[0])*.15: t=RISE*(s[j][0]-s[i][0])
                else: continue
                dev=(s[j][ax]-s[i][ax]-t)/2
                if abs(dev)>tol: LOG.append((name,'free seg',si,i,'xy'[ax],round(dev/S,2)));continue
                r=np.zeros(len(p0));r[idx[(si,j)]]=1;r[idx[(si,i)]]=-1;A.append(r);b.append(t)
        if not A: continue
        A=np.array(A);b=np.array(b);p=p0+np.linalg.pinv(A)@(b-A@p0)
        for (a,c),x in zip(idx,p): St[a][c][ax]=float(x)
    return St
# ---------- stroker
def unit(a,b):
    d=np.subtract(b,a);return d/np.hypot(*d)
def stroke(path,s,w):
    closed=s[-1]=='Z';P=[np.array(p[:2]) for p in s if p!='Z'];R=[p[2] if len(p)>2 else 0 for p in s if p!='Z'];n=len(P);h=w/2
    L=[];Rr=[]
    def side(out,b,u,v,th,r,sgn,left):
        # offset on side sgn; u incoming dir, v outgoing dir
        nrm=lambda d:np.array([-d[1],d[0]])*sgn
        cr=u[0]*v[1]-u[1]*v[0]; inner=(cr>0)==(sgn>0)
        half=(math.pi-th)/2   # half turning angle
        rr=r-h if inner else r+h
        apex=b+(nrm(u)+nrm(v))/(1+u@v)*h
        if r<=0 or rr<18: out.append(('l',apex));return
        t=rr*math.tan(half);p0=apex-u*t;p1=apex+v*t;k=4/3*math.tan(half/2)*rr
        out.append(('l',p0));out.append(('c',p0+u*k,p1-v*k,p1))
    rng=range(n) if closed else range(1,n-1)
    for i in rng:
        b=P[i];u=unit(P[i-1],b);v=unit(b,P[(i+1)%n]);turn=math.acos(np.clip(u@v,-1,1))
        if turn<.03: continue
        r=R[i];mx=.98*min(np.hypot(*(P[i]-P[i-1])),np.hypot(*(P[(i+1)%n]-b)))
        lim=mx*(.5 if (closed or n>3) else 1)
        r=min(r,lim/math.tan(turn/2)) if r>0 else 0
        side(L,b,u,v,math.pi-turn,r,1,1);side(Rr,b,u,v,math.pi-turn,r,-1,0)
    def emit(pen,seq,close=True,start=True):
        for i,x in enumerate(seq):
            if x[0]=='l': (pen.moveTo if (i==0 and start) else pen.lineTo)(tuple(x[1]))
            else: pen.curveTo(*[tuple(q) for q in x[1:]])
    def reverse(seq):
        o=[];
        for i in range(len(seq)-1,-1,-1):
            x=seq[i]
            if x[0]=='c': o.append(('l',x[3]));o.append(('c',x[2],x[1],seq[i-1][1]))
            elif i+1<len(seq) and seq[i+1][0]=='c': continue
            else:o.append(x)
        return o
    pen=path.getPen()
    if closed:
        emit(pen,L);pen.closePath();emit(pen,reverse(Rr));pen.closePath();return
    def cap(a,b,end):  # a=free end, b=next vertex. cut vertical/horizontal
        d=unit(a,b);nn=np.array([-d[1],d[0]])
        if abs(d[1])<.12: o=[a+np.array([0,1.])*h/abs(d[0]),a-np.array([0,1.])*h/abs(d[0])]
        elif abs(d[0])<.12: o=[a+np.array([1.,0])*h/abs(d[1]),a-np.array([1.,0])*h/abs(d[1])]
        else:o=[a+nn*h,a-nn*h]
        return o if (o[0]-a)@nn>0 else o[::-1]
    l0,r0=cap(P[0],P[1],0);r1,l1=cap(P[-1],P[-2],1)
    emit(pen,[('l',l0)]+L+[('l',l1),('l',r1)]+reverse(Rr)+[('l',r0)]);pen.closePath()
def outline(St,quads,w,extra=()):
    ps=pathops.Path()
    for i,s in enumerate(St):
        q=pathops.Path();stroke(q,s,w[i] if isinstance(w,(list,tuple)) else w);q.simplify(fix_winding=True)
        ps.addPath(q)
    for q in quads:
        qp=pathops.Path();pen=qp.getPen();pen.moveTo((q[0],q[4]));pen.lineTo((q[1],q[4]));pen.lineTo((q[3],q[5]));pen.lineTo((q[2],q[5]));pen.closePath();qp.simplify(fix_winding=True);ps.addPath(qp)
    ps.simplify(fix_winding=True,keep_starting_points=False)
    return ps
PULLI=(14.2,9.1)
def pulli(q):
    cx=(q[0]+q[1]+q[2]+q[3])/4;cy=(q[4]+q[5])/2;return [cx-PULLI[0]*S/2,cx+PULLI[0]*S/2]*2+[cy+PULLI[1]*S/2,cy-PULLI[1]*S/2]
