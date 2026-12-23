"""Clean master glyphs, rhythm spacing and kerning into the UFO."""
import sys,os,json,pickle,hashlib,re,numpy as np
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']
import all as A; from kit import outline,ink,G
from ufoLib2.objects import Contour,Point
CACHE=H+'/../crops/master.pkl'
def job(a):
    n,d=a; res=outline(d['st'],d['w'],d['dots']); I,x0,y0=ink(d['st'],d['w'],d['dots']); m=I>.5
    L=np.where(m.any(1),m.argmax(1)*G+x0,np.nan);R=np.where(m.any(1),(m.shape[1]-m[:,::-1].argmax(1))*G+x0,np.nan); return n,res,(y0,L,R)
def outlines():
    kit=open(H+'/kit.py').read()+open(H+'/../fit.py').read(); key=lambda d:hashlib.md5((repr((d['st'],d['w'],d['dots']))+kit).encode()).hexdigest()
    C=pickle.load(open(CACHE,'rb')) if os.path.exists(CACHE) else {}
    todo=[(n,d) for n,d in A.ALL.items() if key(d) not in C]
    with ProcessPoolExecutor(4) as ex:
        for (n,d),r in zip(todo,ex.map(job,todo,chunksize=4)): C[key(d)]=r[1:]
    C={key(d):C[key(d)] for d in A.ALL.values()}; pickle.dump(C,open(CACHE,'wb')); return {n:C[key(d)] for n,d in A.ALL.items()}
Y=np.arange(-460,1040,20)
def prof(p):
    y0,L,R=p; l=np.full(len(Y),np.nan);r=l.copy(); yy=y0+np.arange(len(L))*G
    for i,y in enumerate(Y):
        m=(yy>=y)&(yy<y+20)&~np.isnan(L)
        if m.any(): l[i]=L[m].min();r[i]=R[m].max()
    return l,r
BAND=(Y>=0)&(Y<600); CAP=140.
def side(l,r):
    lb,rb=l[BAND],r[BAND]
    if np.isnan(lb).all(): return np.nanmin(l),np.nanmax(r),0.,0.
    x0,x1=np.nanmin(lb),np.nanmax(rb); f=lambda v:float(np.mean(np.minimum(np.where(np.isnan(v),CAP,v),CAP))); return x0,x1,f(lb-x0),f(x1-rb)
def build(font,LINES,occ,placed,band,FAM,METR):
    Oo=outlines(); PR={n:prof(o[1]) for n,o in Oo.items()}; SD={n:side(*PR[n]) for n in PR}
    # rhythm model: in-word body gap = 2*S0 - k*(open area right of left glyph + open area left of right glyph), fitted on the cast lines
    rows=[];wg=[]
    for L in ('c1','c2','c3','c4'):
        prev=None;space=False
        for i,g in enumerate(LINES[L][3]):
            if g[0]=='space': space=True;continue
            n=occ[L,i][0]
            if prev is not None:
                x0,t0=placed(L,prev);x1,t1=placed(L,i); gap=(x1+band(t1)[0])-(x0+band(t0)[1]); p=occ[L,prev][0]
                if space: wg.append(gap)
                elif n not in('comma','period') and p not in('comma','period'): rows.append((gap,SD[p][3]+SD[n][2]))
            prev=i;space=False
    rows=np.array(rows); X=np.c_[np.full(len(rows),2.),-rows[:,1]]; s,*_=np.linalg.lstsq(X,rows[:,0],rcond=None); S0,k=s; k=float(np.clip(k,.15,.6)); S0=float(np.mean(rows[:,0]+k*rows[:,1])/2)
    res=rows[:,0]-(2*S0-k*rows[:,1]); print('rhythm: %d cast pairs, mean body gap %.1f, S0 %.1f k %.2f (raw k %.2f), residual sd %.1f'%(len(rows),rows[:,0].mean(),S0,k,s[1],res.std())); word=float(np.median(wg)); print('lettered word gaps',np.round(sorted(wg)).tolist(),'median',round(word))
    U={e['name']:e['unicode'] for e in json.load(open(H+'/../../../sources/glyphset.json'))}
    LS={}
    for n,(o,p) in Oo.items():
        x0,x1,al,ar=SD[n]; l=max(S0-k*al,10); r=max(S0-k*ar,10)
        if n in('pulli-tamil',): dx=-230-0; adv=0
        elif n in('comma','period','colon','semicolon','exclam','question','quotesingle','quotedbl','hyphen'): l,r=45,60; dx=l-np.nanmin(PR[n][0]); adv=np.nanmax(PR[n][1])+dx+r
        elif n=='anusvara-tamil': dx=30-x0; adv=x1+dx+30
        elif '-tamil' not in n and n!='.notdef': dx=48-x0; adv=x1+dx+48
        elif n=='.notdef': dx=50-x0;adv=x1+dx+50
        else: dx=l-x0; adv=x1+dx+r
        dx=round(dx);adv=round(adv)
        if n.endswith('.short'): dx,adv=LS[n[:-6]]     # same body, same spacing
        LS[n]=(dx,adv)
        g=font[n] if n in font else font.newGlyph(n); g.clearContours(); g.width=adv
        for hole,segs in o:
            S=[[q[0]]+[np.array(z)+[dx,0] for z in q[1:]] for q in segs]; from fit import flat
            f=flat(S); ar_=.5*np.sum(f[:,0]*np.roll(f[:,1],-1)-np.roll(f[:,0],-1)*f[:,1])
            if (ar_<0)!=bool(hole): S=[[q[0]]+q[1:][::-1] for q in S[::-1]]
            R=lambda z:(int(round(z[0])),int(round(z[1]))); P=[]
            for i,q in enumerate(S):
                nx=S[(i+1)%len(S)]; di=q[-1]-q[-2]; do=nx[2]-nx[1]; an=abs(np.degrees(np.arctan2(di[0]*do[1]-di[1]*do[0],di@do)))
                if q[0]=='c': P+=[Point(*R(q[2]),None),Point(*R(q[3]),None),Point(*R(q[4]),'curve',smooth=an<8)]
                else: P.append(Point(*R(q[2]),'line',smooth=an<8))
            g.appendContour(Contour(P))
        if U.get(n): g.unicodes=[int(U[n],16)]
        g.note='master: '+A.ALL[n]['src']
    for n,w,u in (('space',round(word-1.2*S0),32),('uni200C',0,0x200C),('uni200D',0,0x200D)):
        g=font[n] if n in font else font.newGlyph(n); g.width=w; g.unicodes=[u]
    # ---- kerning by class: clearance and open-side tightening
    skip={'.notdef','uni25CC','pulli-tamil','anusvara-tamil','isign-tamil','iisign-tamil','usign-tamil','uusign-tamil','osign-tamil','oosign-tamil','ausign-tamil'}
    N=[n for n in Oo if n not in skip and not n.endswith('.short')]; Rp={};Lp={}
    SH=[n for n in Oo if n.endswith('.short')]
    for n in N+SH: l,r=PR[n]; dx,adv=LS[n]; Rp[n]=np.where(np.isnan(r),-1e4,r+dx-adv); Lp[n]=np.where(np.isnan(l),1e4,l+dx)
    def cluster(P,N=N):
        cl=[]
        for n in N:
            for c in cl:
                if np.abs(P[n]-P[c[0]]).max()<=8: c.append(n);break
            else: cl.append([n])
        return cl
    CR,CL=cluster(Rp),cluster(Lp); gr={}
    # Latin and Tamil digits must not share a group name (five / five-tamil)
    nm=lambda c:(c[0].replace('-tamil','') if '-tamil' in c[0] else 'latn_'+c[0]).replace('.','_')
    pad=lambda v,f:f.reduce([v,np.roll(v,1),np.roll(v,-1)])
    K={}
    lat=lambda c:all('-tamil' not in n for n in c)
    def value(a,b):
        ra=np.max([Rp[n] for n in a],0); lb=np.min([Lp[n] for n in b],0); d=(pad(lb,np.minimum)-ra).min(); near=(lb-ra)[BAND].min()
        v=0
        if d<40: v=min(round(46-d),260)
        elif near>92 and d>92: v=-round(min((min(near,d)-78)*.6,55))
        return int(v) if abs(v)>=8 else 0
    # short-tail forms: own classes as the right glyph; as the left glyph they join their long form (same right side)
    CS=cluster(Lp,SH)
    for a in CR:
        for b in CL+CS:
            if lat(a) and lat(b): continue
            v=value(a,b)
            if v: K[nm(a),nm(b)]=v
    for c in CR: c+=[x for x in SH if x[:-6] in c]
    CL=CL+CS
    # calt context: left glyphs whose descender collides with the long tail (kern over 80) and which the short tail relieves
    CALT={}
    for n in SH:
        base=n[:-6]; b0=[c for c in CL if base in c][0]; b1=[c for c in CL if n in c][0]
        CALT[base]=sorted(x for a in CR for x in a if K.get((nm(a),nm(b0)),0)>80 and K.get((nm(a),nm(b0)),0)-K.get((nm(a),nm(b1)),0)>=20)
    ua={k[0] for k in K};ub={k[1] for k in K}
    for c,t,us in [(c,1,ua) for c in CR]+[(c,2,ub) for c in CL]:
        if nm(c) in us: font.groups[f'public.kern{t}.{nm(c)}']=c
    font.kerning.clear(); font.kerning.update({(f'public.kern1.{a}',f'public.kern2.{b}'):v for (a,b),v in K.items()})
    big=sorted(((v,a,b) for (a,b),v in K.items() if abs(v)>80),reverse=True)
    print('kerning classes',len(CR),'x',len(CL),'class pairs',len(K),'>80:',len(big)); print('  largest',big[:12]); from collections import Counter; print('  >80 by right class',Counter(b for v,a,b in big).most_common(20))
    json.dump(big,open(H+'/../crops/kern_big.json','w'))
    return CALT
