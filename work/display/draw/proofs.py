import sys,json;sys.path.insert(0,'tools');sys.path.insert(0,'/home/user/vharicharan.github.io/tools')
import shape,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/user/vharicharan.github.io/';D=R+'work/display/proofs/'
f=shape.load(R+'fonts/Sathiyam-Display.ttf');rf=shape.load('/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf')
sm=ImageFont.load_default(11)
def one(font,t,k,im,x,base,maxw=None):
    g=font.shape(t) if isinstance(t,str) else t;b=font.bounds(g)
    if b is None:return sum(q['advance'] for q in g)*k
    kk=min(k,maxw/(b[2]-b[0])) if maxw else k
    m=font.render(g,kk,(x-(b[0]*kk if maxw else 0),base),im.shape,supersample=2);np.minimum(im,255*(1-m),out=im)
    return sum(q['advance'] for q in g)*kk
def save(im,p,labels=()):
    I=Image.fromarray(im.astype(np.uint8));d=ImageDraw.Draw(I)
    for x,y,s in labels:d.text((x,y),s,font=sm,fill=110)
    I.save(D+p)
def text_of(e):return chr(int(e['unicode'],16)) if e['unicode'] else None
gs=json.load(open(R+'sources/glyphset.json'))
def gid(font,n):
    g=font.shape('க')[0];h=dict(g);return n
def grid():
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import RecordingPen
    sys.path.insert(0,R+'work/display/draw');import kit,ufoLib2
    from build import ras
    u=ufoLib2.Font.open(R+'sources/Sathiyam-Display.ufo')
    ns=[e['name'] for e in gs if len(u[e['name']])]+[n for n in u.keys() if n.endswith('.h1')]
    for page in range(3):
        N=ns[page*80:(page+1)*80];im=np.full((150*8,1500),255,np.uint8);lab=[]
        for i,n in enumerate(N):
            g=kit.evenodd([kit.contour_pts(c) for c in u[n]]);b=g.bounds;kk=min(.1,138/(b[2]-b[0]));x,y=i%10*150,i//10*150
            ras(g,kk,x+5-b[0]*kk,y+98,im);lab.append((x+4,y+136,n.replace('-tamil','')))
        save(im,f'a_grid_{page+1}.png',lab)
C='க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன ஜ ஶ ஷ ஸ ஹ க்ஷ'.split();V=['','்','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ']
def table():
    for p,cs in((1,C[:9]),(2,C[9:18]),(3,C[18:])):
        im=np.full((112*len(cs),13*118),255.,np.float32)
        for r,c in enumerate(cs):
            for k,v in enumerate(V):one(f,c+v,.075,im,k*118+5,r*112+74,108)
        save(im,f'b_syllables_{p}.png')
P=['இது சத்தியம் யாருக்காக அழுதான்','சரவணா பிக்சர்ஸ் சிவாஜி கணேசன்','தமிழ் மொழி மிகவும் பழமையான மொழி.','நாகேஷ், மனோரமா, பாலையா, சாவித்திரி','எங்கள் காணிக்கைகள்! ரசிகப் பெருமக்களுக்கு','பூத்து முழங்கு ஞாயிறு வீடு கூட்டம் 1964?','ஸ்ரீதர் டைரக்ஷன்: ஜெயகாந்தன் ௧௨௩','ஒளவை ஆடும் ஊஞ்சல் ஐந்து ஓடம் ஏணி ஈட்டி']
PARA='தமிழ் மொழி மிகவும் பழமையான மொழிகளில் ஒன்று. சென்னை நகரில் வாழும் ஓவியர் ஒருவர், பூத்துக் குலுங்கும் மரங்களையும் கடற்கரையில் விளையாடும் குழந்தைகளையும் வண்ணங்களால் தீட்டினார். ஞாயிற்றுக்கிழமை மாலை, சாவித்திரி அவரிடம் கேட்டாள்: இந்த ஊஞ்சல் யாருடையது? அவர் சிரித்துக்கொண்டே, எல்லோருக்கும் உரியது என்றார். ஜன்னல் ஓரம் நின்ற வீணை மெல்ல ஒலித்தது; தூரத்தில் ஒரு ரயில் கூவியது. அணை, மலை, ஆறு, வானம் எல்லாம் அந்தப் படத்தில் இருந்தன (1964).'
def setp(im,txt,k,x0,y,lead,wmax):
    sp=one(f,'அ அ',k,np.full((4,4),255.,np.float32),0,0)-2*one(f,'அ',k,np.full((4,4),255.,np.float32),0,0);x=x0
    for w in txt.split():
        adv=one(f,w,k,np.full((4,4),255.,np.float32),0,0)
        if x+adv>x0+wmax:x=x0;y+=lead
        one(f,w,k,im,x,y);x+=adv+sp
    return y+lead
def para():
    im=np.full((1500,1500),255.,np.float32);y=60
    for l in P[:2]:one(f,l,.0665,im,20,y+15);y+=100
    y=setp(im,PARA,.05,20,y,74,1450);y=setp(im,PARA,.03,20,y+10,46,1450)
    save(im[:int(y)],'c_text.png')
def extra():
    import ufoLib2,os
    sys.path.insert(0,R+'work/display/draw');import kit
    from build import ras
    tx=ufoLib2.Font.open(R+'sources/Sathiyam-Text.ufo') if os.path.exists(R+'sources/Sathiyam-Text.ufo') else {}
    O=[('nna_aasign','ணா'),('rra_aasign','றா'),('nnna_aasign','னா'),('nna_aisign','ணை'),('la_aisign','லை'),('lla_aisign','ளை'),('nnna_aisign','னை')]
    im=np.full((7*150+8*150,1500),255.,np.float32);lab=[(10,2,'drawn (Display)'),(290,2,'reference font: modern form'),(560,2,'Text style trace from the ad, where one exists')]
    for i,(n,t) in enumerate(O):
        y=i*150+100;one(f,t,.1,im,10,y,250);one(rf,t,.1,im,290,y,230);g=n+'-tamil.old'
        m=np.full(im.shape,255,np.uint8)
        if g in tx and len(tx[g]):
            G=kit.evenodd([kit.contour_pts(c) for c in tx[g]]);b=G.bounds;k=min(.1,250/(b[2]-b[0]));ras(G,k,560-b[0]*k,y,m);im[:]=np.minimum(im,m)
        lab.append((10,y+36,g))
    L=[(e['name'],text_of(e)) for e in gs if e['unicode'] and not e['name'].endswith('-tamil') and not e['name'].startswith('uni200') and e['name']!='space']
    from fontTools.ttLib import TTFont
    cm=TTFont('/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf').getBestCmap()
    for i,(n,t) in enumerate(L):
        x,y=i%9*166,1050+i//9*150+100;one(f,t,.09,im,x+4,y,80)
        if ord(t) in cm:one(rf,t,.09,im,x+94,y,64)
        else:lab.append((x+94,y-20,'(not in ref)'))
        lab.append((x+4,y+36,n))
    save(im[:1050+((len(L)+8)//9)*150],'d_vs_reference_5.png',lab)
def cmpref():
    L=[(e['name'],e) for e in gs];items=[]
    SG=dict(pulli='்',isign='ி',iisign='ீ',usign='ு',uusign='ூ',aasign='ா',aisign='ை')
    base={e['name'].replace('-tamil',''):text_of(e) for e in gs if e['unicode'] and e['name'].endswith('-tamil')};base['ka_ssa']='க்ஷ'
    for n,_ in L:
        s=n.replace('-tamil','').replace('.old','')
        if s in base:items.append((n,('◌'+base[s]) if 'sign' in s or s in('pulli','anusvara','aulengthmark') else base[s]))
        elif '_' in s and n.endswith('-tamil'):
            a,b=s.rsplit('_',1)
            if a in base and b in SG:items.append((n,base[a]+SG[b]))
    items.append(('shri','ஸ்ரீ'))
    for p in range((len(items)+53)//54):
        I=items[p*54:(p+1)*54];im=np.full((6*150,9*166),255.,np.float32);lab=[]
        for i,(n,t) in enumerate(I):
            x,y=i%9*166,i//9*150;one(f,t,.075,im,x+4,y+92,84);one(rf,t,.075,im,x+94,y+92,62);lab.append((x+4,y+134,n.replace('-tamil','')))
        save(im,f'd_vs_reference_{p+1}.png',lab)
for w in(sys.argv[1:] or ['grid','table','para','cmpref','extra']):globals()[w]()
