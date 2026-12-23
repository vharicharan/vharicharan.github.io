import numpy as np
from scipy.ndimage import gaussian_filter
SS=4
def prims(strokes,wv,wh):
    """yield ('box',p,q,e0,e1,w) and ('arc',c,R,a0,a1,wA)"""
    out=[]
    WV=wv
    for si,s in enumerate(strokes):
        if isinstance(WV,(list,tuple,np.ndarray)): wv=wh=WV[si]
        closed=s[-1]=='Z'; P=[np.array(p[:2],float) for p in s if p!='Z']; R=[(p[2] if len(p)>2 else 0) for p in s if p!='Z']
        n=len(P); m=n if closed else n-1
        def wid(d):  # width by stroke direction
            c=abs(d[0])/(np.hypot(*d)+1e-9); return wh*c*c+wv*(1-c*c)
        ends={}
        for i in range(n):
            if not closed and i in(0,n-1): continue
            a,b,c=P[i-1],P[i],P[(i+1)%n]
            u=(a-b);lu=np.hypot(*u);u/=lu+1e-9; v=(c-b);lv=np.hypot(*v);v/=lv+1e-9
            cosang=np.clip(u@v,-1,1); th=np.arccos(cosang); 
            w=(wid(u)+wid(v))/2
            r=max(R[i],0)
            if r<0.3 or th>3.0:
                ends[(i,'in')]=(b,w/2*min(1/np.tan(th/2),1.5)); ends[(i,'out')]=(b,w/2*min(1/np.tan(th/2),1.5)); continue
            t=r/np.tan(th/2); tm=min(lu,lv)*0.98
            if (not closed and (i==1 or i==n-2)): tm=min(lu*(.98 if i==1 else .6),lv*(.98 if i==n-2 else .6))
            else: tm=min(lu,lv)*.55
            if t>tm: t=tm; r=t*np.tan(th/2)
            p0=b+u*t; p1=b+v*t; bis=(u+v); bis/=np.hypot(*bis); cc=b+bis*(r/np.sin(th/2))
            ends[(i,'in')]=(p0,0.05); ends[(i,'out')]=(p1,0.05)
            out.append(('arc',cc,r,p0,p1,wid(u),wid(v),b))
        for i in range(m):
            j=(i+1)%n
            p,e0=ends.get((i,'out'),(P[i],0)); q,e1=ends.get((j,'in'),(P[j],0))
            out.append(('box',p,q,e0,e1,wid(P[j]-P[i])))
    return out
def sdf(X,Y,strokes,quads,wv,wh):
    D=np.full(X.shape,1e3)
    for p in prims(strokes,wv,wh):
        if p[0]=='box':
            _,a,b,e0,e1,w=p; d=b-a; L=np.hypot(*d); 
            if L<1e-6: continue
            d=d/L; s=(X-a[0])*d[0]+(Y-a[1])*d[1]; t=(X-a[0])*-d[1]+(Y-a[1])*d[0]
            D=np.minimum(D,np.maximum(np.maximum(-e0-s,s-L-e1),np.abs(t)-w/2))
        else:
            _,c,r,p0,p1,w0,w1,b=p
            u=p0-c;v=p1-c; dx=X-c[0];dy=Y-c[1]; rho=np.hypot(dx,dy)
            cr=u[0]*v[1]-u[1]*v[0]; sg=np.sign(cr) or 1
            i0=sg*(u[0]*dy-u[1]*dx)/r; i1=sg*(dx*v[1]-dy*v[0])/r
            f=np.clip(i0/(i0+i1+1e-6),0,1); w=w0*(1-f)+w1*f
            D=np.minimum(D,np.maximum(np.maximum(-i0,-i1),np.abs(rho-r)-w/2))
    for q in quads:
        xl0,xr0,xl1,xr1,y0,y1=q; f=(Y-y0)/(y1-y0+1e-9)
        D=np.minimum(D,np.maximum(np.maximum(y0-Y,Y-y1),np.maximum(xl0+(xl1-xl0)*f-X,X-xr0-(xr1-xr0)*f)))
    return D
def grid(x0,x1,y0,y1,ss=SS):
    xs=x0-.5+(np.arange((x1-x0)*ss)+.5)/ss; ys=y0-.5+(np.arange((y1-y0)*ss)+.5)/ss
    return np.meshgrid(xs,ys)
def psf(c,s,a=0,s2=3.):
    g=gaussian_filter(c,s*SS,mode='nearest')
    if a: g=(1+a)*g-a*gaussian_filter(c,s2*SS,mode='nearest')
    H,W=c.shape
    return g.reshape(H//SS,SS,W//SS,SS).mean((1,3))
def render(box,strokes,quads,wv,wh,s,a=0,s2=3.):
    X,Y=grid(*box); return psf(np.clip(.5-sdf(X,Y,strokes,quads,wv,wh)*SS,0,1),s,a,s2)
