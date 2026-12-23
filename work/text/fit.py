"""Contour -> clean cubic outline. DP over candidate nodes: fewest G1 cubics/lines within tolerance; corners & extrema mandatory."""
import numpy as np
from scipy.ndimage import gaussian_filter1d as g1
def resample(P,step):
    P=P if np.allclose(P[0],P[-1]) else np.vstack([P,P[:1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; k=np.r_[True,np.diff(d)>1e-9]; P=P[k];d=d[k]
    n=max(int(round(d[-1]/step)),16); t=np.arange(n)*d[-1]/n
    return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])],d[-1]/n
def smooth(P,s):
    a=g1(P,s,axis=0,mode='wrap'); return a+ (a-g1(a,s,axis=0,mode='wrap'))*1.0   # shrink-compensated
def bez(p,t): 
    m=1-t; return np.outer(m**3,p[0])+np.outer(3*m*m*t,p[1])+np.outer(3*m*t*t,p[2])+np.outer(t**3,p[3])
def fitseg(Q,t0,t1,iters=4):
    """LS cubic with end tangents t0 (out of start), t1 (out of end, pointing back). returns ctrl, maxerr, rms"""
    a,b=Q[0],Q[-1]; L=np.hypot(*np.diff(Q,axis=0).T); d=np.r_[0,np.cumsum(L)]; u=d/d[-1]; c=np.hypot(*(b-a)); arc=d[-1]
    best=None
    for it in range(iters):
        m=1-u;B0,B1,B2,B3=m**3,3*m*m*u,3*m*u*u,u**3
        R=Q-np.outer(B0+B1,a)-np.outer(B2+B3,b)
        A1=np.outer(B1,t0).ravel();A2=np.outer(B2,t1).ravel(); r=R.ravel()
        a11,a12,a22=A1@A1,A1@A2,A2@A2; det=a11*a22-a12*a12; b1,b2=A1@r,A2@r
        if det>1e-6*a11*a22: al,be=(b1*a22-b2*a12)/det,(a11*b2-a12*b1)/det
        else: al=be=arc/3
        lo,hi=.12*arc,.75*arc
        if not(lo<=al<=hi): al=min(max(al,lo),hi); be=(b2-a12*al)/a22
        if not(lo<=be<=hi): be=min(max(be,lo),hi); al=min(max((b1-a12*be)/a11,lo),hi)
        C=np.array([a,a+al*t0,b+be*t1,b]); X=bez(C,u); e=np.hypot(*(X-Q).T); me=e.max()
        if best is None or me<best[1]: best=(C,me,np.sqrt((e**2).mean()))
        # reparam (newton)
        d1=3*(C[1:]-C[:-1]);d2=2*(d1[1:]-d1[:-1])
        D1=np.outer((1-u)**2,d1[0])+np.outer(2*(1-u)*u,d1[1])+np.outer(u*u,d1[2]);D2=np.outer(1-u,d2[0])+np.outer(u,d2[1])
        num=((X-Q)*D1).sum(1);den=(D1**2).sum(1)+((X-Q)*D2).sum(1); den=np.where(np.abs(den)<1e-9,1e9,den)
        u=np.clip(u-num/den,0,1); u[0]=0;u[-1]=1; u=np.maximum.accumulate(u)
    return best
def infl(C):
    a,b,c=C[1]-C[0],C[2]-C[1],C[3]-C[2]
    return (a[0]*b[1]-a[1]*b[0])*(b[0]*c[1]-b[1]*c[0])<0
def linedev(Q):
    a,b=Q[0],Q[-1];v=b-a;n=np.hypot(*v); 
    if n<1e-6: return 1e9
    return np.abs((Q-a)@np.array([-v[1],v[0]])/n).max()
def fit(P,px,tol=.33,step=.25,sm=.6,cang=92,cw=1.5,hole=False,prom=.8,tw=1.5,ltol=.4):
    """P: closed contour in font units; px: units per source px. returns list of segs ('l',p0,p1)|('c',p0,c1,c2,p1), corner flags"""
    X,st=resample(P/px,step); N=len(X)
    if N*st<14: sm*=.8
    S=smooth(X,sm/st)
    _a=abs(.5*np.sum(X[:,0]*np.roll(X[:,1],-1)-np.roll(X[:,0],-1)*X[:,1])); circ=4*np.pi*_a/(N*st)**2
    if circ>.86 and N*st*px<1150:     # dots and small round counters: low-order Fourier shape, no scan lumps
        z=np.fft.fft(X[:,0]+1j*X[:,1]); f=np.abs(np.fft.fftfreq(N)*N); z[f>(3 if hole else 2)]=0; z=np.fft.ifft(z); S=np.c_[z.real,z.imag]
    T=np.roll(S,-1,0)-np.roll(S,1,0); T/=np.hypot(*T.T)[:,None]+1e-12
    ang=np.unwrap(np.arctan2(T[:,1],T[:,0])); tot=ang[-1]-ang[0]
    w=max(int(round(cw/st)),2)
    def tdir(i,o,l):  # chord direction from offset o, length l steps
        a,b=S[(i+o)%N],S[(i+o+l)%N]; v=(b-a)*np.sign(l); return v/ (np.hypot(*v)+1e-12)
    turn=np.zeros(N)
    for i in range(N):
        a=tdir(i,-w,-3);b=tdir(i,w,3); a=-(-a)
        turn[i]=np.degrees(np.arctan2(a[0]*b[1]-a[1]*b[0],a@b))
    corners=[]
    area=.5*np.sum(X[:,0]*np.roll(X[:,1],-1)-np.roll(X[:,0],-1)*X[:,1])
    sgn=np.sign(area)*(-1 if hole else 1)      # turn*sgn>0 : convex for the ink
    at=np.where(turn*sgn>0,turn*sgn*(cang/98.),-turn*sgn*(cang/80.))
    if hole and abs(area)<45: at=at*0
    if N*st>14:
      for i in range(N):
        win=[(i+k)%N for k in range(-2*w,2*w+1)]
        if at[i]>cang and at[i]>=at[win].max(): 
            if not corners or min((i-c)%N for c in corners)>w: corners.append(i)
    # sub-window curvature position refine: choose max |curv| within +-w
    curv=np.gradient(ang)
    corners=sorted({max([(c+k)%N for k in range(-w,w+1)],key=lambda j:abs(curv[j])) for c in corners})
    # extrema with prominence
    ext=set()
    for ax in (0,1):
        v=S[:,ax]; 
        for sg in (1,-1):
            z=sg*v; r=max(int(1.2/st),2)
            for i in range(N):
                win=z[[(i+k)%N for k in range(-r,r+1)]]
                if z[i]>=win.max() and z[i]>z[i-1]:
                    # prominence: walk both ways until drop of .45px, before exceeding z[i]
                    ok=0
                    for s in (1,-1):
                        for k in range(1,N):
                            q=z[(i+s*k)%N]
                            if q>z[i]+1e-9: break
                            if q<z[i]-min(prom,.12*N*st**1/4 if N*st<30 else prom): ok+=1;break
                    if ok==2 and not any(min((i-c)%N,(c-i)%N)*st<1.6 for c in corners): ext.add(i)
    ext=sorted(ext); E=[]
    for i in ext:
        if E and (i-E[-1])*st<1.0: continue
        E.append(i)
    # candidate nodes
    cs=max(int(round(1.0/st)),1)
    mand=sorted(set(corners)|set(E)); 
    if not mand: mand=[0]
    cand=[]
    for a,b in zip(mand,mand[1:]+[mand[0]+N]):
        n=max(int(round((b-a)/cs)),1); cand+= [(a+int(round(k*(b-a)/n))) for k in range(n)]
    cand=sorted(set(cand)); o=cand[0]; M=len(cand); cand=cand+[c+N for c in cand]+[cand[0]+2*N]
    ms={m for m in mand}; cset=set(corners); eset=set(E)
    def tang(i,side):
        j=i%N
        if j in cset:
            k=int(round(.9/st)); l=max(int(round(1.6/st)),2); v=tdir(j,k*side,l*side); 
            return v*1.0 if side>0 else -v*1.0
        v=T[j].copy()
        k=max(int(tw/st) if N*st>30 else int(.75/st),1); v=S[(j+k)%N]-S[(j-k)%N]; v/=np.hypot(*v)
        if j in eset or min(abs(v))<.10: v=np.where(np.abs(v)==np.abs(v).max(),np.sign(v),0.)
        return v if side>0 else -v
    tout={c:tang(c,1) for c in cand};tin={c:tang(c,-1) for c in cand}
    # tdir for side<0 returns forward dir*..; ensure tin points backwards
    for c in cand:
        j=c%N; b=S[(j-3)%N]-S[j]
        if tin[c]@b<0: tin[c]=-tin[c]
        f=S[(j+3)%N]-S[j]
        if tout[c]@f<0: tout[c]=-tout[c]
    if mand==[0] and 0 not in cset: pass
    INF=1e18; cost=[INF]*(M+1); prev=[None]*(M+1); cost[0]=0; tol=tol if N*st>30 else min(tol,.35)
    from functools import lru_cache
    for i in range(M):
        if cost[i]>=INF: continue
        ci=cand[i]
        for j in range(i+1,M+1):
            cj=cand[j]; Q=S[np.arange(ci,cj+1)%N]
            if len(Q)>3:
                ld=linedev(Q); C,me,rm=(None,9,9)
                L=(cj-ci)*st
                e_line=ld
                res=fitseg(Q,tout[ci],tin[cj],3); C=res[0]
                me,rm=res[1],res[2]
                isline=ld<ltol and L>6
                if isline: c=.95+(ld/tol)**2*1.0; seg=('l',ci,cj)
                elif me<tol: c=1+(rm/tol)**2*1.2+(.0 if L>3 or N*st<30 else 1.5)+(.35 if len(Q)>3 and infl(C) else 0); seg=('c',ci,cj)
                else: seg=None
                if seg and cost[i]+c<cost[j]: cost[j]=cost[i]+c;prev[j]=(i,seg)
                if me>tol*6 and ld>tol*6 and L>6: break
            if cj%N in ms or cj-N in ms: 
                if len(Q)<=3 and cost[i]+3<cost[j]: cost[j]=cost[i]+3;prev[j]=(i,('l',ci,cj))
                break
    j=M; segs=[]
    if cost[M]>=INF: raise RuntimeError('fit failed')
    while j>0: i,s=prev[j]; segs.append(s); j=i
    segs=segs[::-1]
    # final: line directions propagate into neighbouring curves at smooth nodes
    n=len(segs); out=[]
    ldir={}
    for k,(ty,a,b) in enumerate(segs):
        if ty=='l': v=S[b%N]-S[a%N]; ldir[k]=v/np.hypot(*v)
    for k,(ty,a,b) in enumerate(segs):
        if ty=='l': out.append(['l',S[a%N]*px,S[b%N]*px]); continue
        t0,t1=tout[a],tin[b]
        kp,kn=(k-1)%n,(k+1)%n
        if kp in ldir and a%N not in cset: t0=ldir[kp]
        if kn in ldir and b%N not in cset: t1=-ldir[kn]
        C,me,rm=fitseg(S[np.arange(a,b+1)%N],t0,t1,12); out.append(['c']+[c*px for c in C])
    return out,[a%N in cset for ty,a,b in segs],dict(len=N*st)
def flat(segs,n=24):
    pts=[]
    for s in segs:
        if s[0]=='l': pts.append(np.array([s[1]]))
        else: pts.append(bez(np.array(s[1:]),np.linspace(0,1,n,endpoint=False)))
    return np.vstack(pts)
