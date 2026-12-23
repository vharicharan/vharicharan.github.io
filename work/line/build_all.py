"""write sources/Sathiyam-Line.ufo and sources/features_line.fea"""
import json,sys,os,numpy as np,ufoLib2
import build_ufo as b1,full,facs
from glyphs import S,H
from spec import G
from grid import poly
from full import ymap
SRC=H+'/../../sources/'
LS,RS=59,59
STEM_L={'pa','ma','tta','ya','nga','na','sha'};STEM_R={'pa','ya','nga','va'}
LEG={'ra','ra_isign','ra_iisign','ra_pulli'}
OVER={'ra','e','ee','lla','nnna','nna','au','hundred'}
SPACE=580
SYM={x+'-tamil' for x in 'zero one two three four five six seven eight nine ten hundred thousand day month year debit credit asabove rupee number'.split()}
ALONE={x+'-tamil' for x in 'pulli isign iisign usign uusign osign oosign ausign anusvara om'.split()}  # never set next to a letter by the shaper
def main(path=SRC+'Sathiyam-Line.ufo',fea=SRC+'features_line.fea',mode='blur'):
    R,I,_,_=full.models();M={**R,**I};geo={n:full.geometry(d) for n,d in M.items()}
    # -------- as-lettered glyphs
    hn={};cnt={};pos={}
    for g in G:
        n=g['name']
        cnt[n]=cnt.get(n,0)+1;h=f'{n}.h{cnt[n]}';hn[g['inst']]=h
        C=facs.outline(g['inst'],blur=mode=='blur')
        geo[h]=C;pos[g['inst']]=b1.bounds(C)
    # -------- side bearings
    adv={};left={}
    for n,C in geo.items():
        x0,_,x1,_=b1.bounds(C);ini='.init' in n;s=n.split('-')[0];l,r=(64,100) if ini else (LS,RS)
        if '.h' in n: l,r=LS,RS
        else:
            if s in STEM_L: l+=10
            if s in STEM_R: r+=8
            if s in LEG: l=-110 if not ini else -150
            if s in OVER and ini:   # free head bar overhangs the next letter: 185 u from last stem to next ink (measured 178, 201)
                st=[p[0] for q in M[n]['st'] for a,p in zip(q,q[1:]) if p!='Z' and a!='Z' and abs(a[0]-p[0])<12 and abs(a[1]-p[1])>300]
                ov=x1-(x0+max(st)-min(p[0] for q in M[n]['st'] for p in q if p!='Z'))  # last stem centre relative to ink left (approx.)
                r=min(r,185-59-(ov-107))
            if 'iisign' in s and s!='iisign' or s=='shri':   # the ii eye hangs over the next letter
                low=max(p[0] for pl in poly(C) for p in pl if p[1]<(ymap(600) if ini else 600));r-=.6*max(0,x1-low)
            if n in('pulli-tamil',): l=-206-129;r=206-129
            if n=='uni25CC': l=r=56
        left[n]=l-x0;adv[n]=x1-x0+l+r
    digits=['zero','one','two','three','four','five','six','seven','eight','nine']
    dw=max(adv[d] for d in digits)
    for d in digits: left[d]+=(dw-adv[d])/2;adv[d]=dw
    # -------- UFO
    f=ufoLib2.Font();o=f.info;o.familyName='Sathiyam';o.styleName='Line';o.unitsPerEm=1000;o.versionMajor=1;o.versionMinor=0
    gs=json.load(open(SRC+'glyphset.json'));U={g['name']:g['unicode'] for g in gs}
    def add(n,C,w,dx):
        g=f.newGlyph(n);dx=int(round(dx));b1.draw(g.getPen(),[[(s[0],*((x+dx,y) for x,y in s[1:])) for s in c] for c in C]);g.width=int(round(w))
        if U.get(n):g.unicodes=[int(U[n],16)]
    nd=full.b1.tidy(full.b1.outline([[(0,45),(400,45),(400,655),(0,655),'Z'],[(130,470,30),(270,470,30),(270,340,30),(200,340),(200,265)]],[[150,250,150,250,200,130]],91),0)
    add('.notdef',nd,540,70)
    for n,w in(('space',SPACE),('uni200C',0),('uni200D',0)): add(n,[],w,0)
    order=[g['name'] for g in gs if g['name'] in geo]+sorted(n for n in geo if n not in U)
    for n in order: add(n,geo[n],adv[n],left[n])
    # -------- collision kerning (automatic; default glyphs only)
    names=[n for n in order if '-tamil' in n and '.h' not in n and n not in SYM];Y0,Y1,D=-450,1400,20;ny=(Y1-Y0)//D
    Lp=np.full((len(names),ny),1e5);Rp=np.full((len(names),ny),-1e5)
    for i,n in enumerate(names):
        for pl in poly(geo[n]):
            p=np.array(pl);p=np.r_[p,p[:1]]
            for a,b in zip(p,p[1:]):
                k=max(2,int(abs(b-a).max()/8)+1);q=a+(b-a)*np.linspace(0,1,k)[:,None];iy=np.clip(((q[:,1]-Y0)//D).astype(int),0,ny-1)
                np.minimum.at(Lp[i],iy,q[:,0]+left[n]);np.maximum.at(Rp[i],iy,q[:,0]+left[n])
    pad=lambda A,fn:fn.reduce([np.roll(A,s,1) for s in(-1,0,1)])
    Lraw=Lp;Lp=pad(Lp,np.minimum);W=np.array([adv[n] for n in names]);kern={}
    ini=np.array(['.init' in n for n in names])
    for i,n in enumerate(names):
        gap=((W[i]-Rp[i])[None]+(Lraw if '.init' in n else Lp)).min(1)   # under an enlarged head bar only true overlaps count
        for j in np.where((gap<38)&~ini)[0]:
            if names[j] in ALONE or n in ALONE:continue
            kern[(n,names[j])]=int(round(60-gap[j]))
    # -------- feature file
    ins=[g['inst'] for g in G];inits=[n for n in names if n.endswith('.init')]
    t=["# Sathiyam Line. Written by work/line/build_all.py.",
       "# calt: the ad enlarges the first letter of every word; ss02: the two header lines exactly as lettered.",
       "","lookup line_initials {",f"    ignore sub @TAMIL [{' '.join(n[:-5] for n in inits)}]';"]
    t+=[f"    sub {n[:-5]}' by {n};" for n in inits]+["} line_initials;",""]
    rules=[];ps=[]
    for line in(1,2):
        seq=[]
        for g in G:
            if g['line']!=line:continue
            seq.append((g['inst'],g['name']))
            if g['inst'] in('L1.04','L2.04'):seq.append((None,'space'))
        nm=lambda e,after:hn[e[0]] if after and e[0] else e[1]
        for i,e in enumerate(seq):
            if e[0] is None:continue
            n=e[1];h=hn[e[0]];lk='l_'+h.replace('-tamil','').replace('.','_')
            t.append(f"lookup {lk} {{ sub {n} by {h}; }} {lk};")
            pv=' '.join(nm(x,1) for x in seq[max(0,i-3):i]);nx=' '.join(nm(x,0) for x in seq[i+1:i+4])
            rules.append(f"    sub {pv} {n}' lookup {lk} {nx};")
        for a,b in zip(seq,seq[1:]):
            if b[0] is None or a[0] is None:continue
            ps.append((hn[a[0]],hn[b[0]],pos[b[0]][0]-pos[a[0]][2]-LS-RS))
        k=[i for i,e in enumerate(seq) if e[0] is None][0];a,b=seq[k-1][0],seq[k+1][0]
        ps.append((hn[a],'space',pos[b][0]-pos[a][2]-LS-RS-SPACE))
    t+=["","lookup line_as_lettered {",*rules,"} line_as_lettered;","","lookup line_hand_spacing {",*[f"    pos {a} {b} {round(v)};" for a,b,v in ps],"} line_hand_spacing;",
        "","feature calt { lookup line_initials; } calt;","feature ss02 { lookup line_as_lettered; lookup line_hand_spacing; } ss02;",""]
    open(fea,'w').write('\n'.join(t))
    f.kerning.update(kern)
    ys=[g.getBounds(f) for g in f if g.name in U or '.init' in g.name];ys=[y for y in ys if y];hi=max(y.yMax for y in ys);lo=min(y.yMin for y in ys);m=.05*(hi-lo)
    o.ascender=o.openTypeHheaAscender=o.openTypeOS2TypoAscender=o.openTypeOS2WinAscent=round(hi+m);o.descender=o.openTypeHheaDescender=o.openTypeOS2TypoDescender=round(lo-m);o.openTypeOS2WinDescent=round(m-lo)
    o.openTypeHheaLineGap=o.openTypeOS2TypoLineGap=0;o.xHeight=600;o.capHeight=700
    f.lib['public.glyphOrder']=['.notdef','space','uni200C','uni200D']+order
    f.save(path,overwrite=True)
    json.dump({n:d['mods'] for n,d in M.items()},open(H+'/modules.json','w'),ensure_ascii=False,indent=0)
    print('glyphs',len(f),'kern pairs',len(kern),'asc',o.ascender,'desc',o.descender,'extremes',lo,hi,'pts .h',{h:sum(len(c) for c in geo[h]) for h in hn.values()})
    from collections import Counter
    print(Counter(a for (a,b),v in kern.items()).most_common(40));print('max kern',max(kern.values()),sorted(kern.items(),key=lambda k:-k[1])[:5])
    return geo,kern,M
if __name__=='__main__': main(mode=sys.argv[1] if len(sys.argv)>1 else 'blur')
