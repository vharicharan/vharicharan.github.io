"""Stroke kit: Hobby splines through few centre-line points -> soft monoline ink -> clean cubic outline."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import find_contours
RV,RH=50.,52.5          # measured half widths: vertical stems 100, horizontals 105 (v/h 0.95)
SOFT=15.                # ink softness at joins/terminals (gaussian sigma, units)
def hobby(P,d0=None,d1=None):
    """control points of a Hobby spline through P; d0,d1 = end directions (radians) or None (curl 1)"""
    P=np.array(P,float); n=len(P)-1; z=P[:,0]+1j*P[:,1]; D=np.diff(z); d=np.abs(D); a=np.angle(D)
    psi=np.zeros(n+1)
    for k in range(1,n): psi[k]=np.angle(D[k]/D[k-1])
    A=np.zeros((n+1,n+1)); b=np.zeros(n+1)
    if d0 is None: A[0,0]=1;A[0,1]=1;b[0]=-psi[1] if n>0 else 0
    else: A[0,0]=1; b[0]=np.angle(np.exp(1j*(d0-a[0])))
    for k in range(1,n):
        A[k,k-1]=1/d[k-1];A[k,k]=2/d[k-1]+2/d[k];A[k,k+1]=1/d[k];b[k]=-(2*psi[k]/d[k-1]+psi[k+1]/d[k])
    if d1 is None: A[n,n-1]=1;A[n,n]=1;b[n]=0
    else: A[n,n]=1;b[n]=np.angle(np.exp(1j*(d1-a[n-1])))
    th=np.linalg.solve(A,b); phi=np.array([-psi[k]-th[k] for k in range(n+1)])
    out=[]
    for k in range(n):
        t,f=th[k],phi[k+1]; al=np.sqrt(2)*(np.sin(t)-np.sin(f)/16)*(np.sin(f)-np.sin(t)/16)*(np.cos(t)-np.cos(f))
        c=(3-np.sqrt(5))/2; r=(2+al)/(1+(1-c)*np.cos(t)+c*np.cos(f))/3; s=(2-al)/(1+(1-c)*np.cos(f)+c*np.cos(t))/3
        r=min(max(r,.2),1.0);s=min(max(s,.2),1.0)
        out.append((z[k],z[k]+D[k]*r*np.exp(1j*t),z[k+1]-D[k]*s*np.exp(-1j*f),z[k+1]))
    return out
def sample(st,step=4.):
    """st: list of (x,y[,dir_deg]) and '-' (straight line to next point; neighbours leave tangentially)"""
    pts=[p for p in st if p!='-']; line=[]; i=-1
    for p in st:
        if p=='-': line.append(i)
        else: i+=1
    n=len(pts); ln=set(line); P=[np.array(p[:2],float) for p in pts]; out=[]
    ang=lambda v: np.arctan2(v[1],v[0])
    k=0
    while k<n-1:
        if k in ln:
            L=np.hypot(*(P[k+1]-P[k])); m=max(int(L/step),1); out.append(P[k]+(P[k+1]-P[k])*np.linspace(0,1,m+1)[:,None]); k+=1; continue
        j=k+1
        while j<n-1 and j not in ln and len(pts[j])<3: j+=1
        d0=np.radians(pts[k][2]) if len(pts[k])>2 else (ang(P[k]-P[k-1]) if k-1 in ln else None)
        d1=np.radians(pts[j][2]) if len(pts[j])>2 else (ang(P[j+1]-P[j]) if j in ln else None)
        for c in hobby(P[k:j+1],d0,d1):
            L=abs(c[1]-c[0])+abs(c[2]-c[1])+abs(c[3]-c[2]); m=max(int(L/step),2); t=np.linspace(0,1,m+1)
            q=(1-t)**3*c[0]+3*t*(1-t)**2*c[1]+3*t*t*(1-t)*c[2]+t**3*c[3]; out.append(np.c_[q.real,q.imag])
        k=j
    if n==1: out=[np.array([P[0]])]
    return np.vstack(out)
G=4.
def ink(strokes,w=1.,dots=()):
    """coverage raster of strokes; a stroke may be (list, weight); dots (x,y,r)"""
    S=[];R=[]
    for s in strokes:
        ww=w
        if isinstance(s,tuple): s,ww=s
        q=sample(s); t=np.gradient(q,axis=0) if len(q)>1 else np.array([[1.,0.]]); c=np.abs(t[:,0])/(np.hypot(*t.T)+1e-9)
        S.append(q);R.append((RV+(RH-RV)*c)*ww)
    for x,y,r in dots: S.append(np.array([[x,y]],float));R.append(np.array([float(r)]))
    S=np.vstack(S);R=np.concatenate(R); x0,y0=S.min(0)-R.max()-60; x1,y1=S.max(0)+R.max()+60
    W,Hh=int((x1-x0)/G)+1,int((y1-y0)/G)+1; X,Y=np.meshgrid(x0+np.arange(W)*G,y0+np.arange(Hh)*G); Q=np.c_[X.ravel(),Y.ravel()]
    D=np.full(len(Q),1e9); q5=np.round(R*2)/2
    for r in np.unique(q5):
        d,_=cKDTree(S[q5==r]).query(Q,distance_upper_bound=200); D=np.minimum(D,d-r)
    D=D.reshape(Hh,W); a=np.clip(.5-D/(2*G),0,1); return gaussian_filter(a,SOFT/G),x0,y0
def outline(strokes,w=1.,dots=(),tol=2.0):
    from fit import fit
    a,x0,y0=ink(strokes,w,dots); out=[]
    for c in find_contours(np.pad(a,1),.5):
        P=np.c_[x0+(c[:,1]-1)*G,y0+(c[:,0]-1)*G]; A=.5*np.sum(P[:-1,0]*P[1:,1]-P[1:,0]*P[:-1,1])
        if abs(A)<350: continue
        out.append((P,A))
    big=max(out,key=lambda t:abs(t[1]))[1]; res=[]
    for P,A in out:
        hole=np.sign(A)!=np.sign(big); segs,cor,_=fit(P,16.3,tol=tol/16.3,sm=.35,ltol=.06,prom=.25,tw=.5,cang=200,hole=hole)
        res.append((hole,segs))
    return res
