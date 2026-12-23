"""Write sources/Sathiyam-Display.ufo: frozen traces copied verbatim + drawn glyphs, spacing, collision kerning."""
import sys,json,shutil,os,pickle;sys.path.insert(0,'.')
import numpy as np,ufoLib2
from multiprocessing import Pool
import fit as FT,other as O
from kit import *
gs=json.load(open(ROOT+'/sources/glyphset.json'));names=[g['name'] for g in gs];uni={g['name']:g['unicode'] for g in gs}
KEEP='space i-tamil ta_usign-tamil ca-tamil ya-tamil ma_pulli-tamil ma-tamil pulli-tamil'.split()
H1=['ta_pulli-tamil','ta_isign-tamil']   # long title tails: traced forms live on as .h1, selected by ss02
NEW=[n for n in names if n not in KEEP and n not in('uni200C','uni200D')]
LS={};RS={}
def bearing(n,g):
    b=clip(g,y0=30);b=b if not b.is_empty else g
    x0,_,x1,_=b.bounds
    def side(right):
        # wedge tip / head end (narrow in y near the extreme) vs round or straight side
        s=clip(b,x1-24,-900,x1+1,1200) if right else clip(b,x0-1,-900,x0+24,1200)
        h=s.bounds[3]-s.bounds[1] if not s.is_empty else 0;top=s.bounds[1]>430
        return h,top
    h,top=side(True);r=8 if top and h<260 else 28
    if n.endswith('_isign-tamil') or n=='isign-tamil':r=46
    h,top=side(False);l=26 if h<420 else 32
    if n in('period','comma','colon','semicolon','exclam','quotesingle','quotedbl','hyphen','parenleft','parenright','slash','question'):l,r=36,36
    if n in 'zero one two three four five six seven eight nine'.split():l,r=30,30
    if n=='anusvara-tamil':return -300-(x0+x1)/2,300+(x0+x1)/2   # zero width, over the preceding circle / letter
    return l-x0,x1+r
def one(n):
    g=O.G[n];dx,w=bearing(n,g);G=ufoLib2.objects.Glyph(n);FT.draw(G,g,round(dx));G.width=round(w+round(dx));return n,G
if __name__=='__main__':
    u=ufoLib2.Font.open(P1,lazy=False)
    for n in list(u.keys()):
        if n not in KEEP:del u[n]
    u.kerning.clear();p1u=ufoLib2.Font.open(P1,lazy=False)
    with Pool() as p:res=dict(p.map(one,NEW,chunksize=4))
    for n in NEW:
        G=res[n];u.addGlyph(G)
        if uni[n]:G.unicodes=[int(uni[n],16)]
        G.lib['org.sathiyam.source']='drawn: '+O.SRC[n]
    for n in('uni200C','uni200D'):
        g=u.newGlyph(n);g.width=0;g.unicodes=[int(uni[n],16)]
    # collision kerning
    geo={g.name:evenodd([contour_pts(c,8) for c in g]).simplify(1) for g in u if len(g)}
    tam=[n for n in geo if n.endswith(('-tamil','.old')) and not n.split('-')[0] in('pulli','anusvara','osign','oosign','ausign') and n!='space']
    kn={}
    B={n:geo[n].bounds for n in tam}
    from shapely import prepare
    for a in tam:
        w=u[a].width
        for b in tam:
            if B[b][0]+w-B[a][2]>30 or (a in KEEP and b in KEEP):continue
            k=0;gb=geo[b]
            lo=max(B[a][1],B[b][1])-30;hi=min(B[a][3],B[b][3])+30
            if lo>hi:continue
            while k<300 and geo[a].distance(mv(gb,w+k))<20:k+=20
            if k:kn[(a,b)]=k
    for k,v in kn.items():u.kerning[k]=v
    ys=[p.y for g in u for c in g for p in c if p.segmentType];hi,lo=max(ys),min(ys);m=.05*(hi-lo);asc,desc=round(hi+m),round(lo-m)
    i=u.info;i.ascender=i.openTypeHheaAscender=i.openTypeOS2TypoAscender=i.openTypeOS2WinAscent=asc;i.descender=i.openTypeHheaDescender=i.openTypeOS2TypoDescender=desc;i.openTypeOS2WinDescent=-desc
    for n in H1:
        g=p1u[n];h=u.newGlyph(n+'.h1');h.width=g.width;h.copyDataFromGlyph(g) if hasattr(h,'copyDataFromGlyph') else None;h.unicodes=[]
    u.lib['public.glyphOrder']=names+[n+'.h1' for n in H1]
    p=ROOT+'/sources/Sathiyam-Display.ufo';shutil.rmtree(p,ignore_errors=True);u.save(p)
    # verbatim copy of accepted glyph files
    for n in KEEP:
        f=[x for x in os.listdir(P1+'/glyphs') if x.endswith('.glif') and f'name="{n}"' in open(P1+'/glyphs/'+x).read()][0]
        t=[x for x in os.listdir(p+'/glyphs') if x.endswith('.glif') and f'name="{n}"' in open(p+'/glyphs/'+x).read()][0]
        shutil.copyfile(P1+'/glyphs/'+f,p+'/glyphs/'+t)
    import re
    ol=lambda s:re.search(r'<outline>.*</outline>',s,re.S).group(0)
    for n in H1:
        find=lambda d,m:[d+'/glyphs/'+x for x in os.listdir(d+'/glyphs') if x.endswith('.glif') and f'name="{m}"' in open(d+'/glyphs/'+x).read()][0]
        A=open(find(P1,n)).read();fb=find(p,n+'.h1');B_=open(fb).read();open(fb,'w').write(B_.replace(ol(B_),ol(A)));assert ol(open(fb).read())==ol(A)
    v=sorted(kn.values());print('glyphs',len(u),'extremes',lo,hi,'kern pairs',len(kn),'of',len(tam)**2,'max',v[-1:],'median',v[len(v)//2] if v else 0)
    from collections import Counter
    print(Counter(b for a,b in kn).most_common(12));print(Counter(a for a,b in kn).most_common(12))
    print('mean points',np.mean([sum(p.segmentType is not None for c in u[n] for p in c) for n in NEW if len(u[n])]))
