"""facsimile refinement: start from fit_cal.json, free width per stroke (weak pull to the glyph mean), optional ink blots"""
import json,numpy as np
from scipy.optimize import least_squares
from concurrent.futures import ProcessPoolExecutor
from model import *;from spec import G;from ink import load
import fit as F1
Z,_,_=load();CAL=json.load(open('cal.json'));FC={f['inst']:f for f in json.load(open('fit_cal.json'))}
# visible departures from the stroke model, as extra solids [x_tl,x_tr,x_bl,x_br,y_top,y_bot] (px)
BLOT={'L2.01':[[78.5,84,78,84,214,220.5]],'L1.06':[[307,312,307,309,61.5,66.5],[330,334,330,331.5,60,64.5]],'L1.08':[[386.5,391,386.5,392,90,95.5]],
 'L2.06':[[362,366.5,361.3,367,215,221],[376.5,381.5,376,382.3,215,222]],'L2.07':[[454,459,453.6,459.7,212,220]],'L2.05':[[293,298.5,293,298.5,195,212]],'L2.02':[[143,149,143,147.5,188,193]],
 'L2.09':[[549,553,549,550,190,195]]}
def job(k):
    g=G[k];f=FC[g['inst']];gg=dict(g);nb=len(f['quads'])
    gg['strokes']=[[ 'Z' if p=='Z' else tuple(p) for p in s] for s in f['strokes']];gg['quads']=[list(q) for q in f['quads']]+BLOT.get(g['inst'],[])
    v0,kind=F1.pack(gg);box=f['box'];z=Z[box[2]:box[3],box[0]:box[1]];X,Y=np.meshgrid(np.arange(box[0],box[1]),np.arange(box[2],box[3]))
    own=sdf(X,Y,gg['strokes'],gg['quads'],5.,5.);oth=np.full(X.shape,99.)
    for j,h in enumerate(G):
        if j!=k and h['line']==g['line'] and abs(j-k)<=2: fh=FC[h['inst']];oth=np.minimum(oth,sdf(X,Y,fh['strokes'],fh['quads'],5.,5.))
    M=((own<6)&(oth>own)&(oth>1.5)).astype(float);n=len(v0);ns=len(gg['strokes'])
    reg=np.array([.02 if t=='p' else .04 if t=='r' else .01 for t in kind]);reg[n-6*(len(gg['quads'])-nb):]=.06 if len(gg['quads'])>nb else reg[-1] if n else 0
    if len(gg['quads'])==nb: reg=np.array([.02 if t=='p' else .04 if t=='r' else .01 for t in kind])
    w0=(f['wv']+f['wh'])/2
    def res(u):
        S,Q=F1.unpack(gg,u[:n]);w=u[n:n+ns];A,b=u[n+ns:]
        m=A*render(box,S,Q,list(w),0,CAL['s'],CAL['a'],CAL['s2'])+b
        return np.concatenate([((m-z)*M).ravel()/90,(u[:n]-v0)*reg,(w-w0)*.08,[(A-95)*.03]])
    lo=np.full(n+ns+2,-np.inf);hi=-lo
    for i,t in enumerate(kind):
        if t=='r':lo[i]=.4;hi[i]=14
    lo[n:n+ns]=1.8;hi[n:n+ns]=8;lo[n+ns]=60;hi[n+ns]=125
    x0=np.r_[v0,[w0]*ns,f['A'],f['b']];x0=np.clip(x0,lo+1e-6,hi-1e-6)
    r=least_squares(res,x0,bounds=(lo,hi),max_nfev=25,x_scale=np.r_[np.ones(n),[.5]*ns,20,5])
    S,Q=F1.unpack(gg,r.x[:n]);w=list(r.x[n:n+ns]);A,b=r.x[n+ns:]
    m=A*render(box,S,Q,w,0,CAL['s'],CAL['a'],CAL['s2'])+b
    return dict(name=g['name'],inst=g['inst'],line=g['line'],strokes=S,quads=Q,w=w,A=A,b=b,rms=float(np.sqrt((((m-z)*M)**2).sum()/M.sum())/A),rms0=f['rms'])
if __name__=='__main__':
    with ProcessPoolExecutor() as e:R=list(e.map(job,range(len(G))))
    json.dump(R,open('fit_facs.json','w'),indent=0)
    for r in R:print(r['inst'],r['name'],'rms %.3f -> %.3f'%(r['rms0'],r['rms']),np.round(r['w'],1),'A %.0f'%r['A'])
