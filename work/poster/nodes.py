"""Contours -> clean node/segment first draft. Segment model:
contour = list of nodes dict(p=(x,y), c=bool corner, hin=(x,y)|None, hout=(x,y)|None) in source px (pixel i spans [i,i+1])."""
import numpy as np, cv2
from mask import *
from skimage import measure
SIG={'hi':2.17,'lo':0.80,'loT':0.87}
UPS=8
_c={}
def contours(n,sm=.45,minlen=6):
    if n in _c: return _c[n]
    u,o,_=field(n,UPS,sm*SIG[n]); u=u.astype(np.float64)
    out=[]
    for c in measure.find_contours(u,.5):
        if np.hypot(*(c[0]-c[-1]))>1e-6: continue
        c=(c[:-1,::-1]+.5)/UPS
        L=np.hypot(*(np.roll(c,-1,0)-c).T).sum()
        if L<minlen*SIG[n]*.8: continue
        out.append(resample(c,SIG[n]/10))
    _c[n]=out; return out
def resample(c,st):
    d=np.hypot(*(np.roll(c,-1,0)-c).T); s=np.r_[0,np.cumsum(d)]; N=int(s[-1]/st); t=np.arange(N)*s[-1]/N
    e=np.vstack([c,c[:1]]); return np.c_[np.interp(t,s,e[:,0]),np.interp(t,s,e[:,1])]
def corners(c,sig,th=48,a=.7,b=2.4):
    st=sig/10; A=int(a*10);B=int(b*10);n=len(c)
    f=lambda k:np.roll(c,-k,0)
    v1=f(-A)-f(-B);v2=f(B)-f(A)
    ang=np.degrees(np.arctan2(v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0],(v1*v2).sum(1)))
    w=int(1.6*10);idx=[]
    for i in np.argsort(-abs(ang)):
        if abs(ang[i])<th: break
        if all(min((i-j)%n,(j-i)%n)>w for j in idx): idx.append(i)
    return sorted(idx),ang
def bez(P,t):
    t=np.asarray(t)[:,None];return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def fit1(Q,t0,t1,it=12):
    """LSQ cubic with fixed end tangents (unit, pointing into the curve); returns P, maxerr."""
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; L=d[-1]; u=d/L
    p0,p3=Q[0],Q[-1]
    for k in range(it):
        b0,b1,b2,b3=(1-u)**3,3*(1-u)**2*u,3*(1-u)*u*u,u**3
        R=Q-(b0+b1)[:,None]*p0-(b2+b3)[:,None]*p3
        A=np.c_[np.r_[b1*t0[0],b1*t0[1]],np.r_[b2*t1[0],b2*t1[1]]]
        reg=np.eye(2)*L*.0+0; h=np.linalg.lstsq(np.vstack([A,.05*np.eye(2)]),np.r_[R[:,0],R[:,1],.05*L/3,.05*L/3],rcond=None)[0]
        h=np.clip(h,L*.08,L*.75)
        P=np.array([p0,p0+t0*h[0],p3+t1*h[1],p3])
        B=bez(P,u); T=np.linspace(0,1,200);BB=bez(P,T)
        j=((Q[:,None]-BB[None])**2).sum(2).argmin(1);u=np.maximum.accumulate(T[j]);u[0]=0;u[-1]=1
    e=np.hypot(*(Q-bez(P,u)).T);return P,e.max(),int(e.argmax())
def tangent(c,i,w,side=0):
    n=len(c)
    a=c[(i-(w if side<=0 else 0))%n];b=c[(i+(w if side>=0 else 0))%n];v=b-a;return v/np.hypot(*v)
def E_():pass
def draft(c,sig,cor,extra=(),tol=.35,snap=12):
    """cor: corner indices; returns node list."""
    n=len(c); T=tol*sig; W=8
    if not len(cor):
        i=int(c[:,1].argmin()); breaks=[(i,False)]
    else: breaks=[(i,True) for i in cor]
    nodes={i:dict(p=c[i].copy(),c=k,hin=None,hout=None,t=None) for i,k in breaks}
    def smooth_t(i):
        t=tangent(c,i,W);a=np.degrees(np.arctan2(t[1],t[0]))
        r=round(a/90)*90
        if abs(a-r)<snap: a=r
        return np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
    for i in nodes:
        if not nodes[i]['c']: nodes[i]['t']=smooth_t(i)
    def rec(i,j,depth=0):
        m=(j-i)%n or n; ks=np.arange(i,i+m+1)%n; Q=c[ks]
        ch=Q[-1]-Q[0];L=np.hypot(*ch)
        cor_i,cor_j=nodes[i]['c'],nodes[j]['c']
        cut_a=10 if cor_i else 0; cut_b=10 if cor_j else 0
        QQ=Q[cut_a:len(Q)-cut_b] if len(Q)>cut_a+cut_b+6 else Q
        if L>0 and cor_i and cor_j:
            # straight?
            v=QQ[-1]-QQ[0];l=np.hypot(*v)+1e-9; dev=abs((QQ-QQ[0])@np.array([-v[1],v[0]])/l)
            if dev.max()<.33*sig or len(Q)<34: return [(i,j,None)]
        ti=nodes[i]['t'] if not cor_i else tangent(c,(i+cut_a)%n,14,1)
        tj=-nodes[j]['t'] if not cor_j else -tangent(c,(j-cut_b)%n,14,-1)
        # interior extrema candidates
        if m>40:
            d=np.gradient(Q,axis=0); d=np.c_[np.convolve(d[:,0],np.ones(9)/9,'same'),np.convolve(d[:,1],np.ones(9)/9,'same')]
            cand=[]
            for ax in (0,1):
                z=np.where(d[14:-14,ax]*d[15:-13,ax]<0)[0]+14
                for k in z:
                    # significance: how far curve departs from extremum on both sides
                    s1=abs(Q[max(0,k-60):k,ax]-Q[k,ax]).max(); s2=abs(Q[k:k+60,ax]-Q[k,ax]).max()
                    same=np.sign((Q[max(0,k-30),ax]-Q[k,ax]))==np.sign(Q[min(len(Q)-1,k+30),ax]-Q[k,ax])
                    if same and min(s1,s2)>.45*sig: cand.append((min(s1,s2),k))
            if cand and depth<8:
                k=max(cand)[1]; kk=(i+k)%n
                nodes[kk]=dict(p=c[kk].copy(),c=False,hin=None,hout=None,t=smooth_t(kk)); 
                return rec(i,kk,depth+1)+rec(kk,j,depth+1)
        P,e,k=fit1(Q[::max(1,len(Q)//120)],ti,tj)
        lim=T*(1.6 if (cor_i or cor_j) else 1)
        if e>lim and m>44 and depth<9:
            k=m//2; kk=(i+k)%n
            nodes[kk]=dict(p=c[kk].copy(),c=False,hin=None,hout=None,t=smooth_t(kk))
            return rec(i,kk,depth+1)+rec(kk,j,depth+1)
        return [(i,j,P)]
    segs=[];ids=[b[0] for b in breaks]
    for a,b in zip(ids,ids[1:]+ids[:1]): segs+=rec(a,b)
    out=[]
    for (i,j,P) in segs:
        if P is not None: nodes[i]['hout']=P[1]; nodes[j]['hin']=P[2]
        out.append(nodes[i])
    return out
def flat(nd,N=12):
    pts=[]
    for a,b in zip(nd,nd[1:]+nd[:1]):
        if a['hout'] is None: pts.append(a['p'][None])
        else: pts.append(bez(np.array([a['p'],a['hout'],b['hin'],b['p']]),np.arange(N)/N))
    return np.vstack(pts)
def draw(n,contset,x0,x1,y0,y1,z,path,label=True):
    im,_=load(n); a=im[y0:y1,x0:x1]
    a=cv2.resize(a.clip(0,255).astype(np.uint8),None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    f=lambda p:tuple(int(round(v)) for v in ((p[0]-x0)*z,(p[1]-y0)*z))
    for ci,nd in contset:
        cv2.polylines(a,[np.array([f(p) for p in flat(nd)])],True,(0,0,255),1,cv2.LINE_AA)
        for k,q in enumerate(nd):
            for h in ('hin','hout'):
                if q[h] is not None: cv2.line(a,f(q['p']),f(q[h]),(255,200,0),1,cv2.LINE_AA)
            (cv2.rectangle(a,(f(q['p'])[0]-3,f(q['p'])[1]-3),(f(q['p'])[0]+3,f(q['p'])[1]+3),(0,255,0),-1) if q['c'] else cv2.circle(a,f(q['p']),3,(255,0,255),-1))
            if label: cv2.putText(a,f'{ci}.{k}',(f(q['p'])[0]+4,f(q['p'])[1]-4),0,.42,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite(path,a)
if __name__=='__main__':
    for n,z,k in (('hi',6,4),('lo',14,4)):
        cs=contours(n); S=[]
        for ci,c in enumerate(cs):
            if n=='hi' and c[:,1].max()<7: continue
            if n=='lo' and (c[:,1].max()<15 or c[:,1].min()>84): continue
            cor,_=corners(c,SIG[n]); S.append((ci,draft(c,SIG[n],cor)))
        im,_=load(n);H,W=im.shape[:2]
        print(n,[(ci,len(nd)) for ci,nd in S])
        for i in range(k): draw(n,S,i*W//k,min(W,(i+1)*W//k+8),0,H,z,f'n_{n}_{i}.png')
