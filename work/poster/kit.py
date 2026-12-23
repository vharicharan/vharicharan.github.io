"""Poster construction kit: polygon booleans, variable-width chisel strokes, traced-part clipping, curve refit.

Shape = list of pyclipper int paths (font units * K), non-zero filled, outer CCW / holes CW.
"""
import math,os,numpy as np,pyclipper as pc,ufoLib2
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W))
K=256
# ---- booleans ------------------------------------------------------------
def _op(a,b,op):
    if not a:return list(b) if op==pc.CT_UNION else []
    c=pc.Pyclipper();c.AddPaths(a,pc.PT_SUBJECT,True)
    if b:c.AddPaths(b,pc.PT_CLIP,True)
    return c.Execute(op,pc.PFT_NONZERO,pc.PFT_NONZERO)
def U(*s):
    a=[p for x in s for p in x];return _op(a,None,pc.CT_UNION) if a else []
def D(a,b):return _op(a,b,pc.CT_DIFFERENCE)
def I(a,b):return _op(a,b,pc.CT_INTERSECTION)
def poly(*p):
    q=[(round(x*K),round(y*K)) for x,y in p]
    return [q if pc.Orientation(q) else q[::-1]]
def box(x0,y0,x1,y1):return poly((x0,y0),(x1,y0),(x1,y1),(x0,y1))
def T(s,dx=0,dy=0,sx=1,sy=1,rot=0,at=(0,0)):
    c,n=math.cos(math.radians(rot)),math.sin(math.radians(rot));o=[]
    for p in s:
        q=[]
        for x,y in p:
            x=(x/K-at[0])*sx;y=(y/K-at[1])*sy
            q.append((round((x*c-y*n+at[0]+dx)*K),round((x*n+y*c+at[1]+dy)*K)))
        o.append(q if sx*sy>0 else q[::-1])
    return o
def bb(s):
    a=np.array([v for p in s for v in p])/K;return a[:,0].min(),a[:,1].min(),a[:,0].max(),a[:,1].max()
def _dd(p,e=.7):
    """drop vertices closer than e units to the previous one (offsetting them makes spikes)"""
    o=[p[0]]
    for v in p[1:]:
        if math.hypot(v[0]-o[-1][0],v[1]-o[-1][1])>=e*K:o.append(v)
    while len(o)>1 and math.hypot(o[0][0]-o[-1][0],o[0][1]-o[-1][1])<e*K:o.pop()
    return o
def off(s,d,join=pc.JT_MITER):
    s=[q for q in map(_dd,s) if len(q)>2];c=pc.PyclipperOffset(6,.25*K);c.AddPaths(s,join,pc.ET_CLOSEDPOLYGON);return c.Execute(d*K)
# ---- Hobby spline ----------------------------------------------------------
def hobby(P,ten=1.,cyc=False,dirs=None):
    """control points through P; dirs: {index: angle deg}"""
    P=[complex(*p) for p in P];n=len(P);dirs=dirs or {};N=n if cyc else n-1
    d=[abs(P[(k+1)%n]-P[k]) for k in range(N)];a=1/ten
    ang=[np.angle(P[(k+1)%n]-P[k]) for k in range(N)]
    psi=[0]*n
    for k in range(n):
        if cyc or 0<k<n-1:psi[k]=(ang[k%N]-ang[k-1]+math.pi)%(2*math.pi)-math.pi
    A=np.zeros((n,n));b=np.zeros(n)
    for k in range(n):
        if k in dirs and (cyc or k<n-1):
            A[k,k]=1;b[k]=(math.radians(dirs[k])-ang[k]+math.pi)%(2*math.pi)-math.pi;continue
        if not cyc and k==0:
            A[0,0]=1;A[0,1]=1;b[0]=-psi[1];continue
        if not cyc and k==n-1:
            if k in dirs:   # phi_n given: theta_n = -phi_n with psi=0
                ph=(ang[k-1]-math.radians(dirs[k])+math.pi)%(2*math.pi)-math.pi
                A[k,k]=1;b[k]=-ph
            else:A[k,k]=1;A[k,k-1]=1;b[k]=0
            continue
        i=(k-1)%n;j=(k+1)%n;dl,dr=d[k-1],d[k%N]
        A[k,i]+=1/dl;A[k,k]+=2/dl+2/dr;A[k,j]+=1/dr
        b[k]=-2*psi[k]/dl-(psi[j]/dr if (cyc or j<n-1) else 0)
    th=np.linalg.lstsq(A,b,rcond=None)[0];out=[]
    def f(t,p):
        s2=math.sqrt(2);return max(.2,(2+s2*(math.sin(t)-math.sin(p)/16)*(math.sin(p)-math.sin(t)/16)*(math.cos(t)-math.cos(p)))/(3*(1+.5*(math.sqrt(5)-1)*math.cos(t)+.5*(3-math.sqrt(5))*math.cos(p))))
    for k in range(N):
        j=(k+1)%n;t=th[k];ph=-psi[j]-th[j]
        e=np.exp(1j*ang[k])
        out.append((P[k],P[k]+e*np.exp(1j*t)*d[k]*f(t,ph)*a,P[j]-e*np.exp(-1j*ph)*d[k]*f(ph,t)*a,P[j]))
    return out
# ---- strokes ---------------------------------------------------------------
def _ip(xs,ys,x):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs,ys)(x) if len(xs)>2 else np.interp(x,xs,ys)
TEN=1.22
def _smooth(nodes,ten,cyc):
    """-> pts complex (m,), widths, unit tangents"""
    P=[n[:2] for n in nodes];w=[n[2] for n in nodes]
    dirs={i:n[3] for i,n in enumerate(nodes) if len(n)>3 and not isinstance(n[3],str)}
    S=hobby(P,ten,cyc,dirs);Z=[];Tn=[];s=0;ks=[0];L=[]
    M=28;t=np.arange(M)/M
    for a,b,c,d in S:
        z=(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
        g=(1-t)**2*(b-a)+2*(1-t)*t*(c-b)+t*t*(d-c)
        if abs(g[0])<1e-9:g[0]=g[1]
        Z.append(z);Tn.append(g/abs(g))
    z=np.concatenate(Z+[np.array([S[-1][3]])]);g=S[-1][3]-S[-1][2];Tn=np.concatenate(Tn+[np.array([g/abs(g)])])
    l=np.r_[0,np.cumsum(abs(np.diff(z)))];kn=l[::M]
    if cyc:
        w=w+[w[0]];kn=np.r_[kn[0],kn[1:]]
        kk=np.r_[kn[:-1]-l[-1],kn[:-1],kn[:-1]+l[-1]];ww=np.r_[w[:-1],w[:-1],w[:-1]];wd=_ip(kk,ww,l)
    else:wd=_ip(kn,w,l)
    return z,wd,Tn
def _quads(L,Rr):
    q=[]
    for k in range(len(L)-1):
        a=[L[k],Rr[k],Rr[k+1],L[k+1]]
        for tri in((a[0],a[1],a[2]),(a[0],a[2],a[3])):
            p=[(round(v.real*K),round(v.imag*K)) for v in tri]
            if len(set(p))<3 or pc.Area(p)==0:continue
            q.append(p if pc.Orientation(p) else p[::-1])
    return pc.SimplifyPolygons(q,pc.PFT_NONZERO) if q else []
def S(*nodes,ten=None,cyc=False,a0=None,a1=None,sag0=0,sag1=0):
    """Stroke through nodes (x,y,width[,dir deg | 'c']). 'c' = mitred corner.
    a0/a1: absolute angle of the end cut (deg); sag0/sag1: hollow depth of the cut."""
    ten=ten or TEN;out=[]
    if cyc:
        z,w,t=_smooth(list(nodes),ten,True);n=t*1j;return U(_quads(z+n*w/2,z-n*w/2))
    runs=[[]]
    for k,n in enumerate(nodes):
        if len(n)>3 and n[3]=='c':
            runs[-1].append(n[:3]);runs.append([n[:3]])
        else:runs[-1].append(n)
    prev=None
    for r,run in enumerate(runs):
        z,w,t=_smooth(run,ten,False);n=t*1j;Lf=z+n*w/2;Rt=z-n*w/2
        def cut(i,ang,sgn):
            e=np.exp(1j*math.radians(ang))
            for A in(Lf,Rt):
                v=A[i]-z[i];tt=t[i]
                # A + s*tt on line z + u*e
                den=(tt.real*e.imag-tt.imag*e.real)
                if abs(den)<.55:return
                s=-(v.real*e.imag-v.imag*e.real)/den;s0=s*sgn
                A[i]=A[i]+s*tt
                if s0<0: # pulled inward: drop samples beyond
                    m=len(z);rng=range(1,m-1) if i==0 else range(m-2,0,-1)
                    for j in rng:
                        if ((A[j]-A[i])*np.conj(tt)).real*(-sgn)>0:break
                        A[j]=A[i]
        if r==0 and a0 is not None:cut(0,a0,-1)
        if r==len(runs)-1 and a1 is not None:cut(-1,a1,1)
        q=_quads(Lf,Rt)
        if r==0 and sag0:q=D(q,_lens(Lf[0],Rt[0],t[0],sag0))
        if r==len(runs)-1 and sag1:q=D(q,_lens(Lf[-1],Rt[-1],-t[-1],sag1))
        out+=q
        if prev:
            z0,w0,t0=prev;c=(t0.conjugate()*t[0]).imag
            if abs(c)>1e-3:
                sd=-1 if c>0 else 1
                p=z0+sd*1j*t0*w0/2;q2=z0+sd*1j*t[0]*w0/2
                den=(t0.real*t[0].imag-t0.imag*t[0].real);v=q2-p
                s=(v.real*t[0].imag-v.imag*t[0].real)/den;m=p+s*t0
                if abs(m-z0)>w0*1.6:m=z0+(m-z0)/abs(m-z0)*w0*1.6
                out+=poly(*[(x.real,x.imag) for x in(z0,p,m,q2)])
        prev=(z[-1],w[-1],t[-1])
    return U(out)
def _lens(a,b,t,sag):
    u=np.linspace(-.02,1.02,17);c=a+(b-a)*u+t*sag*4*np.maximum(0,u*(1-u))
    e=a+(b-a)*1.02-t*20;f=a-(b-a)*.02-t*20
    return poly(*[(z.real,z.imag) for z in[*c,e,f]])
def stem(x,y0=0,y1=600,w=90,top=140,bot=148,dx=0,sag=14,sag1=10,a0=2,a1=2,fl=235):
    """waisted vertical, flared both ends (concave), hollow foot. x = centre at the foot, x+dx at the head"""
    H=y1-y0;fl=min(fl,H*.48);xs=lambda y:x+dx*(y-y0)/H;N=[]
    for d,f in((0,1.),(.1,.72),(.28,.4),(.6,.12),(1,0)):N.append((xs(y0+d*fl),y0+d*fl,w+(bot-w)*f))
    for d,f in((1,0),(.6,.12),(.28,.4),(.1,.72),(0,1.)):N.append((xs(y1-d*fl),y1-d*fl,w+(top-w)*f))
    return S(*N,ten=1,a0=a0,a1=a1,sag0=sag,sag1=sag1)
def _q(*seg,n=14):
    """closed outline from bezier-ish list: points or (c1,c2,p)"""
    o=[];cur=None
    for s in seg:
        if isinstance(s[0],tuple):
            a=np.array(cur,float);b,c,d=[np.array(v,float) for v in s]
            for t in(np.arange(n)+1)/n:o.append(tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d))
            cur=s[2]
        else:o.append(s);cur=s
    return poly(*o)
def head(x0,x1,y=600,th=94,rise=56,drop=108,fl=190,l=1,lean=8):
    """flat head bar; left end cut leaning, right end flared (measured on aa-sign, ka, ta)"""
    fl=min(fl,(x1-x0)*.6)
    top=[(x0,y+8*l),((x0+40,y+2),(x0+80,y-3),((x0+x1)/2-20,y-3)),((x1-fl*.75,y-3),(x1-fl*.3,y+10),(x1,y+rise))]
    bot=[(x1-lean,y-drop),((x1-fl*.4,y-th-10),(x1-fl*.6,y-th-3),(x1-fl,y-th)),(x0+18*l,y-th)]
    return _q(*top,*bot)
def bar(x0,x1,y,w=84,f0=0,f1=0,a0=86,a1=84,dy=0):
    """horizontal; f0/f1 extra flare at the ends"""
    L=x1-x0;fl=min(120,L*.4)
    N=[(x0,y,w+f0),(x0+fl,y+dy*fl/L,w),(x1-fl,y+dy*(1-fl/L),w),(x1,y+dy,w+f1)]
    return S(*N,ten=1,a0=a0,a1=a1)
# ---- traced parts ----------------------------------------------------------
UF=ufoLib2.Font.open(W+'/traced.ufo')
def traced(n,_c={}):
    if n not in _c:
        import sys;sys.path.insert(0,W);from view import polys
        _c[n]=U([[(round(x*K),round(y*K)) for x,y in p] for p in polys(UF,UF[n],24)])
    return _c[n]
def clip(n,*p):return I(traced(n) if isinstance(n,str) else n,poly(*p))
# ---- hand irregularity -----------------------------------------------------
def warp(s,seed,amp=5):
    r=np.random.RandomState(seed%(2**31));o=[]
    C=[(r.uniform(.004,.016)*r.choice([-1,1]),r.uniform(.004,.016)*r.choice([-1,1]),r.uniform(0,6.28),r.uniform(0,6.28),r.uniform(.5,1)) for _ in range(6)]
    for p in s:
        a=np.array(p)/K;dx=0;dy=0
        for i,(u,v,f,g,m) in enumerate(C):
            q=np.sin(a[:,0]*u+a[:,1]*v+f)*m
            if i%2:dx=dx+q
            else:dy=dy+q
        a=a+np.c_[dx*amp/1.5,dy*amp/1.5*.8]
        o.append([tuple(v) for v in np.round(a*K).astype(np.int64).tolist()])
    return U(o)
# ---- polygon -> cubic contours --------------------------------------------
def _bz(P,t):t=t[:,None];return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def _fit(Q,ta,tb,err,out,depth=0):
    L=np.hypot(*(Q[-1]-Q[0]));n=len(Q)
    d=Q[-1]-Q[0]
    if n==2 or L<6 or (abs((Q[:,0]-Q[0,0])*d[1]-(Q[:,1]-Q[0,1])*d[0]).max()/max(L,1e-9)<.8):
        out.append((Q[0],Q[-1]));return
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=s/s[-1];best=None
    for it in range(14):
        b0,b1,b2,b3=(1-u)**3,3*(1-u)**2*u,3*(1-u)*u*u,u**3
        A=np.stack([ta*b1[:,None],tb*b2[:,None]],1);r=Q-(Q[0]*(b0+b1)[:,None]+Q[-1]*(b2+b3)[:,None])
        c=np.einsum('nik,njk->ij',A,A);x=np.einsum('nik,nk->i',A,r)
        try:al=np.linalg.solve(c,x)
        except np.linalg.LinAlgError:al=np.array([s[-1]/3]*2)
        if al[0]<.03*s[-1] or al[1]<.03*s[-1] or al.max()>1.6*s[-1]:al=np.array([s[-1]/3]*2)
        P=np.array([Q[0],Q[0]+ta*al[0],Q[-1]+tb*al[1],Q[-1]]);e=np.hypot(*(_bz(P,u)-Q).T);m=e.max()
        if best is None or m<best[0]:best=(m,P,int(e[1:-1].argmax())+1)
        d1=3*((1-u)**2)[:,None]*(P[1]-P[0])+6*((1-u)*u)[:,None]*(P[2]-P[1])+3*(u*u)[:,None]*(P[3]-P[2])
        d2=6*(1-u)[:,None]*(P[2]-2*P[1]+P[0])+6*u[:,None]*(P[3]-2*P[2]+P[1]);g=_bz(P,u)-Q
        den=(d1*d1).sum(1)+(g*d2).sum(1);u=np.clip(u-np.where(abs(den)>1e-9,(g*d1).sum(1)/den,0),0,1);u[0]=0;u[-1]=1
        if (np.diff(u)<0).any():break
    if best[0]<err or depth>7 or n<6:out.append(tuple(best[1]));return
    k=min(max(best[2],2),n-3);t=Q[min(n-1,k+2)]-Q[max(0,k-2)];t=t/np.hypot(*t)
    _fit(Q[:k+1],ta,-t,err,out,depth+1);_fit(Q[k:],t,tb,err,out,depth+1)
def dejog(a,L=46,net=26,pad=13):
    """remove steps left where a stroke meets a clipped part: a short run holding 2+ corners with no net turn"""
    for _ in range(40):
        n=len(a)
        if n<12:return a
        e=np.roll(a,-1,0)-a;l=np.hypot(*e.T);h=np.degrees(np.arctan2(e[:,1],e[:,0]));tn=(h-np.roll(h,1)+180)%360-180
        cor=[k for k in range(n) if abs(tn[k])>17];hit=None
        for k in cor:
            s=0;t=tn[k];j=k;best=None
            while s<L:
                s+=l[j];j=(j+1)%n
                if j==k or s>=L:break
                t+=tn[j]
                if abs(tn[j])>17 and abs(t)<net:best=j
            if best is not None:hit=(k,best);break
        if hit is None:return a
        i,j=hit;s=0;i0=i
        while s<pad:i0=(i0-1)%n;s+=l[i0]
        s=0;j0=j
        while s<pad:s+=l[j0];j0=(j0+1)%n
        m=(j0-i0)%n
        a=a[(j0+np.arange(n-m+1))%n] if m<n-6 else a
        if m>=n-6:return a
    return a
def contours(s,err=1.6,corner=17):
    """clean polygon -> list of segment lists (2 pts line, 4 pts cubic), with extrema nodes"""
    s=off(off(off(s,2.2),-4.4),2.2);s=U(s);res=[]
    for p in s:
        if abs(pc.Area(p))/K/K<160:continue
        a=np.array(p,float)/K
        # drop near-duplicate vertices
        for _ in range(4):
            d=np.hypot(*(np.roll(a,-1,0)-a).T);keep=np.ones(len(a),bool)
            for k in range(len(a)):
                if d[k]<1.2 and keep[k]:keep[(k+1)%len(a)]=False
            if keep.all():break
            a=a[keep]
        a=dejog(a)
        # turning over a short window
        n=len(a);e=np.roll(a,-1,0)-a;h=np.degrees(np.arctan2(e[:,1],e[:,0]))
        tn=(h-np.roll(h,1)+180)%360-180
        cor=[k for k in range(n) if abs(tn[k])>corner]
        # two sub-threshold turns close together = a corner too
        el=np.hypot(*e.T)
        for k in range(n):
            j=(k+1)%n
            if el[k]<5 and k not in cor and j not in cor and abs(tn[k]+tn[j])>corner+9:cor.append(k)
        cor=sorted(set(cor))
        # merge corners nearer than 7 units
        def pdist(i,j):return np.hypot(*(a[i]-a[j]))
        c2=[]
        for k in cor:
            if c2 and pdist(c2[-1],k)<7:continue
            c2.append(k)
        while len(c2)>2 and pdist(c2[0],c2[-1])<7:c2.pop()
        cor=c2;cs=set(cor)
        # extrema on smooth parts
        ex={}
        for k in range(n):
            if any(min((k-c)%n,(c-k)%n)<=1 for c in cor):continue
            p0,p1=e[k-1],e[k]
            if p0[0]*p1[0]<=0 and abs(p0[1]+p1[1])>0 and p0[0]!=0:ex[k]=(0.,np.sign(p0[1]+p1[1]))
            elif p0[1]*p1[1]<=0 and p0[1]!=0:ex[k]=(np.sign(p0[0]+p1[0]),0.)
        # keep extrema that matter: away from knots
        kn=dict(ex);last=None
        for k in sorted(ex):
            if any(pdist(k,c)<14 for c in cor) or (last is not None and pdist(k,last)<22):kn.pop(k);continue
            last=k
        nodes=sorted(set(cor)|set(kn))
        if len(nodes)<2:nodes=sorted(set(nodes)|{0,n//2})
        seg=[]
        for i,k in enumerate(nodes):
            j=nodes[(i+1)%len(nodes)];m=(j-k)%n or n;Q=a[(k+np.arange(m+1))%n]
            def tan(k,Q):
                if k in kn:return np.array(kn[k])
                if k in cs:
                    q=min(len(Q)-1,2);
                    t=Q[1]-Q[0];q1=Q[q]-Q[0]
                    t=t if np.hypot(*t)>5 else q1
                else:t=a[(k+1)%n]-a[k-1]
                return t/np.hypot(*t)
            ta=tan(k,Q);tb=tan(j,Q[::-1])
            if j in kn:tb=-np.array(kn[j])
            elif j not in cs:tb=-(a[(j+1)%n]-a[j-1])/np.hypot(*(a[(j+1)%n]-a[j-1]))
            _fit(Q,ta,tb,err,seg)
        # integer rounding, drop null segments, merge collinear lines
        sg=[[tuple(int(round(v)) for v in q) for q in t] for t in seg];sg=[t for t in sg if t[0]!=t[-1]]
        i=0
        while len(sg)>3 and i<len(sg):
            t,u=sg[i],sg[(i+1)%len(sg)]
            if len(t)==2 and len(u)==2:
                v=np.subtract(u[1],t[0]);w=np.subtract(t[1],t[0]);L=np.hypot(*v)
                if L and abs(v[0]*w[1]-v[1]*w[0])/L<1.2:
                    sg[i]=[t[0],u[1]];sg.pop((i+1)%len(sg));i=0;continue
            i+=1
        res.append(sg)
    return res
def put(font,name,shape,lsb=None,rsb=None,width=None,uni=None,x0=None,x1=None):
    """write glyph. lsb/rsb measured from x0/x1 (body edges, default ink box)"""
    g=font[name] if name in font else font.newGlyph(name);g.clearContours();g.clearComponents()
    if uni:g.unicodes=[uni]
    if shape:
        b=bb(shape);l=b[0] if x0 is None else x0;r=b[2] if x1 is None else x1
        dx=round((lsb if lsb is not None else 0)-l);pen=g.getPen()
        for sg in contours(T(shape,dx)):
            pen.moveTo(sg[0][0])
            for i,t in enumerate(sg):
                if len(t)==2:
                    if i<len(sg)-1:pen.lineTo(t[1])
                else:pen.curveTo(*t[1:])
            pen.closePath()
        g.width=round(r+dx+(rsb or 0)) if width is None else width
        for c in g:
            P=c.points;m=len(P)
            for k,p in enumerate(P):
                if p.segmentType!='curve':continue
                a,b2=P[k-1],P[(k+1)%m]
                if b2.segmentType is None:
                    v=np.array([p.x-a.x,p.y-a.y],float);w=np.array([b2.x-p.x,b2.y-p.y],float);nv=np.hypot(*v)*np.hypot(*w)
                    if nv and v@w/nv>.996:p.smooth=True
    elif width is not None:g.width=width
    return g
