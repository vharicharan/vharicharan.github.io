"""shapely geometry -> clean cubic contours (UFO points)."""
import sys,numpy as np;sys.path.insert(0,sys.path[0]+'/..')
from kit import *
sys.path.insert(0,HERE+'/..')
import nodes
from shapely.geometry.polygon import orient
SG=11.
def _seg(nd):
    out=[]
    for k,a in enumerate(nd):
        b=nd[(k+1)%len(nd)];out.append((a['p'],b['p']) if a['hout'] is None else (a['p'],a['hout'],b['hin'],b['p']))
    return out
def fitring(r):
    c=np.array(r.coords)[:-1]
    d=np.hypot(*(np.roll(c,-1,0)-c).T);L=d.sum()
    # exact corners of the polygon
    n=len(c);cum=np.r_[0,np.cumsum(d)]
    def at(s):
        s=s%L;i=np.searchsorted(cum,s,'right')-1;i=min(i,n-1);t=(s-cum[i])/max(d[i],1e-9);return c[i]*(1-t)+c[(i+1)%n]*t
    cor=[]
    for i in range(n):
        s=cum[i];v=[]
        a1,a2=at(s-9)-at(s-1.5 if d[i-1]>1.5 else s-1),at(s+9)-at(s+1)
        a1=-a1
        g=abs(np.degrees(np.arctan2(a1[0]*a2[1]-a1[1]*a2[0],a1@a2)))
        if g>26:cor.append((g,i))
    keep=[]
    for g,i in sorted(cor,reverse=True):
        if all(min(abs(cum[i]-cum[j]),L-abs(cum[i]-cum[j]))>13 for j in keep):keep.append(i)
    keep.sort()
    st=SG/10;pts=[];idx=[]
    if keep:
        for a,b in zip(keep,keep[1:]+keep[:1]):
            m=cum[b]-cum[a];m=m if m>0 else m+L;k=max(2,int(round(m/st)));idx.append(len(pts));pts+=[at(cum[a]+m*q/k) for q in range(k)]
    else:
        k=int(L/st);pts=[at(L*q/k) for q in range(k)]
    P=np.array(pts)
    return _seg(nodes.draft(P,SG,idx,tol=.26))
def fit(geom,smooth=True):
    if smooth:geom=geom.buffer(3.5,join_style=2,mitre_limit=3).buffer(-7,join_style=2,mitre_limit=3).buffer(3.5,join_style=2,mitre_limit=3)
    gs=geom.geoms if hasattr(geom,'geoms') else [geom];out=[]
    for g in gs:
        if g.area<250:continue
        g=orient(g,1.0);out.append(fitring(g.exterior))
        for h in g.interiors:
            if Polygon(h).area>300:out.append(fitring(h))
    return out
def extrema(Sg):
    from fontTools.misc.bezierTools import splitCubicAtT
    out=[]
    for s in Sg:
        if len(s)==2:out.append(s);continue
        P=np.array(s);ts=set()
        for ax in(0,1):
            a=P[:,ax];c=[-a[0]+3*a[1]-3*a[2]+a[3],3*a[0]-6*a[1]+3*a[2],-3*a[0]+3*a[1],a[0]];lo,hi=min(a[0],a[3]),max(a[0],a[3])
            for r in np.roots(np.polyder(np.array(c)+[0,0,1e-12,0])):
                if abs(r.imag)<1e-9 and .04<r.real<.96:
                    v=np.polyval(c,r.real)
                    if v>hi+1.5 or v<lo-1.5:ts.add(float(r.real))
        ts=sorted(ts);ts=[t for k,t in enumerate(ts) if k==0 or t-ts[k-1]>.05]
        out+=[tuple(np.array(q) for q in z) for z in splitCubicAtT(*[tuple(map(float,q)) for q in s],*ts)] if ts else [s]
    return out
def draw(glyph,geom,dx=0):
    pen=glyph.getPen()
    for Sg in fit(geom):
        q=[tuple((int(round(p[0]+dx)),int(round(p[1]))) for p in s) for s in extrema(Sg)]
        q=[s for s in q if s[0]!=s[-1]]
        if len(q)<2:continue
        pen.moveTo(q[0][0])
        for k,s in enumerate(q):
            if len(s)==2:
                if k<len(q)-1:pen.lineTo(s[1])
            else:pen.curveTo(*s[1:])
        pen.closePath()
    for c in glyph:
        P=c.points;m=len(P)
        for k,p in enumerate(P):
            if p.segmentType!='curve':continue
            a,b=P[k-1],P[(k+1)%m]
            if b.segmentType is None:
                v=np.array([p.x-a.x,p.y-a.y],float);w=np.array([b.x-p.x,b.y-p.y],float)
                if np.hypot(*v)>3 and np.hypot(*w)>3 and v@w/np.hypot(*v)/np.hypot(*w)>.995:p.smooth=True
