"""Topology simplification + joint least-squares refinement of a G1 cubic outline (source-pixel units)."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from fit import *
T=np.linspace(0,1,15)[:-1]+1/28
B=np.c_[(1-T)**3,3*T*(1-T)**2,3*T*T*(1-T),T**3]
FT=np.linspace(0,1,13)[:-1]; FB=np.c_[(1-FT)**3,3*FT*(1-FT)**2,3*FT*FT*(1-FT),FT**3]
_t=np.linspace(0,1,40); BB=np.c_[(1-_t)**3,3*_t*(1-_t)**2,3*_t*_t*(1-_t),_t**3]
def u(a): return np.array([np.cos(a),np.sin(a)])
class Out:
    def __init__(s,S,nodes):   # nodes: dict p, tin(angle fwd), tout, ho, hi, corner, k(index in S)
        s.S=S;s.n=nodes;s.tree=cKDTree(S); t=np.roll(S,-1,0)-np.roll(S,1,0); t/=np.hypot(*t.T)[:,None]; s.N=np.c_[-t[:,1],t[:,0]]
    def ctrl(s,a,b): return np.array([a['p'],a['p']+a['ho']*u(a['to']),b['p']-b['hi']*u(b['ti']),b['p']])
    def dist(s,q):
        d,i=s.tree.query(q); return ((q-s.S[i])*s.N[i]).sum(1),d
    def segerr(s,a,b,back=True):
        X=B@s.ctrl(a,b); _,d=s.dist(X); e=d.max()
        if back:
            F=BB@s.ctrl(a,b) 
            ks=np.arange(a['k'],b['k'] if b['k']>a['k'] else b['k']+len(s.S)+1,2)%len(s.S)
            if len(ks): e=max(e,cKDTree(F).query(s.S[ks])[0].max())
        return e
    def opt(s,ids,free,nev=12):
        """ids: consecutive node indices (window); free: indices of nodes whose pos/angle may move"""
        n=s.n; segs=[(ids[i],ids[i+1]) for i in range(len(ids)-1)]
        x0=[];mp=[]
        for i in dict.fromkeys(free):
            q=n[i]; x0+=[0.];mp.append((i,'d'))
            if q['corner']: x0+=[0.];mp.append((i,'t'))     # corner also slides along
            if q['corner']: x0+=[q['ti'],q['to']];mp+=[(i,'ti'),(i,'to')]
            elif not q['ext']: x0+=[q['to']];mp.append((i,'a'))
        for a,b in segs: x0+=[np.log(n[a]['ho'])];mp.append((a,'ho')); x0+=[np.log(n[b]['hi'])];mp.append((b,'hi'))
        p0={i:n[i]['p'].copy() for i in free}; nm={i:u(n[i]['to']+np.pi/2) for i in free}; tg={i:u(n[i]['to']) for i in free}
        chord=[max(np.hypot(*(n[b]['p']-n[a]['p'])),.5) for a,b in segs]
        def put(x):
            off={i:np.zeros(2) for i in p0}
            for v,(i,k) in zip(x,mp):
                if k=='d': off[i]=off[i]+v*nm[i]
                elif k=='t': off[i]=off[i]+v*tg[i]
                elif k=='a': n[i]['to']=n[i]['ti']=v
                elif k in('ti','to'): n[i][k]=v
                else: n[i][k]=np.exp(np.clip(v,-3,4))
            for i in p0: n[i]['p']=p0[i]+off[i]
        def res(x):
            put(x); r=[]
            for (a,b),c in zip(segs,chord):
                X=B@s.ctrl(n[a],n[b]); r.append(s.dist(X)[0]); 
                r.append([.2*np.log(n[a]['ho']/c/.36),.2*np.log(n[b]['hi']/c/.36)])
            r.append([.05*v for v,(i,k) in zip(x,mp) if k=='t'])
            return np.concatenate(r)
        R=least_squares(res,x0,max_nfev=nev,method='trf'); put(R.x); return R.cost
def refine(P,px,hole=False,tol=.6,sm=.7,step=.25):
    segs,cor,_=fit(P,px,hole=hole,sm=sm,tol=min(tol,.38),ltol=.0,prom=.6,tw=1.0)
    X,st=resample(P/px,step); N=len(X); S=smooth(X,(sm*.8 if N*st<14 else sm)/st)
    if N*st<(30 if px<25 else 16): return segs,cor
    nodes=[];m=len(segs)
    for i,sg in enumerate(segs):
        pv=segs[i-1]; p=np.array(sg[1])/px
        o=(np.array(sg[2])-np.array(sg[1]))/px; q=(np.array(pv[-1])-np.array(pv[-2]))/px
        if sg[0]=='l': o=o/3
        if pv[0]=='l': q=q/3
        to,ti=np.arctan2(o[1],o[0]),np.arctan2(q[1],q[0]); c=bool(cor[i])
        if not c: to=ti=np.arctan2(*(u(to)+u(ti))[::-1])
        nodes.append(dict(p=p,to=to,ti=ti,ho=max(np.hypot(*o),.1),hi=max(np.hypot(*q),.1),corner=c,ext=False,k=int(np.argmin(((S-p)**2).sum(1)))))
    O=Out(S,nodes); import copy
    ring=lambda i,k: (i+k)%len(O.n)
    def win(i,a,b): return [ring(i,k) for k in range(a,b+1)]
    bad={}
    while len(O.n)>3:
        best=None
        for i,q in enumerate(O.n):
            if q['corner']: continue
            key=id(q)
            if key in bad: c=bad[key]
            else:
                save=O.n; O.n=[copy.deepcopy(z) for z in save]; a,b=ring(i,-1),ring(i,1)
                arc=((O.n[b]['k']-O.n[a]['k'])%N)*st; O.n[a]['ho']=.36*arc;O.n[b]['hi']=.36*arc
                del O.n[i]; L=len(O.n); j=i%L; ids=[(j-2)%L,(j-1)%L,j,(j+1)%L]
                if L<4: ids=[(j-1)%L,j]
                O.opt(ids,ids[1:-1] if len(ids)==4 else ids)
                e=max(O.segerr(O.n[ids[t]],O.n[ids[t+1]]) for t in range(len(ids)-1)); c=(e,O.n); O.n=save; bad[key]=c
            if best is None or c[0]<best[0]: best=(c[0],i,c[1])
        if best is None or best[0]>tol: break
        i=best[1]; old=O.n; L=len(old); touched={ring(i,k) for k in range(-4,5)}
        O.n=best[2]; 
        # keep identity (and cached trial) only for nodes far from the change
        newl=[]; q=0
        nb={}
        for t in range(L):
            if t==i: continue
            newl.append(O.n[q]); 
            if t not in touched and id(old[t]) in bad: pass
            q+=1
        bad={}  if L<14 else {id(newl[q_]):None for q_ in ()}
        O.n=newl
    L=len(O.n)
    # global polish
    for s0 in range(0,L):
        ids=[(s0+k)%L for k in range(min(4,L))]
        if L>=5:
            sv=[copy.deepcopy(O.n[t]) for t in ids]; er=lambda: max(O.segerr(O.n[ids[t]],O.n[ids[t+1]]) for t in range(3)); e0=er(); O.opt(ids,ids[1:-1],8)
            if er()>max(e0,.8*tol)+.02:
                for t,q in zip(ids,sv): O.n[t].update(q)
    # snap near-H/V tangents
    for q in O.n:
        if not q['corner']:
            a=q['to']; r=round(a/(np.pi/2))*np.pi/2
            if abs(a-r)<np.radians(5): q['to']=q['ti']=r
    worst=max(O.segerr(O.n[i],O.n[(i+1)%L]) for i in range(L))
    if worst>1.6*tol: print('REFINE worst %.2f'%worst,'nodes',L); return segs,cor
    out=[];flags=[]
    for i in range(L):
        a,b=O.n[i],O.n[(i+1)%L]; C=O.ctrl(a,b)
        # insert extrema by exact subdivision
        ts=[]
        for ax in(0,1):
            d=C[1:,ax]-C[:-1,ax]; r=np.roots([d[0]-2*d[1]+d[2],2*(d[1]-d[0]),d[0]]) if abs(d[0]-2*d[1]+d[2])>1e-9 else ([d[0]/(2*(d[0]-d[1]))] if abs(d[0]-d[1])>1e-9 else [])
            ts+=[float(np.real(t)) for t in r if abs(np.imag(t))<1e-9 and .1<np.real(t)<.9]
        ts=sorted(ts); ts=[t for k,t in enumerate(ts) if k==0 or t-ts[k-1]>.12]
        cur=C;t0=0.;first=True
        for t in ts+[None]:
            if t is None: piece=cur
            else:
                w=(t-t0)/(1-t0); a1=cur[0]+(cur[1]-cur[0])*w;b1=cur[1]+(cur[2]-cur[1])*w;c1=cur[2]+(cur[3]-cur[2])*w;d1=a1+(b1-a1)*w;e1=b1+(c1-b1)*w;f1=d1+(e1-d1)*w
                # force exact H/V tangent
                h=e1-d1; k=int(np.argmin(abs(h))); d1[k]=f1[k];e1[k]=f1[k]
                piece=np.array([cur[0],a1,d1,f1]);cur=np.array([f1,e1,c1,cur[3]]);t0=t
            dev=linedev(np.array([piece[0],piece[1],piece[2],piece[3]])); 
            out.append(['l',piece[0]*px,piece[3]*px] if dev<.10 and np.hypot(*(piece[3]-piece[0]))>3 else ['c']+[c*px for c in piece]); flags.append(a['corner'] if first else False); first=False
    return out,flags
