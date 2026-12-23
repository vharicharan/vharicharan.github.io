"""fit.pkl -> sources/Sathiyam-Display.ufo"""
import pickle,shutil,os,sys
import numpy as np,ufoLib2
from fontTools.misc.bezierTools import splitCubicAtT
from scipy.optimize import lsq_linear
from mask import R
F=pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fit.pkl'),'rb'))
# px metrics per line: baseline y, head-top y (source px of crop)
LINE={'hi':(150.0,61.2),'lo':(63.0,33.2)}
U={k:600/(b-t) for k,(b,t) in LINE.items()}
def tounits(f):
    b=LINE[f['src']][0];u=U[f['src']]
    return [[tuple(None if q is None else np.array([q[0]*u,(b-q[1])*u]) for q in (p,i,o))+(l,) for p,i,o,l in C] for C in f['contours']]
def segs(C):
    S=[]
    for k,(p,i,o,l) in enumerate(C):
        q=C[(k+1)%len(C)]
        S.append((p,q[0]) if l else (p,o,q[1],q[0]))
    return S
def extrema(S):
    out=[]
    for s in S:
        if len(s)==2: out.append(s);continue
        P=np.array(s);ts=set()
        for ax in(0,1):
            a=P[:,ax];lo,hi=min(a[0],a[3]),max(a[0],a[3])
            c=np.polyfit([0,.25,.5,.75,1],[((1-t)**3*a[0]+3*(1-t)**2*t*a[1]+3*(1-t)*t*t*a[2]+t**3*a[3]) for t in(0,.25,.5,.75,1)],3)
            for r in np.roots(np.polyder(c)) if abs(c[:3]).max()>1e-9 else []:
                if abs(r.imag)<1e-9 and .02<r.real<.98:
                    v=np.polyval(c,r.real)
                    if v>hi+1.5 or v<lo-1.5: ts.add(float(r.real))
        if not ts: out.append(s);continue
        ex=sorted(ts);ex=[t for k,t in enumerate(ex) if k==0 or t-ex[k-1]>.04]
        out+=[tuple(np.array(q) for q in z) for z in splitCubicAtT(*[tuple(map(float,q)) for q in s],*ex)]
    # flatten handles at inserted extrema happens by rounding
    return out
def area(S):
    P=[]
    for s in S:
        s=np.array(s);t=np.arange(12)[:,None]/12
        P.append(s[0]+(s[1]-s[0])*t if len(s)==2 else (1-t)**3*s[0]+3*(1-t)**2*t*s[1]+3*(1-t)*t*t*s[2]+t**3*s[3])
    P=np.vstack(P);return .5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]),P
def contours_units(f):
    out=[];A=[]
    for C in tounits(f):
        S=extrema(segs(C));A.append(area(S));out.append(S)
    import cv2
    for k,S in enumerate(out):
        a,P=A[k];ins=sum(cv2.pointPolygonTest(A[j][1].astype(np.float32),tuple(map(float,P[0])),False)>0 for j in range(len(out)) if j!=k)
        want=1 if ins%2==0 else -1
        if np.sign(a)!=want: out[k]=[tuple(reversed(s)) for s in reversed(S)]
    return out
def bbox(Cs):
    P=np.vstack([area(S)[1] for S in Cs]);return P.min(0),P.max(0),P
G={n:contours_units(f) for n,f in F.items()}
def body(n):
    """left/right edges used for spacing: ink in the body band 0..600 (sweeping tails / overhangs excluded)"""
    P=bbox(G[n])[2]
    if n in('ta_pulli-tamil','ta_isign-tamil','ta-tamil','ta-tamil.alt'): P=P[(P[:,1]>40)]
    return P[:,0].min(),P[:,0].max()
# derived (pure sub-sets of traces)
def sub(n,keep):F[n[1]]=F[n[0]];G[n[1]]=keep(G[n[0]])
low=lambda Cs:[S for S in Cs if min(p[1] for s in S for p in s)<520]
high=lambda Cs:[S for S in Cs if min(p[1] for s in S for p in s)>=520]
sub(('ma_pulli-tamil','ma-tamil'),low);sub(('nnna_pulli-tamil','nnna-tamil'),low)
sub(('ma_pulli-tamil','pulli-tamil'),high);sub(('ka_pulli-tamil','pulli-tamil.alt'),high)
# spacing: x origin (units) of every occurrence
uh,ul=U['hi'],U['lo']
HI=['i-tamil','ta_usign-tamil',' ','ca-tamil','ta_pulli-tamil','ta_isign-tamil','ya-tamil','ma_pulli-tamil']
LO=[('ya-tamil.alt',0),('aasign-tamil',0),('ra_usign-tamil',0),('ka_pulli-tamil',0),('ka-tamil',0),('aasign-tamil',1),('ka-tamil',1),' ',('a-tamil',0),('llla_usign-tamil',0),('ta-tamil',0),('aasign-tamil',2),('nnna_pulli-tamil',0),('question',0)]
seq=[[(n,0) if n!=' ' else n for n in HI],LO]
names=sorted({t[0] for s in seq for t in s if t!=' '});idx={n:k for k,n in enumerate(names)};N=len(names)
A=[];B=[];pairs=[]
for s in seq:
    k=0;prev=None;sp=False
    for t in s:
        if t==' ':sp=True;continue
        n,j=t;dx=F[n]['inst'][j][0]*U[F[n]['src']];l,r=body(n);l+=dx;r+=dx
        if prev:
            row=np.zeros(2*N+1);row[2*idx[prev[0]]+1]=1;row[2*idx[n]]=1;row[2*N]=sp
            A.append(row);B.append(l-prev[1]);pairs.append((prev[0],n,sp,l-prev[1]))
        prev=(n,r);sp=False
A=np.array(A);B=np.array(B)
pr=np.eye(2*N+1)*.05;pb=np.full(2*N+1,28*.05);pb[2*N]=230*.05
x=np.linalg.lstsq(np.vstack([A,pr]),np.r_[B,pb],rcond=None)[0]
SB={n:(x[2*idx[n]],x[2*idx[n]+1]) for n in names};space=round(x[2*N])
print('space',space)
ufo=ufoLib2.Font();sh={}
def put(n,sb,uni=None,lib=None):
    g=ufo.newGlyph(n);l,r=body(n);d=round(sb[0]-l);sh[n]=d;g.width=round(r+d+sb[1])
    if uni:g.unicodes=[uni]
    pen=g.getPen()
    for S in G[n]:
        q=[tuple((int(round(p[0]))+d,int(round(p[1]))) for p in s) for s in S]
        q=[s for s in q if s[0]!=s[-1]]
        pen.moveTo(q[0][0])
        for k,s in enumerate(q):
            if len(s)==2:
                if k<len(q)-1:pen.lineTo(s[1])
            else:pen.curveTo(*s[1:])
        pen.closePath()
    for c in g:
        P=c.points;m=len(P)
        for k,p in enumerate(P):
            if p.segmentType is None:continue
            a,b=P[k-1],P[(k+1)%m]
            if (p.segmentType=='curve') and b.segmentType is None:
                v=np.array([p.x-a.x,p.y-a.y],float);w=np.array([b.x-p.x,b.y-p.y],float)
                if np.hypot(*v)>4 and np.hypot(*w)>4 and v@w/np.hypot(*v)/np.hypot(*w)>.997:p.smooth=True
    if lib:g.lib.update(lib)
import json
gs={g['name']:g['unicode'] for g in json.load(open(R+'/sources/glyphset.json'))}
cp=lambda n:int(gs[n],16) if gs.get(n) else None
ufo.newGlyph('space').width=space;ufo['space'].unicodes=[0x20]
par={'ma-tamil':'ma_pulli-tamil','nnna-tamil':'nnna_pulli-tamil'}
for n in names:
    put(n,SB[n],cp(n),{'org.sathiyam.source':'img01' if F[n]['src']=='hi' else 'img05-low-confidence'})
for n,p in par.items():
    put(n,(SB[p][0]+body(n)[0]-body(p)[0],SB[p][1]+body(p)[1]-body(n)[1]),cp(n),{'org.sathiyam.source':'subset of '+p})
for n in('pulli-tamil',):put(n,(28,28),cp(n),{'org.sathiyam.source':'mark subset of traced glyph'})
for n in('ra-tamil','llla-tamil','isign-tamil','usign-tamil'):
    g=ufo.newGlyph(n);g.unicodes=[cp(n)];g.width=0;g.lib['org.sathiyam.stub']=True;g.lib['public.markColor']='1,0,0,1';g.note='EMPTY STUB: only here so that ligatures shape; draw in the extrapolation phase'
g=ufo.newGlyph('.notdef');g.width=500;pen=g.getPen()
for r in([(50,0),(450,0),(450,600),(50,600)],[(100,50),(100,550),(400,550),(400,50)]):
    pen.moveTo(r[0]);[pen.lineTo(p) for p in r[1:]];pen.closePath()
# kerning: residual pair corrections after rounding
for a,b,sp,gap in pairs:
    ra=ufo[a].width-(body(a)[1]+sh[a]);lb=body(b)[0]+sh[b];have=ra+lb+(space if sp else 0);k=round(gap-have)
    print(f'{a:20s}{b:20s} sp={int(sp)} gap {gap:7.1f} have {have:7.1f} kern {k}')
    if k:
        key=('space',b) if sp else (a,b)
        ufo.kerning[key]=k
ys=[p.y for g in ufo for c in g for p in c if p.segmentType];print('extremes',min(ys),max(ys))
i=ufo.info;i.familyName='Sathiyam';i.styleName='Display';i.unitsPerEm=1000
hi,lo=max(ys),min(ys);m=.05*(hi-lo);asc,desc=round(hi+m),round(lo-m)
i.ascender=asc;i.descender=desc;i.xHeight=600;i.capHeight=600
i.openTypeHheaAscender=asc;i.openTypeHheaDescender=desc;i.openTypeHheaLineGap=0;i.openTypeOS2TypoAscender=asc;i.openTypeOS2TypoDescender=desc;i.openTypeOS2TypoLineGap=0;i.openTypeOS2WinAscent=asc;i.openTypeOS2WinDescent=-desc
i.versionMajor=0;i.versionMinor=1
print('asc/desc',asc,desc)
p=R+'/sources/Sathiyam-Display.ufo';shutil.rmtree(p,ignore_errors=True);ufo.save(p)
print('SB',{n:(round(a),round(b)) for n,(a,b) in SB.items()})
