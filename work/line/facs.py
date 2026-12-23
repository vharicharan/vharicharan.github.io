"""as-lettered outlines: contour of the fitted stroke model seen through the scan's blur at the scan's own
ink/background midpoint, fitted with few cubics.  No scan pixels are traced, so noise cannot enter."""
import json,numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import find_contours
import model as Mo
from glyphs import S,BASE,H
CAL=json.load(open(H+'/cal.json'));F2={f['inst']:f for f in json.load(open(H+'/fit_facs.json'))}
_B={f['inst']:f['box'] for f in json.load(open(H+'/fit_cal.json'))}
F2['L2.02']['quads'][0][5]-=.6   # keep the 1-px gap under the pulli of nga open, as in the scan
INK={1:76.74,2:78.92}
def poly(f,blur=True,ss=8,level=.5,extra=.25):
    b=_B[f['inst']];b=(b[0]-3,b[1]+3,b[2]-3,b[3]+3);X,Y=Mo.grid(*b,ss=ss)
    c=np.clip(.5-Mo.sdf(X,Y,f['strokes'],f['quads'],list(f['w']),0)*ss,0,1)
    if blur:
        s=np.hypot(CAL['s'],extra);a=CAL['a'];c=(1+a)*gaussian_filter(c,s*ss)-a*gaussian_filter(c,np.hypot(CAL['s2'],extra)*ss)
        t=(level*INK[f['line']]-f['b']*.5)/f['A']
    else: t=.5
    out=[]
    for p in find_contours(c,t):
        x=b[0]-.5+(p[:,1]+.5)/ss;y=b[2]-.5+(p[:,0]+.5)/ss
        q=np.c_[x*S,-(y-BASE[f['line']])*S][:-1]
        a=.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
        if abs(a)>600:out.append(q)
    return out
def bez(p,t): t=t[:,None];return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
def fit1(P,t0,t1):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u=d/d[-1];L=d[-1]
    for it in range(6):
        A0=(3*u*(1-u)**2)[:,None]*t0;A1=(3*u*u*(1-u))[:,None]*t1
        C=P-((1-u)**3+3*u*(1-u)**2)[:,None]*P[0]-(u**3+3*u*u*(1-u))[:,None]*P[-1]
        A=np.c_[A0.ravel(),A1.ravel()];s=np.linalg.lstsq(A,C.ravel(),rcond=None)[0];s=np.clip(s,L*.08,L*.6)
        b=[P[0],P[0]+t0*s[0],P[-1]+t1*s[1],P[-1]]
        tt=np.linspace(0,1,200);B=bez(b,tt);D=((P[:,None]-B[None])**2).sum(2);u=tt[D.argmin(1)];e=np.sqrt(D.min(1));u[0]=0;u[-1]=1
    return b,e
def fitc(P,tol=3.2):
    n=len(P);k=6
    T=np.roll(P,-k,0)-np.roll(P,k,0);T/=np.hypot(*T.T)[:,None]
    # breakpoints: extrema (tangent horizontal/vertical), else split at worst error
    ang=np.unwrap(np.arctan2(T[:,1],T[:,0]));kn=[]
    for i in range(n):
        for ax in(0,1):
            if T[i,ax]*T[(i+1)%n,ax]<0 or T[i,ax]==0: kn.append(i)
    kn=sorted(set(kn));K=[]
    d=lambda i,j:np.hypot(*(P[i]-P[j]))
    for i in kn:
        if not K or d(i,K[-1])>40:K.append(i)
    if len(K)>1 and d(K[0],K[-1])<=40:K.pop()
    if len(K)<2:K=[0,n//2]
    seg=[]
    def go(i,j,dep=0):
        idx=np.arange(i,j+1)%n;Q=P[idx]
        if len(Q)<8:seg.append(('l',tuple(Q[-1])));return
        c=Q[-1]-Q[0];L=np.hypot(*c);dev=abs((Q-Q[0])@np.array([-c[1],c[0]])/L)
        if dev.max()<1.6: seg.append(('l',tuple(Q[-1])));return
        b,e=fit1(Q,T[i%n],-T[j%n])
        if e.max()<tol or dep>6: seg.append(('c',*[tuple(x) for x in b[1:]]));return
        w=int(np.clip(e.argmax(),6,len(Q)-7)) if len(Q)>14 else len(Q)//2;go(i,i+w,dep+1);go(i+w,j,dep+1)
    for a,b in zip(K,K[1:]+[K[0]+n]):go(a,b)
    return [(s[0],*[(round(x),round(y)) for x,y in s[1:]]) for s in seg]
def outline(inst,**k):
    P=poly(F2[inst],**k);C=[fitc(p) for p in P]
    # orientation: solids one way, counters the other (find_contours guarantees this)
    return C
