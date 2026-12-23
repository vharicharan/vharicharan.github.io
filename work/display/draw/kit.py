"""Construction kit for Sathiyam Display (line-01 model). Units: font units, y up."""
import os,sys,numpy as np
from shapely.geometry import Polygon,MultiPolygon,box,Point
from shapely.ops import unary_union
from shapely import affinity
import ufoLib2
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.abspath(HERE+'/../../..')
P1=HERE+'/phase1.ufo'   # frozen accepted traces
_u=ufoLib2.Font.open(P1)
def bez(P,n=14):
    P=np.asarray(P,float);t=np.arange(n)[:,None]/n
    return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def contour_pts(c,n=14):
    from fontTools.pens.recordingPen import RecordingPen
    r=RecordingPen();c.draw(r);out=[];cur=st=None
    for op,a in r.value:
        if op=='moveTo':cur=st=a[0]
        elif op=='lineTo':out.append(np.array([cur],float));cur=a[0]
        elif op=='curveTo':out.append(bez((cur,)+tuple(a),n));cur=a[-1]
    if cur!=st:out.append(np.array([cur],float))
    return np.vstack(out)
def evenodd(polys):
    r=Polygon()
    for p in polys:r=r.symmetric_difference(Polygon(p).buffer(0))
    return r
def T(name,font=None):
    """traced glyph as shapely geometry"""
    return evenodd([contour_pts(c) for c in (font or _u)[name]])
# ---------------------------------------------------------------- strokes
def hobby(z,closed=False,curl=1.0):
    z=np.array(z,float);n=len(z);zc=z[:,0]+1j*z[:,1]
    if n==2:
        d=(zc[1]-zc[0])/3;return [(zc[0],zc[0]+d,zc[1]-d,zc[1])]
    m=n if closed else n-1
    d=np.array([abs(zc[(k+1)%n]-zc[k]) for k in range(m)]);dz=np.array([zc[(k+1)%n]-zc[k] for k in range(m)])
    psi=np.zeros(n)
    rng=range(n) if closed else range(1,n-1)
    for k in rng:psi[k]=np.angle(dz[k%m]/dz[k-1])
    A=np.zeros((n,n));b=np.zeros(n)
    for k in rng:
        dp,dn=d[k-1],d[k%m];kn=(k+1)%n
        A[k,k-1]+=1/dp;A[k,k]+=2/dp+2/dn;A[k,kn]+=1/dn
        b[k]=-2*psi[k]/dp-psi[kn]/dn
    if not closed:
        A[0,0]=A[0,1]=1;b[0]=-psi[1];A[-1,-1]=A[-1,-2]=1;b[-1]=0
    th=np.linalg.solve(A,b);out=[]
    rho=lambda a,b:(2+2**.5*(np.sin(a)-np.sin(b)/16)*(np.sin(b)-np.sin(a)/16)*(np.cos(a)-np.cos(b)))/(1+.5*(5**.5-1)*np.cos(a)+.5*(3-5**.5)*np.cos(b))/3
    for k in range(m):
        kn=(k+1)%n;t=th[k];ph=-psi[kn]-th[kn]
        out.append((zc[k],zc[k]+dz[k]*np.exp(1j*t)*rho(t,ph),zc[kn]-dz[k]*np.exp(-1j*ph)*rho(ph,t),zc[kn]))
    return out
def S(pts,a=None,b=None,closed=False,ca=None,cb=None):
    """Variable-width stroke. pts (x,y,width). a/b end style: None flat, 'w' wedge flare, 'r' round, 'p' point.
    ca/cb: absolute direction (deg) of the cut edge at the start / end."""
    from scipy.interpolate import PchipInterpolator
    P=np.array(pts,float);P[:,2]=np.interp(P[:,2],[0,50,70,95,115,130,146,260],[0,45,59,79,104,123,136,246]);B=hobby(P[:,:2],closed);N=22;t=np.arange(N)/N
    C=[];K=[]
    for k,(p,q,r,s) in enumerate(B):
        C.append((1-t)**3*p+3*(1-t)**2*t*q+3*(1-t)*t*t*r+t**3*s);K.append(k+t)
    if not closed:C.append(np.array([B[-1][3]]));K.append(np.array([len(B)]))
    C=np.concatenate(C);K=np.concatenate(K)
    L=np.r_[0,np.cumsum(abs(np.diff(C)))]
    ks=np.arange(len(P)+(1 if closed else 0));wk=np.r_[P[:,2],P[0,2]] if closed else P[:,2]
    lk=np.interp(ks,np.r_[K,ks[-1]] if closed else K,np.r_[L,L[-1]+abs(C[0]-C[-1])] if closed else L)
    if closed:
        LL=lk[-1];w=PchipInterpolator(np.r_[lk[:-1]-LL,lk,lk[1:]+LL],np.r_[wk[:-1],wk,wk[1:]])(L)
    else:w=PchipInterpolator(lk,wk)(L)
    if closed:d=np.roll(C,-1)-np.roll(C,1)
    else:d=np.gradient(C)
    d=d/abs(d);h=w/2
    if not closed:
        F=62.
        for e,s in((a,L),(b,L[-1]-L)):
            if e=='w':h=h*(1+.30*np.clip(1-s/F,0,1)**2)
            if e=='p':h=h*np.clip(s/90,0.12,1)**.8
            if e=='r':h=h*np.sqrt(np.clip(1-(1-np.clip(s/(wk[0 if e is a else -1]/2),0,1))**2,0.02,1))
    lft=C+1j*d*h;rgt=C-1j*d*h
    if not closed:
        # cut angles: slide end points along the stroke
        def cut(i,ang,sgn):
            u=np.exp(1j*np.radians(ang));n=1j*d[i]
            cr=(np.conj(n)*u).real
            if abs(cr)<.3:return 0
            return ((np.conj(d[i])*u).real/cr)*h[i]
        R=L[-1]-L;e0=0 if ca is None else cut(0,ca,1);e1=0 if cb is None else cut(-1,cb,1)
        ml=np.ones(len(L),bool);mr=ml.copy();hl=[];hr=[];tl=[];tr=[]
        if ca is not None:
            ml&=L>max(0,e0)+3;mr&=L>max(0,-e0)+3;hl=[lft[0]+d[0]*e0];hr=[rgt[0]-d[0]*e0]
        if cb is not None:
            ml&=R>max(0,-e1)+3;mr&=R>max(0,e1)+3;tl=[lft[-1]+d[-1]*e1];tr=[rgt[-1]-d[-1]*e1]
        lft=np.r_[hl,lft[ml],tl];rgt=np.r_[hr,rgt[mr],tr]
        def mid(i,j,s): # slightly concave end like the traced terminals
            return np.array([]) 
        pts=np.r_[lft,rgt[::-1]]
        return clean(Polygon(np.c_[pts.real,pts.imag]))
    a_,b_=Polygon(np.c_[lft.real,lft.imag]).buffer(0),Polygon(np.c_[rgt.real,rgt.imag]).buffer(0)
    return a_.symmetric_difference(b_)
def clean(p):
    if p.is_valid:return p
    # union of quads along the stroke (robust for self overlapping strokes)
    c=np.array(p.exterior.coords)[:-1];n=len(c);q=[]
    i,j=0,n-1
    while i<j-1:
        for t in((c[i],c[i+1],c[j]),(c[i+1],c[j-1],c[j])):
            g=Polygon(t)
            if g.area>1e-6:q.append(g.buffer(.05))
        i+=1;j-=1
    return unary_union(q)
def Q(*cmds):
    """closed bezier polygon: first item point, then 2-tuples (line) or 3 point tuples (curve)"""
    out=[];cur=cmds[0]
    for c in cmds[1:]+(cmds[0],):
        if isinstance(c[0],(tuple,list)):out.append(bez([cur,*c]));cur=c[-1]
        else:out.append(np.array([cur],float));cur=c
    return Polygon(np.vstack(out)).buffer(0)
def U(*g):return unary_union([x for x in g if x is not None])
def mv(g,dx=0,dy=0):return affinity.translate(g,dx,dy)
def sc(g,x=1,y=1,o=(0,0)):return affinity.scale(g,x,y,origin=o)
def clip(g,x0=-9e3,y0=-9e3,x1=9e3,y1=9e3):return g.intersection(box(x0,y0,x1,y1))
def cutpoly(g,pts):return g.difference(Polygon(pts))
# ---------------------------------------------------------------- kit parts modelled on ya / ma / ta
def stem(x,w=146,foot='free',top=604,rise=20,y0=0,fl=1.0):
    """main stem with the concave wedge top of ya / ma. x = left edge at the waist.
    foot: 'free' wedge foot; 'bar' = right end of a bottom bar (corner tip right); 'barL' = left end of the bar;
    or a number: straight down to that y."""
    x+=w*.025;w*=.95;k=w/146.
    l,r=x,x+w
    TL=(l-46*k*fl,top);TR=(r+76*k*fl,top+rise)
    topc=((l+30*k,top-18),(r-20*k,top-4),TR)
    if foot=='free':
        BL,BR=(l-34*k,y0-16),(r+24*k,y0-22)
        rt=((r+22*k,top-78),(r,top-210),(r-1,250));rb=((r-1,150),(r+3,y0+52),BR);bt=((r-20*k,y0+6),(l+20*k,y0+8),BL);lb=((l-6*k,y0+50),(l,120),(l,260))
    elif foot=='bar':
        BL,BR=(l,y0+12),(r+15,y0-26)
        rt=((r+20*k,top-88),(r-1,top-227),(r-1,209));rb=((r-1,110),(r+6,y0+21),BR);bt=((r-60,y0-8),(l+30,y0+10),BL);lb=(l,y0+100),(l,180),(l,260)
    elif foot=='barL':
        BL,BR=(l-47,y0-8),(r,y0+30)
        rt=((r+20*k,top-60),(r-5,top-190),(r-5,265));rb=((r-5,205),(r-3,150),BR);bt=((r-60,y0+30),(l+20,y0-4),BL);lb=((l-28,y0+40),(l,125),(l,228))
    else:
        BL,BR=(l+2,foot),(r-2,foot)
        rt=((r+22*k,top-78),(r,top-210),(r-1,250));rb=((r-1,(250+foot)/2),(r-2,foot+30),BR);bt=((r-20,foot),(l+20,foot),BL);lb=((l+2,foot+30),(l,(260+foot)/2),(l,260))
    lt=((l,top-170),(l-8,top-90),TL)
    return Q(TL,topc,rt,rb,bt,lb,lt)
def leg(x,w=142,y1=590,y0=0,fl=1.0):
    """stem hanging under a head stroke, free wedge foot (foot of ma / ya)"""
    x+=w*.025;w*=.95;k=w/146.;l,r=x,x+w
    return Q((l-2,y1),(r+4,y1),((r-1,450),(r-3,360),(r-2,250)),((r-1,150),(r+5,y0+54),(r+28*k*fl,y0-20)),((r-24*k,y0+8),(l+24*k,y0+9),(l-36*k*fl,y0-12)),((l-6*k,y0+52),(l+1,140),(l,260)))
def head(x0,x1,y0=603,slope=8.5,th=94,te=126,left=True):
    """head stroke of ta/ca: square start, slight upward bow, near vertical flared cut on the right"""
    L=x1-x0;h=L*np.tan(np.radians(slope));y1=y0+h
    return Q((x0,y0-th-6),(x0+2,y0),((x0+.35*L,y0+.24*h),(x0+.72*L,y0+.62*h),(x1,y1)),(x1-17,y1-te-10),((x1-60,y1-te-4),(x0+.72*L,y0+.55*h-th-4),(x0+.5*L,y0+.36*h-th)),((x0+.3*L,y0+.2*h-th),(x0+.15*L,y0+.08*h-th),(x0,y0-th-6)))
def hy(x,x0,x1,y0=603,slope=8.5):
    L=x1-x0;return y0+L*np.tan(np.radians(slope))*np.interp((x-x0)/L,[0,.35,.72,1],[0,.27,.63,1])
def bar(x0,x1,y0=16,y1=96,dip=6):
    return Q((x0,y0),((x0+.3*(x1-x0),y0+dip),(x0+.7*(x1-x0),y0+dip),(x1,y0-2)),(x1,y1-2),((x0+.7*(x1-x0),y1),(x0+.3*(x1-x0),y1+1),(x0,y1)))
# ---------------------------------------------------------------- traced parts
ca=T('ca-tamil')
core=cutpoly(ca,[(508,424),(509,337),(900,300),(900,475),(700,480)])      # loop + box + stem + head of ca
core_nohead=None
tt=T('ta_pulli-tamil');_h=clip(tt,y0=-400,y1=9e3)
parts=sorted(tt.geoms,key=lambda g:g.area)
tri_ta=parts[0];ta_long=parts[1]
mm=T('ma_pulli-tamil');parts=sorted(mm.geoms,key=lambda g:g.area)
tri=parts[0];ma=parts[1]
ya=T('ya-tamil');i_=T('i-tamil');thu=T('ta_usign-tamil');thi=T('ta_isign-tamil')
# i-sign arc of ti, cut where it leaves the head
_arc=clip(thi,y0=-10).intersection(Polygon([(560,622),(601,560),(640,560),(655,656),(700,690),(840,690),(850,-20),(940,-20),(960,560),(960,830),(560,830)]))
isign=max(_arc.geoms,key=lambda g:g.area) if _arc.geom_type=='MultiPolygon' else _arc
TRIC=356.   # x centre of the traced triangle
def pulli(cx,dy=0):return mv(tri,cx-TRIC,dy)
