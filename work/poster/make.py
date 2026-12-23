"""traced.ufo + glyphs.py -> sources/Sathiyam-Poster.ufo"""
import sys,os,json,zlib,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import glyphs,symbols
G=glyphs.G
gs=json.load(open(R+'/sources/glyphset.json'));uni={g['name']:int(g['unicode'],16) if g['unicode'] else None for g in gs}
f=ufoLib2.Font.open(W+'/traced.ufo',lazy=False)
for n in list(f.keys()):
    if n not in glyphs.TRACED:del f[n]
over=[]
for n,d in G.items():
    if n not in uni:print('not in glyphset:',n)
    s=warp(d['s'],zlib.crc32(n.encode()),d['amp']) if d['amp'] else d['s']
    g=put(f,n,s,d['lsb'],d['rsb'],uni=uni.get(n),x0=d['x0'],x1=d['x1']);g.lib['org.sathiyam.source']=d['src']
for n in glyphs.TRACED:f[n].lib['org.sathiyam.source']='traced, img05 line 2'
for n in('uni200C','uni200D'):
    g=f.newGlyph(n);g.width=0;g.unicodes=[uni[n]]
# per-occurrence alternates for ss02 (refit on the scan by instances.py)
from fontTools.misc.bezierTools import splitCubicAtT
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
import pickle
IN=pickle.load(open(W+'/instances.pkl','rb'))
for n,suf in(('aasign-tamil',('.alt1','.alt2','.alt3')),('ka-tamil',('.alt1','.alt2'))):
    b0=f[n];d=min(p.x for c in b0 for p in c if p.segmentType)-IN[n]
    for j,sx in enumerate(suf):
        g=f.newGlyph(n+sx);g.width=b0.width;pen=g.getPen();g.lib['org.sathiyam.source']=f'traced, img05 line 2, occurrence {j+1}'
        for k,C in enumerate(IN[n,j]):
            S=extrema([(p,C[(m+1)%len(C)][0]) if l else (p,o,C[(m+1)%len(C)][1],C[(m+1)%len(C)][0]) for m,(p,i_,o,l) in enumerate(C)])
            v=[s_[0] for s_ in S];a=sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(v,v[1:]+v[:1]))
            if (a>0)!=(k==0):S=[tuple(reversed(s_)) for s_ in reversed(S)]
            q=[[(round(x+d),round(y)) for x,y in s_] for s_ in S];q=[s_ for s_ in q if s_[0]!=s_[-1]];pen.moveTo(q[0][0])
            for m,s_ in enumerate(q):
                if len(s_)==2:
                    if m<len(q)-1:pen.lineTo(s_[1])
                else:pen.curveTo(*s_[1:])
            pen.closePath()
def addext(g,tol=2):
    from ufoLib2.objects import Point
    for c in g:
        k=0
        while k<len(c.points):
            P=c.points;m=len(P);q=[P[(k+i)%m] for i in range(4)]
            if q[0].segmentType and not q[1].segmentType and not q[2].segmentType:
                a=np.array([(p.x,p.y) for p in q],float);ts=[]
                for x in(0,1):
                    v=a[:,x]
                    for r in np.roots([3*(v[3]-3*v[2]+3*v[1]-v[0]),6*(v[2]-2*v[1]+v[0]),3*(v[1]-v[0])]):
                        if abs(r.imag)<1e-9 and .02<r.real<.98:
                            t=r.real;y=(1-t)**3*v[0]+3*(1-t)**2*t*v[1]+3*(1-t)*t*t*v[2]+t**3*v[3]
                            if y>max(v[0],v[3])+tol or y<min(v[0],v[3])-tol:ts.append(t)
                if ts:
                    s1,s2=splitCubicAtT(*[tuple(z) for z in a],ts[0]);R_=lambda z:(round(z[0]),round(z[1]))
                    new=[Point(*R_(s1[1])),Point(*R_(s1[2])),Point(*R_(s1[3]),type='curve',smooth=True),Point(*R_(s2[1])),Point(*R_(s2[2]))]
                    i1=(k+1)%m
                    if i1+1<m:c.points[i1:i1+2]=new
            k+=1
for g in f:addext(g)
miss=[n for n in uni if n not in f];print(len(f),'glyphs; missing',len(miss),miss)
b=[g.getBounds(f) for g in f];b=[x for x in b if x];lo=min(x.yMin for x in b);hi=max(x.yMax for x in b);m=.05*(hi-lo);print('extremes',lo,hi)
# collision kerning: open pairs whose ink comes nearer than MIN units (pairs of the source line keep their measured spacing)
import view
MIN=20;H=8;ys=np.arange(-420,1120,H);LINE=['ya','aasign','ra_usign','ka_pulli','ka','aasign','ka',None,'a','llla_usign','ta','aasign','nnna_pulli','question']
def prof(g):
    l=np.full(len(ys),1e5);r=np.full(len(ys),-1e5)
    for q in view.polys(f,g,12):
        for a,b in zip(q,np.roll(q,-1,0)):
            n=max(2,int(np.hypot(*(b-a))/4));t=np.linspace(0,1,n);x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t;k=np.clip(((y+420)/H).astype(int),0,len(ys)-1)
            np.minimum.at(l,k,x);np.maximum.at(r,k,x)
    L=l.copy();Rr=r.copy()
    for d in(1,2):
        L[d:]=np.minimum(L[d:],l[:-d]);L[:-d]=np.minimum(L[:-d],l[d:]);Rr[d:]=np.maximum(Rr[d:],r[:-d]);Rr[:-d]=np.maximum(Rr[:-d],r[d:])
    return L,Rr
sk={a+'-tamil' if a!='question' else a:0 for a in LINE if a}
keep={((a if a=='question' else a+'-tamil'),(b if b=='question' else b+'-tamil')) for a,b in zip(LINE,LINE[1:]) if a and b}
names=[n for n in uni if n in f and len(f[n]) and f[n].width>0 and n not in('.notdef','usign-tamil','uusign-tamil','isign-tamil','iisign-tamil','uni25CC')]
PR={n:prof(f[n]) for n in names};nk=0;worst=0
for a in names:
    for b in names:
        if (a,b) in keep:continue
        gap=(f[a].width-PR[a][1]+PR[b][0]).min()
        if gap<MIN-3:
            k=int(min(160,round(MIN-gap)));f.kerning[a,b]=k;nk+=1
            if gap<MIN-160:worst+=1
print('kerning pairs',nk,'still closer than MIN:',worst)
for n in('pulli-tamil','anusvara-tamil'):f[n].width=0
i=f.info;i.familyName='Sathiyam';i.styleName='Poster';asc,desc=round(hi+m),round(lo-m);i.ascender=asc;i.descender=desc
i.openTypeHheaAscender=asc;i.openTypeHheaDescender=desc;i.openTypeHheaLineGap=0;i.openTypeOS2TypoAscender=asc;i.openTypeOS2TypoDescender=desc;i.openTypeOS2TypoLineGap=0;i.openTypeOS2WinAscent=asc;i.openTypeOS2WinDescent=-desc
f.lib['public.glyphOrder']=[n for n in uni if n in f]+sorted(n for n in f.keys() if n not in uni)
p=R+'/sources/Sathiyam-Poster.ufo';shutil.rmtree(p,ignore_errors=True);f.save(p)
if len(sys.argv)>1:
    import view
    O=[n for n in uni if n in f and n not in('space','uni200C','uni200D')]
    a=[n for n in O if uni[n]];a1=[n for n in O if not uni[n] and n!='.notdef']
    view.sheet(f,a,sys.argv[1]+'_a.png',s=.17,cols=9);k=len(a1)//2+1
    view.sheet(f,a1[:k],sys.argv[1]+'_b.png',s=.17,cols=8,);view.sheet(f,a1[k:],sys.argv[1]+'_c.png',s=.17,cols=8)
