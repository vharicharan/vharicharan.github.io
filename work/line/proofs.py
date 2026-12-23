import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../../tools']
import shape,cv2,numpy as np,json
F=shape.load(H+'/../../fonts/Sathiyam-Line.ttf');REF='/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf';RF=shape.load(REF)
def row(t,k=.09,W=2200,Hh=170,base=120,feat=None,f=F,x=20):
    g=f.shape(t,feat);c=f.render(g,k,(x,base),(Hh,W),0,2);return 255-(c*255).astype(np.uint8)
O=H+'/proofs/'
def lab(im,s): cv2.putText(im,s,(4,im.shape[0]-5),0,.38,90);return im
# (a) grid of all glyphs by name
def grid(names,fn,n,k,W,Hh,base):
    r=[]
    for a in names:
        gid={'name':a,'cluster':0}
        g=F.shape(' ');g=[dict(g[0],name=a)]
        if 'gid' in g[0]: g[0]['gid']=F.order.index(a)
        c=F.render(g,k,(22,base),(Hh,W),0,2);r.append(lab(255-(c*255).astype(np.uint8),a.replace('-tamil','')))
    r+=[np.full_like(r[0],255)]*(-len(r)%n);cv2.imwrite(fn,np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
nm=[n for n in F.order if n not in('space','uni200C','uni200D')]
reg=[n for n in nm if '.init' not in n and '.h' not in n];ini=[n for n in nm if n.endswith('.init')]
grid(reg,O+'a1_glyphs_regular.png',11,.085,235,170,115);grid(ini,O+'a2_glyphs_initial.png',10,.06,245,160,108)
C='கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ';S=['','்','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ']
rows=[row('  '.join(c+s for s in S),.06,2700,125,85,'ss03') for c in list(C)+['க்ஷ']]
cv2.imwrite(O+'b1_uyirmei_a.png',np.vstack(rows[:12]));cv2.imwrite(O+'b2_uyirmei_b.png',np.vstack(rows[12:]))
P=['அன்பான ரசிகர்களுக்கு எங்கள் வணக்கம்!','இந்தப் படத்தின் கதை, வசனம், பாடல்கள்','அனைத்தும் உங்கள் மனதைக் கவரும். சென்னை','மாநகரில் வெள்ளிக்கிழமை முதல் நடைபெறும்;','ஒவ்வொரு காட்சியும் புதுமை. ஊர் முழுதும் பேசும்','ஜெயகாந்தன் எழுதிய ஏழை மனிதனின் கதையே இது!','ஸ்ரீதர், பாலையா, சரவணா, நாகேஷ், மனோரமா','ஐந்து ரூபாய் 1964 ஆகஸ்டு 15 - (ஞாயிறு) 7:30?']
cv2.imwrite(O+'c1_text_initials_on.png',np.vstack([row(p,.055,2000,115,80) for p in P]));cv2.imwrite(O+'c2_text_initials_off.png',np.vstack([row(p,.055,2000,105,72,'ss03') for p in P]))
V=['அஆஇஈஉஊஎஏஐஒஓஔஃ','கஙசஜஞடணதநனபம','யரறலளழவஶஷஸஹக்ஷ','ஸ்ரீ ௐ கூ சூ டு டூ','ணு தூ நு லு றூ மு மூ','ழு ழூ பூ ஜு ஸூ டி டீ','௦௧௨௩௪௫௬௭௮௯','௰௱௲௳௴௵௶௷௸௹௺']
def pr(t):
    t2=' '.join(t) if ' ' not in t and t[-2:]!='க்ஷ' and len(t)>1 and all(not(0xbbe<=ord(c)<=0xbcd) for c in t) else t
    return np.vstack([row(t2,.09,1900,125,85,'ss03'),row(t2,.09,1900,125,85,None,RF)])
cv2.imwrite(O+'d1_vs_reference.png',np.vstack([pr(t) for t in V[:4]]));cv2.imwrite(O+'d2_vs_reference.png',np.vstack([pr(t) for t in V[4:]]))
