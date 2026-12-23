"""Analysis-by-synthesis outline refinement: field = PSF * (sum of signed contour areas); LM on node/handle params."""
import sys,json,re,pickle
from nodes import *
import spec
from scipy.spatial import cKDTree
def build(n,cid,s):
    cs=contours(n);c=cs[cid];cor,_=corners(c,SIG[n]);nd=draft(c,SIG[n],cor)
    toks=s.split();N=[]
    for t in toks:
        m=re.match(r'^(@?[\d.,+]+)([chvs])(!?)(-?)$',t);r,ty,pin,l=m.groups()
        if r[0]=='@':p=np.array([float(v) for v in r[1:].split(',')])
        else:
            P=np.array([nd[int(k)]['p'] for k in r.split('+')]);p=P.mean(0)
        i=int(((c-p)**2).sum(1).argmin())
        if ty=='c' and '+' in r:
            # push toward local extremity (true corner lies outside the blurred contour)
            pass
        N.append([p if ty=='c' or r[0]=='@' else c[i],ty,l=='-',i,bool(pin)])
    # order check
    I=[x[3] for x in N];br=sum((I[(k+1)%len(I)]-I[k])<=0 for k in range(len(I)))
    if br!=1: 
        print('  ORDER?',n,cid,I)
    K=len(c);par=[]
    for k,(p,ty,l,i,pin) in enumerate(N):
        pass
        N[k]=dict(pin=pin,p=np.array(p,float),ty=ty,line=l,i=i)
    for k,a in enumerate(N):
        i=a['i'];t=tangent(c,i,10)
        if a['ty']=='h':t=np.array([np.sign(t[0]) or 1,0.])
        if a['ty']=='v':t=np.array([0.,np.sign(t[1]) or 1])
        a['t']=t
    for k,a in enumerate(N):
        b=N[(k+1)%len(N)]
        if a['line']:continue
        m=(b['i']-a['i'])%K or K;Q=c[(a['i']+np.arange(m+1))%K].copy();Q[0]=a['p'];Q[-1]=b['p']
        ca=min(8,m//4)
        ta=a['t'] if a['ty']!='c' else tangent(c,(a['i']+ca)%K,max(3,min(14,m//3)),1)
        tb=-b['t'] if b['ty']!='c' else -tangent(c,(b['i']-ca)%K,max(3,min(14,m//3)),-1)
        P,e,_=fit1(Q[::max(1,len(Q)//100)],ta,tb)
        a['ho']=P[1]-P[0];b['hi']=P[2]-P[3]
    return N
def pack(N):
    """params vector + decoder closure"""
    x=[];D=[];M=len(N)
    for k,a in enumerate(N):
        i0=len(x);x+=list(a['p']);d=dict(p=i0,pin=a['pin'],ty=a['ty'],line=a['line'])
        oc=not a['line'];ic=not N[k-1]['line']
        if a['ty']=='c':
            if oc:d['o']=len(x);x+=list(a['ho'])
            if ic:d['i']=len(x);x+=list(a['hi'])
        else:
            if a['ty']=='s':d['a']=len(x);x+=[0.]
            d['t']=a['t']
            if oc:d['o']=len(x);x+=[max(.3,np.hypot(*a['ho']))]
            if ic:d['i']=len(x);x+=[max(.3,np.hypot(*a['hi']))]
        D.append(d)
    return np.array(x,float),D
def ctrl(x,D):
    O=[]
    for d in D:
        p=x[d['p']:d['p']+2];o=i=None
        if d['ty']=='c':
            if 'o' in d:o=p+x[d['o']:d['o']+2]
            if 'i' in d:i=p+x[d['i']:d['i']+2]
        else:
            t=d['t']
            if 'a' in d:
                q=x[d['a']]*.1;t=np.array([t[0]*np.cos(q)-t[1]*np.sin(q),t[0]*np.sin(q)+t[1]*np.cos(q)])
            if 'o' in d:o=p+t*x[d['o']]
            if 'i' in d:i=p-t*x[d['i']]
        O.append((p,i,o,d['line']))
    return O
TT={}
def sample(x,D,N=16):
    if N not in TT:TT[N]=np.arange(N)/N
    O=ctrl(x,D);out=[]
    for k,(p,i,o,l) in enumerate(O):
        q=O[(k+1)%len(O)];t=TT[N]
        if l:out.append(p+(q[0]-p)*t[:,None])
        else:out.append(bez(np.array([p,o,q[1],q[0]]),t))
    return np.vstack(out)
S=8
def cover(polys,box,sig):
    x0,y0,x1,y1=box;m=np.zeros(((y1-y0)*S,(x1-x0)*S),np.float32)
    im=np.zeros(m.shape,np.uint8)
    cv2.fillPoly(im,[np.round(((P-[x0,y0])*S-.5)*256).astype(np.int32) for P in polys],1,shift=8)
    f=cv2.GaussianBlur(im.astype(np.float32),(0,0),sig*S)
    return f.reshape(y1-y0,S,x1-x0,S).mean((1,3))
def target(n):
    im,_=load(n);u,_,_=field(n,1,1e-3) ;return np.clip(u,0,1)
def fit_glyph(n,name,cons,inst=None,it=25,lam=.15,verbose=True,free=True):
    sig=SIG[n];T=target(n);H,W=T.shape
    Ns=[build(n,c,s) for c,s in cons.items()]
    xs=[];Ds=[];off=[0]
    for N in Ns:
        x,D=pack(N);xs.append(x);Ds.append(D);off.append(off[-1]+len(x))
    x=np.concatenate(xs);inst=inst or [None];ni=len(inst)
    # instances: list of (contour ids, dx, dy) ; first is own
    cs=contours(n);used=set(cons)
    if inst[0] is not None:
        for I in inst: used|=set(I[0])
        x=np.r_[x]+0
        dl=np.array([I[1:] for I in inst],float)
    else: dl=np.zeros((1,2))
    others=[c for i,c in enumerate(cs) if i not in used]
    nx=len(x);x=np.r_[x,dl[1:].ravel()];x0=x.copy()
    def polys(x,N=16):return [sample(x[off[k]:off[k+1]],Ds[k],N) for k in range(len(Ds))]
    P0=np.vstack(polys(x));g=int(np.ceil(4*sig))+3
    boxes=[];mask=[];tg=[]
    for k in range(ni):
        d=dl[k];a=np.floor((P0+d).min(0)).astype(int)-g;b=np.ceil((P0+d).max(0)).astype(int)+g
        a=np.maximum(a,0);b=np.minimum(b,[W,H]);B=(a[0],a[1],b[0],b[1]);boxes.append(B)
        yy,xx=np.mgrid[a[1]:b[1],a[0]:b[0]];C=np.c_[xx.ravel()+.5,yy.ravel()+.5]
        m=cKDTree(P0+d).query(C)[0]<3.0*sig
        if others:
            do=cKDTree(np.vstack(others)).query(C)[0]; m&=do>1.2*sig
        oth=cover([c for c in others],B,sig) if others else 0
        tg.append((T[a[1]:b[1],a[0]:b[0]]-oth).ravel()[m]);mask.append((m,C[m]))
    chord=[]
    def resid(x):
        R=[]
        PP=polys(x,24)
        for k in range(ni):
            d=x[nx+2*(k-1):nx+2*k] if k else dl[0]
            f=cover([P+d for P in PP],boxes[k],sig).ravel()[mask[k][0]];R.append(f-tg[k])
        return np.concatenate(R)
    # prior scale
    pri=np.zeros(len(x))
    for k,D in enumerate(Ds):
        for d in D:
            o=off[k];pri[o+d['p']:o+d['p']+2]=50. if d['pin'] else .03
            for q in ('o','i'):
                if q in d:
                    w=2 if d['ty']=='c' else 1;pri[o+d[q]:o+d[q]+w]=lam
            if 'a' in d:pri[o+d['a']]=lam
    pri[nx:]=1e-3;pri/=sig
    def jac(x):
        PP=polys(x);J=np.zeros((sum(len(t) for t in tg),len(x)));sg=[]
        # orientation: total signed so that outer positive; even-odd by order: first contour outer; use containment
        for k,P in enumerate(PP):
            A=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);sg.append(np.sign(A)*hole[k])
        r0=0
        for ii in range(ni):
            d=x[nx+2*(ii-1):nx+2*ii] if ii else dl[0];C=mask[ii][1];nrow=len(C)
            for k,P in enumerate(PP):
                e=(np.roll(P,-1,0)-np.roll(P,1,0))/2;nrm=np.c_[e[:,1],-e[:,0]]*sg[k]
                G=np.exp(-((C[:,None]-(P+d)[None])**2).sum(2)/(2*sig*sig))/(2*np.pi*sig*sig)
                xs=x[off[k]:off[k+1]]
                for q in range(len(xs)):
                    y=xs.copy();y[q]+=1e-3;dP=(sample(y,Ds[k])-P)*1e3
                    v=(dP*nrm).sum(1);nz=np.nonzero(abs(v)>1e-9)[0]
                    if len(nz):J[r0:r0+nrow,off[k]+q]=G[:,nz]@v[nz]
                if ii:
                    J[r0:r0+nrow,nx+2*(ii-1)]+=G@nrm[:,0];J[r0:r0+nrow,nx+2*(ii-1)+1]+=G@nrm[:,1]
            r0+=nrow
        return J
    PP=polys(x);hole=[]
    for k,P in enumerate(PP):
        ins=sum(cv2.pointPolygonTest(Q.astype(np.float32),tuple(map(float,P[0])),False)>0 for j,Q in enumerate(PP) if j!=k)
        hole.append(-1 if ins%2 else 1)
    r=resid(x);cost=r@r+((pri*(x-x0))**2).sum();c0=cost;mu=1e-2
    for t in range(it):
        J=jac(x);A=J.T@J+np.diag(pri**2);b=J.T@r+pri**2*(x-x0);ok=False
        for _ in range(6):
            dx=-np.linalg.solve(A+mu*np.diag(np.diag(A)+1e-4),b);dx=np.clip(dx,-1.0*sig,1.0*sig)
            y=x+dx
            for k,D in enumerate(Ds):
                for d in D:
                    if d['ty']!='c':
                        for q in('o','i'):
                            if q in d:y[off[k]+d[q]]=max(.25*sig,y[off[k]+d[q]])
            r2=resid(y);c2=r2@r2+((pri*(y-x0))**2).sum()
            if c2<cost:ok=True;break
            mu*=4
        if not ok:break
        dc=cost-c2;x,r,cost=y,r2,c2;mu=max(mu/3,1e-5)
        if dc<1e-4*cost:break
    if verbose:print(f'{name:20s} params {len(x):4d} cost {c0:7.2f}->{cost:7.2f} rms {np.sqrt((r@r)/len(r)):.4f} it {t}'+(f' inst {np.round(x[nx:],2)}' if ni>1 else ''))
    return dict(name=name,src=n,contours=[ctrl(x[off[k]:off[k+1]],Ds[k]) for k in range(len(Ds))],
        types=[[d['ty'] for d in D] for D in Ds],polys=polys(x),inst=[tuple(dl[0])]+[tuple(x[nx+2*k:nx+2*k+2]) for k in range(ni-1)],rms=float(np.sqrt(r@r/len(r))))
def draw_fit(n,F,path,z,box):
    im,_=load(n);x0,y0,x1,y1=box
    a=cv2.resize(im[y0:y1,x0:x1].clip(0,255).astype(np.uint8),None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    f=lambda p:tuple(int(round(v)) for v in ((p[0]-x0)*z,(p[1]-y0)*z))
    for g in F:
        for d in g['inst']:
            d=np.array(d)
            for O,ty,P in zip(g['contours'],g['types'],g['polys']):
                cv2.polylines(a,[np.array([f(p+d) for p in P])],True,(0,0,255),1,cv2.LINE_AA)
                if d.any():continue
                for (p,i,o,l),t in zip(O,ty):
                    for h in(i,o):
                        if h is not None:cv2.line(a,f(p),f(h),(255,200,0),1,cv2.LINE_AA)
                    q=f(p)
                    cv2.rectangle(a,(q[0]-3,q[1]-3),(q[0]+3,q[1]+3),(0,255,0),-1) if t=='c' else cv2.circle(a,q,3,(255,0,255),-1)
    cv2.imwrite(path,a)
INST={}
def run(sel=None):
    F={}
    try:F=pickle.load(open('fit.pkl','rb'))
    except Exception:pass
    for n,sp in(('hi',spec.HI),('lo',spec.LO)):
        for g,c in sp.items():
            if sel and g not in sel:continue
            F[g]=fit_glyph(n,g,c,getattr(spec,'INST',{}).get(g))
    pickle.dump(F,open('fit.pkl','wb'));return F
if __name__=='__main__':
    F=run(sys.argv[1:])
    for n,z,k in(('hi',6,4),('lo',14,4)):
        im,_=load(n);H,W=im.shape[:2];G=[g for g in F.values() if g['src']==n]
        for i in range(k):draw_fit(n,G,f'nodes_view/f_{n}_{i}.png',z,(i*W//k,0,min(W,(i+1)*W//k+8),H))
