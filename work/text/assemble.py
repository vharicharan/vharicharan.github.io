import pickle,json,sys,shutil,os
from table import *; from ink import ROOT; from fit import flat; import numpy as np
import ufoLib2; from ufoLib2.objects import Contour,Point
from collections import defaultdict
P=pickle.load(open('crops/trace.pkl','rb')); O,D,pos,SC=P['O'],P['D'],P['pos'],P['SC']
FAM={'c1':'a','c2':'a','c3':'a','c4':'a','s5':'s5','s6':'s6','b7':'b','p1':'p','fa':'fa','fb':'fb','st':'st','ch':'ch'}
PREF=['a','s6','p','b','s5','fb','ch','st','fa']
def primary(n): return min((FAM[t[0]] for t in D[n]),key=PREF.index)
SHIFT=json.load(open('shift.json')) if os.path.exists('shift.json') else {}
def altname(n,j): return f'{n}.alt{j+1}'
occ={}   # (line,index)->(base,j or None)
for n,I in D.items():
    for j,t in enumerate(I): occ[t[0],t[1]]=(n,j if len(I)>1 else None)
def pts(tr): return np.vstack([flat(s) for h,s,c in tr])
def band(tr):
    q=pts(tr); m=(q[:,1]>40)&(q[:,1]<560); q=q[m] if m.sum()>4 else q; return q[:,0].min(),q[:,0].max()
def ext(tr): q=pts(tr); return q[:,0].min(),q[:,0].max()
def tr_of(n,j): return O[(n,j)] if (n,j) in O else O[(n,None)]
# placed band extents per occurrence, in units of the line
def placed(L,i,alt=True):
    n,j=occ[L,i]; U=SC[FAM[L]][0]
    if j is None: px=pos[n][0][0]; tr=O[(n,None)]
    else:
        px=pos[n][j][0]
        tr=O[(n,j)]
        if not alt:
            # default outline at the registered position; s5 instances align centres (different canvas)
            d=O[(n,None)]; a,b=ext(d)
            if FAM[L]!=primary(n): c,e=ext(tr); off=(c+e)/2-(a+b)/2
            else: off=0
            return px*U+off,d
    return px*U,tr
rows=[];sp=[]
for L,(k,st,txt,gs) in LINES.items():
    prev=None;space=False
    for i,(n,l,p) in enumerate(gs):
        if n=='space': space=True; continue
        if prev is not None:
            x0,t0=placed(L,prev);x1,t1=placed(L,i); g=(x1+band(t1)[0])-(x0+band(t0)[1])
            (sp if space else rows).append((L,prev,i,g))
        prev=i;space=False
names=list(D); idx={n:i for i,n in enumerate(names)}; N=len(names)
A=[];b=[]
def fam(n): return 'p' if '.pictures' in n else 's' if '.small' in n else 'b' if '.bold' in n else 'a'
med={f:np.median([g for L,a,c,g in rows if fam(occ[L,a][0])==f]) for f in 'aspb'}
print('median in-word band gap (units)',{k:round(float(v),1) for k,v in med.items()})
for L,a,c,g in rows:
    w=.35 if L in LOW else 1.; g=g*w
    r=np.zeros(2*N); r[idx[occ[L,a][0]]*2+1]=w; r[idx[occ[L,c][0]]*2]=w; A.append(r);b.append(g)
for n in names:
    for s in(0,1): r=np.zeros(2*N); r[idx[n]*2+s]=.5; A.append(r); b.append(.5*med[fam(n)]/2)
S=np.linalg.lstsq(np.array(A),np.array(b),rcond=None)[0]
SB={n:(round(S[2*idx[n]]),round(S[2*idx[n]+1])) for n in names}
spg={f:[g-SB[occ[L,a][0]][1]-SB[occ[L,c][0]][0] for L,a,c,g in sp if fam(occ[L,a][0])==f] for f in 'asp'}
SPACE=int(round(np.median([g-SB[occ[L,a][0]][1]-SB[occ[L,c][0]][0] for L,a,c,g in sp if FAM[L]=='a']))); print('word spaces (units)',{k:[round(x) for x in v] for k,v in spg.items()},'space',SPACE)
# glyph building
from fontTools.pens.roundingPen import RoundingPen
import cv2
FIXED=[]
def pathops_in(o,q): return np.mean([cv2.pointPolygonTest(o.astype(np.float32).reshape(-1,1,2),(float(x),float(y)),False)>=0 for x,y in q])>.6
def rev(c):
    from fontTools.pens.pointPen import ReverseContourPointPen
    from ufoLib2.objects import Glyph
    t=Glyph('t'); c.drawPoints(ReverseContourPointPen(t.getPointPen())); c.points=t.contours[0].points
import pathops
import sys; sys.path.insert(0,'draw')
font=ufoLib2.Font(); info=font.info
info.familyName='Sathiyam';info.styleName='Text';info.unitsPerEm=1000
METR={}
def polyarea(segs): q=flat(segs); return .5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
def draw(name,tr,n):
    g=font.newGlyph(name); lo,hi=band(tr); lsb,rsb=SB[n]; dx=round(lsb-lo) ; 
    adv=round(hi+dx+rsb); g.width=adv; METR[name]=(dx,adv)
    for hole,segs,cor in tr:
        S=[[s[0]]+[np.array(p)+[dx,0] for p in s[1:]] for s in segs]
        ar=polyarea(S); 
        if (ar<0)!=bool(hole):   # want outer CCW(+), hole CW(-)
            S=[[s[0]]+s[1:][::-1] for s in S[::-1]]
        R=lambda p:(int(round(p[0])),int(round(p[1])))
        P=[]
        m=len(S)
        for q,s in enumerate(S):
            e=R(s[-1]); nx=S[(q+1)%m]
            din=np.array(s[-1])-np.array(s[-2]); dout=np.array(nx[2])-np.array(nx[1])
            an=abs(np.degrees(np.arctan2(din[0]*dout[1]-din[1]*dout[0],din@dout)))
            if s[0]=='c':
                P+= [Point(*R(s[2]),None),Point(*R(s[3]),None),Point(*e,'curve',smooth=an<6)]
            else: P.append(Point(*e,'line',smooth=an<6))
        g.appendContour(Contour(P))
    p=pathops.Path(); g.draw(p.getPen()); a0=abs(p.area); nb=len(list(p.contours))
    q=pathops.Path(); g.draw(q.getPen()); q.simplify(fix_winding=True,clockwise=False); na=len(list(q.contours))
    if nb!=na or abs(abs(q.area)-a0)>a0*.004:
        g.clearContours(); pen=RoundingPen(g.getPen())
        for c in q.contours:
            if abs(c.area)>150: c.draw(pen)
        FIXED.append(name)
        # winding: outer ccw, holes cw (by nesting)
        cs=list(g.contours); polys=[np.array([(x.x,x.y) for x in c.points if x.type]) for c in cs]
        for i,c in enumerate(cs):
            pt=polys[i][0]; dep=sum(1 for j,o in enumerate(polys) if j!=i and pathops_in(o,polys[i]))
            ar=.5*np.sum(polys[i][:,0]*np.roll(polys[i][:,1],-1)-np.roll(polys[i][:,0],-1)*polys[i][:,1])
            if (ar>0)!=(dep%2==0): rev(c)
MASTER=lambda n: not re.search(r'\.(small|bold|pictures)$',n)
import re
for n in names:
    if not MASTER(n): draw(n,O[(n,None)],n)
    if len(D[n])>1 or MASTER(n):
        for j in range(len(D[n])): draw(altname(n,j),tr_of(n,j) if len(D[n])>1 else O[(n,None)],n)
nd=font.newGlyph('.notdef'); nd.width=500
# low-res hyphen / one: clean bar on the measured box
def boxes(n): q=[flat(sg) for h,sg,c in O[(n,None)] if not h]; return [(p[:,0].min(),p[:,1].min(),p[:,0].max(),p[:,1].max()) for p in q]
def bar(n):
    x0,y0,x1,y1=boxes(n)[0]; g=font[n+'.alt1']; dx=METR[n+'.alt1'][0]; x0,x1=round(x0+dx),round(x1+dx); y0,y1=round(y0),round(y1)
    if n=='one': c=(x0+x1)/2; x0,x1=round(c-50),round(c+50)
    r=round(min(x1-x0,y1-y0)*.42); k=round(r*.55); g.clearContours()
    P=[(x1-r,y0,'line'),(x1-r+k,y0,None),(x1,y0+r-k,None),(x1,y0+r,'curve'),(x1,y1-r,'line'),(x1,y1-r+k,None),(x1-r+k,y1,None),(x1-r,y1,'curve'),(x0+r,y1,'line'),(x0+r-k,y1,None),(x0,y1-r+k,None),(x0,y1-r,'curve'),(x0,y0+r,'line'),(x0,y0+r-k,None),(x0+r-k,y0,None),(x0+r,y0,'curve')]
    g.appendContour(Contour([Point(x,y,t,smooth=t is not None) for x,y,t in P]))
for n in ('one','hyphen'): bar(n)
def used(L,i): n,j=occ[L,i]; return altname(n,j or 0) if MASTER(n) or j is not None else n
import master; CALT=master.build(font,LINES,occ,placed,band,FAM,METR)
SPACE=font['space'].width
# exact spacing of the lettered lines -> ss02 pos rules
POS=defaultdict(list)
for L,(k,st,txt,gs) in LINES.items():
    prev=None;space=False
    for i,(n,l,p) in enumerate(gs):
        if n=='space': space=True;continue
        if prev is not None:
            na,nc=used(L,prev),used(L,i); x0,_=placed(L,prev);x1,_=placed(L,i)
            kv=(x1-METR[nc][0])-(x0-METR[na][0])-METR[na][1]
            if space: POS['space',nc].append(kv-SPACE)
            else: POS[na,nc].append(kv)
        prev=i;space=False
for k,v in POS.items():
    if len(v)>1 and max(v)-min(v)>3: print('POS conflict',k,v)
POS={k:int(round(np.mean(v))) for k,v in POS.items()}; POS={k:v for k,v in POS.items() if abs(v)>=2}
b_=[g.getBounds(font) for g in font if len(g) and not re.search(r'\.(alt\d+|small|bold|pictures)',g.name)]; lo=min(b.yMin for b in b_);hi=max(b.yMax for b in b_); m=.05*(hi-lo)
info.ascender=info.openTypeHheaAscender=info.openTypeOS2TypoAscender=info.openTypeOS2WinAscent=round(hi+m)
info.descender=info.openTypeHheaDescender=info.openTypeOS2TypoDescender=round(lo-m); info.openTypeOS2WinDescent=-round(lo-m)
a_=[g.getBounds(font) for g in font if len(g)]; info.openTypeOS2WinAscent=max(info.openTypeOS2WinAscent,round(max(b.yMax for b in a_))); info.openTypeOS2WinDescent=max(info.openTypeOS2WinDescent,-round(min(b.yMin for b in a_)))
info.openTypeHheaLineGap=info.openTypeOS2TypoLineGap=0; info.xHeight=600; info.capHeight=600
print('extremes',lo,hi,'asc/desc',info.ascender,info.descender)
font.lib['public.glyphOrder']=['.notdef','space']+sorted(n for n in font.keys() if n not in('.notdef','space'))
out=ROOT+'/sources/Sathiyam-Text.ufo'; shutil.rmtree(out,ignore_errors=True); font.save(out)
# feature proposal ------------------------------------------------------------
F=['# Proposed additions for tools/features.py (Text style only; prune if glyphs absent).','# Generated by work/text/assemble.py']
cls=lambda n: '['+' '.join([n]+[altname(n,j) for j in range(len(D[n]))])+']' if n!='space' and (len(D[n])>1 or MASTER(n)) else n
seq={L:[('space' if g[0]=='space' else occ[L,i][0]) for i,g in enumerate(v[3])] for L,v in LINES.items()}
def ctxrules(Ls):
    R=[]
    for L in Ls:
        s=seq[L]
        for i,n in enumerate(s):
            if n=='space' or (len(D[n])<2 and not MASTER(n)): continue
            j=occ[L,i][1] or 0
            for size in range(1,12):
                best=None
                for bk in range(size+1):
                    fw=size-bk
                    if i-bk<0 or i+fw>=len(s): continue
                    c=s[i-bk:i+fw+1]; 
                    hits=sum(1 for M in Ls for q in range(len(seq[M])-size) if seq[M][q:q+size+1]==c)
                    if hits==1: best=(bk,fw); break
                if best: break
            if not best: print('NO UNIQUE CONTEXT',L,i,n); continue
            bk,fw=best
            R.append(f"    sub {' '.join(cls(x) for x in s[i-bk:i])} {n}' {' '.join(cls(x) for x in s[i+1:i+fw+1])} by {altname(n,j)};".replace('  ',' '))
    return R
def feature(tag,title,lookups): return [f'feature {tag} {{']+([f'    featureNames {{ name "{title}"; }};'] if title else [])+[f'    lookup {l};' for l in lookups]+[f'}} {tag};','']
SUF={'small':('ss04','Small credits cut'),'bold':('ss05','Bold names cut'),'pictures':('ss06','Pictures title cut')}
FL={'small':['s5','s6'],'bold':['b7'],'pictures':['p1','fa'],'':['c1','c2','c3','c4','fb','st','ch']}
F=['# Sathiyam Text: sub-design cuts and facsimile (generated by work/text/assemble.py)','# ss04 = Small credits cut, ss05 = Bold names cut, ss06 = Pictures title cut (selectable designs)','# ss02 = Facsimile: per-instance alternates and hand spacing; combine as ss02,ss04 etc.','']
for s_,(tag,title) in SUF.items():
    ns=[n for n in names if n.endswith('.'+s_)]
    F+=[f'lookup text_{s_} {{']+[f"    sub {n[:-len(s_)-1]} by {n};" for n in sorted(ns)]+[f'}} text_{s_};','']
fac=[]
for s_,Ls in FL.items():
    r=ctxrules(Ls)
    if r: nm='text_facsimile'+('_'+s_ if s_ else ''); F+=[f'lookup {nm} {{']+r+[f'}} {nm};','']; fac.append(nm)
F+=['lookup text_facsimile_spacing {']+[f'    pos {a} {b} {v};' for (a,b),v in sorted(POS.items())]+['} text_facsimile_spacing;','']
for s_,(tag,title) in SUF.items(): F+=feature(tag,title,[f'text_{s_}'])
F+=['lookup text_facsimile_kssa {']+[f"    sub ka_ssa{x}-tamil by ka_pulli-tamil ssa{x}-tamil;" for x in ('','_pulli','_isign','_iisign','_usign','_uusign')]+['} text_facsimile_kssa;','']
F+=feature('ss02','',fac+['text_facsimile_kssa','text_facsimile_spacing'])
# short tails after a descender. Defined after the ss02 lookups and keyed on master names only, so facsimile glyphs (.altN, cuts) are never touched
G_=defaultdict(list)
for n,ctx in CALT.items(): G_[tuple(ctx)].append(n)
F+=['# calt: ta / ra / rra take a short left tail when the preceding descender would collide with the long one']
F+=[f"@text_desc{i} = [{' '.join(c)}];" for i,c in enumerate(G_)]
F+=['lookup text_short_tails {']+[f"    sub @text_desc{i} {n}' by {n}.short;" for i,(c,ns) in enumerate(G_.items()) for n in ns]+['} text_short_tails;','','feature calt {','    lookup text_short_tails;','} calt;','']
open(ROOT+'/sources/features_text.fea','w').write('\n'.join(F))
print('self-touching outlines resolved:',FIXED)
json.dump({L:[('space' if g[0]=='space' else used(L,i)) for i,g in enumerate(v[3])] for L,v in LINES.items()},open('line_glyphs.json','w'),indent=1)
json.dump({n:dict(instances=[[t[0],t[1]] for t in D[n]]) for n in names},open('instances.json','w'),indent=1)
print(len(font),'glyphs')
