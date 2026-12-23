import numpy as np,json,sys,copy
from scipy.optimize import least_squares
from concurrent.futures import ProcessPoolExecutor
from model import *; from spec import G; from ink import load
Z,_,_=load()
CAL=json.load(open('cal.json')) if len(sys.argv)>1 and sys.argv[1]=='use' else None
def pack(g):
    v=[];kind=[]
    for s in g['strokes']:
        for p in s:
            if p=='Z':continue
            v+=[p[0],p[1]];kind+=['p','p']
            if len(p)>2:v.append(p[2]);kind.append('r')
    for q in g['quads']: v+=q;kind+=['q']*6
    return np.array(v,float),kind
def unpack(g,v):
    it=iter(v);S=[]
    for s in g['strokes']:
        T=[]
        for p in s:
            if p=='Z':T.append('Z');continue
            T.append(tuple(float(next(it)) for _ in p))
        S.append(T)
    return S,[[float(next(it)) for _ in q] for q in g['quads']]
def align(g,S):
    """soft penalty on declared-vertical/horizontal segments"""
    o=[]
    for s0,s in zip(g['strokes'],S):
        P0=[p for p in s0 if p!='Z'];P=[p for p in s if p!='Z'];n=len(P);m=n if s0[-1]=='Z' else n-1
        for i in range(m):
            a0,b0,a,b=P0[i],P0[(i+1)%n],P[i],P[(i+1)%n]
            if a0[0]==b0[0]:o.append(a[0]-b[0])
            elif a0[1]==b0[1]:o.append(a[1]-b[1])
    return np.array(o)
def job(k):
    g=G[k]; v0,kind=pack(g)
    xs=[p[0] for s in g['strokes'] for p in s if p!='Z']+[q[i] for q in g['quads'] for i in range(4)]
    ys=[p[1] for s in g['strokes'] for p in s if p!='Z']+[q[i] for q in g['quads'] for i in(4,5)]
    box=(int(min(xs))-9,int(max(xs))+10,int(min(ys))-9,int(max(ys))+10)
    box=(max(box[0],0),box[1],box[2],min(box[3],Z.shape[0]))
    z=Z[box[2]:box[3],box[0]:box[1]]
    X,Y=np.meshgrid(np.arange(box[0],box[1]),np.arange(box[2],box[3]))
    W=5.
    own=sdf(X,Y,g['strokes'],g['quads'],W,W); oth=np.full(X.shape,99.)
    for j,h in enumerate(G):
        if j!=k and h['line']==g['line'] and abs(j-k)<=2: oth=np.minimum(oth,sdf(X,Y,h['strokes'],h['quads'],W,W))
    M=((own<6)&(oth>own)&(oth>1.5)).astype(float)
    n=len(v0); reg=np.array([.02 if t=='p' else .04 if t=='r' else .01 for t in kind])
    c0=[4.6,4.6,85.,0.]+([] if CAL else [1.0,.15])
    def model(u):
        S,Q=unpack(g,u[:n]); wv,wh,A,b=u[n:n+4]
        s,a=(CAL['s'],CAL['a']) if CAL else u[n+4:n+6]
        return S,Q,A*render(box,S,Q,wv,wh,s,a,CAL['s2'] if CAL else 3.)+b
    def res(u):
        S,Q,m=model(u)
        return np.concatenate([((m-z)*M).ravel()/90,(u[:n]-v0)*reg,align(g,S)*.06,[(u[n]-u[n+1])*.05],[(u[n+2]-CAL['A0'])*.03] if CAL else []])
    lo=np.full(n+len(c0),-np.inf);hi=-lo
    for i,t in enumerate(kind):
        if t=='r':lo[i]=.4;hi[i]=14
    lo[n:n+3]=2.5,2.5,50;hi[n:n+3]=8,8,130
    if not CAL: lo[n+4:]=.5,0;hi[n+4:]=2.5,1.
    r=least_squares(res,np.r_[v0,c0],bounds=(lo,hi),x_scale=np.r_[np.ones(n),.5,.5,20,5,*([] if CAL else [.3,.2])],diff_step=None,method='trf',max_nfev=40)
    S,Q,m=model(r.x)
    rms=float(np.sqrt((((m-z)*M)**2).sum()/M.sum())/r.x[n+2])
    return dict(name=g['name'],inst=g['inst'],line=g['line'],strokes=S,quads=Q,wv=r.x[n],wh=r.x[n+1],A=r.x[n+2],b=r.x[n+3],psf=list(r.x[n+4:]),rms=rms,box=box)
if __name__=='__main__':
    import os
    os.environ['OMP_NUM_THREADS']='1'
    with ProcessPoolExecutor() as ex: ks=[k for k,g in enumerate(G) if len(sys.argv)<3 or g['inst'] in sys.argv[2]]; F=list(ex.map(job,ks))
    if len(sys.argv)>2:
        O=json.load(open('fit_cal.json')); N={f['inst']:f for f in F}; F=[N.get(o['inst'],o) for o in O]
    json.dump(F,open('fit_cal.json' if CAL else 'fit_free.json','w'),indent=0)
    for f in F: print(f['inst'],f['name'],'wv %.2f wh %.2f A %.0f b %.1f rms %.3f'%(f['wv'],f['wh'],f['A'],f['b'],f['rms']),np.round(f['psf'],2))
