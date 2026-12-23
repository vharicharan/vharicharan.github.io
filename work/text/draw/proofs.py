import sys,os; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/..'); sys.path[:0]=[H,'.','../../tools']
import shape,cv2,numpy as np
F=shape.load('../../fonts/Sathiyam-Text.ttf'); RF=shape.load('/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf'); K=600/RF.bounds(RF.shape('ப'))[3]
BG,INK=np.array([72,64,50][::-1])*1.,np.array([184,161,130][::-1])*1.   # BGR: ad background / ink
def cov(t,k,W,Hh,base,feat=None,f=F,x=20,g=None): g=g or f.shape(t,feat); return f.render(g,k,(x,base),(Hh,W),0,3)
bw=lambda c:255-(c*235).astype(np.uint8)
def grid(names,fn,n=11,k=.085,W=170,Hh=160,base=108):
    r=[]
    for a in names:
        g=[dict(F.shape(' ')[0],name=a)]
        if 'gid' in g[0]: g[0]['gid']=F.order.index(a)
        b=F.bounds(g); x=6-(b[0]*k if b else 0); w=W if not b or (b[2]-b[0])*k<W-8 else W
        kk=k if not b else min(k,(W-12)/max(b[2]-b[0],1)); c=bw(F.render(g,kk,(6-(b[0]*kk if b else 0),base),(Hh,W),0,3)); cv2.putText(c,a.replace('-tamil',''),(2,Hh-5),0,.33,60,1); r.append(c)
    while len(r)%n: r.append(np.full((Hh,W),255,np.uint8))
    cv2.imwrite(fn,np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
import json; NM=[e['name'] for e in json.load(open('../../sources/glyphset.json')) if e['name'] not in('space','uni200C','uni200D')]
if __name__=='__main__':
    grid(NM[:115],'proofs/a1_glyphs.png');grid(NM[115:],'proofs/a2_glyphs.png')
    C=list('கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ')+['க்ஷ'];S=['','்','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ']
    rows=[]
    for c in C:
        cells=[bw(cov(c+s,.055,w,112,74,x=8)) for s,w in zip(S,[90,90,115,100,105,115,140,130,125,140,150,150,170])]; rows.append(np.hstack(cells))
    cv2.imwrite('proofs/b1_uyirmei.png',np.vstack(rows[:12]));cv2.imwrite('proofs/b2_uyirmei.png',np.vstack(rows[12:]))
    T_=['அன்பான ரசிகர்களுக்கு எங்கள் வணக்கம்! இந்தப் படத்தின் கதை, வசனம்,','பாடல்கள் அனைத்தும் உங்கள் மனதைக் கவரும். சென்னை மாநகரில்','வெள்ளிக்கிழமை முதல் நடைபெறும் ஒவ்வொரு காட்சியும் புதுமை.','ஜெயகாந்தன் எழுதிய ஏழை மனிதனின் கதையே இது! ஊர் முழுதும்','பேசும் பாலையா, சரவணா, நாகேஷ், மனோரமா; இசை: ஞானம், ஔவை.','ஐந்து ரூபாய் 1964 ஆகஸ்டு 15 - (ஞாயிறு) மாலை 7:30 மணிக்கு?','ஒரு கூட்டுக் குடும்பத்தின் அழகிய உறவுகளைச் சொல்லும் ஸ்ரீதர் படம்.']
    def para(k,W,lh,fn):
        im=np.vstack([cov(t,k,W,lh,int(lh*.66)) for t in T_]); im=(BG*(1-im[...,None])+INK*im[...,None]).astype(np.uint8); cv2.imwrite(fn,im)
    para(.045,1900,84,'proofs/c1_paragraph_large.png');para(.024,1040,45,'proofs/c2_paragraph_small.png')
    V=['அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ ஃ','ங ஞ ட ற ல ள ழ ஶ ஹ க்ஷ ஸ்ரீ','கி கீ கு கூ ஙு ஙூ சு சூ ஞு ஞூ டி டீ டு டூ','ணு ணூ து தூ நு நூ பு பூ மு மூ யு யூ','ரு ரூ லு லூ வு வூ ழு ழூ ளு ளூ று றூ னு னூ','௦ ௧ ௨ ௩ ௪ ௫ ௬ ௭ ௮ ௯ ௰ ௱ ௲','௳ ௴ ௵ ௶ ௷ ௸ ௹ ௺ ௐ ஜு ஸூ ஷு']
    def pr(t): return np.vstack([bw(cov(t,.08,1750,135,88)),bw(cov(t,.08*K,1750,135,88,f=RF))])
    cv2.imwrite('proofs/d1_vs_reference.png',np.vstack([pr(t) for t in V[:4]]));cv2.imwrite('proofs/d2_vs_reference.png',np.vstack([pr(t) for t in V[4:]]))
    os.system('python3 draw/ov.py > proofs/e_instance_distances.txt; cp crops/ov.png proofs/e_master_over_scan_instances.png')
    old=['ணா றா னா ணை லை ளை னை ணோ றோ னோ','சென்னை பாலையா சரவணா மனோரமா வணிகர்']; cv2.imwrite('proofs/f_old_orthography.png',np.vstack([bw(cov(t,.07,1750,120,78,ft)) for t in old for ft in (None,'ss01')]))
    cut=[('கதை: ஜெயகாந்தன் பாமுழி','ss04'),('ஸ்ரீதர் கமலா','ss05'),('சரவணா பிக்சர்ஸ் மழை','ss06')]; cv2.imwrite('proofs/g_cuts_fallback.png',np.vstack([bw(cov(t,.07,1500,125,82,f)) for t,f in cut]))
