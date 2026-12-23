"""proof sheets from the built font -> work/poster/proofs/"""
import sys,os,json;sys.path.insert(0,'tools')
import uharfbuzz as hb,freetype,numpy as np
from PIL import Image,ImageDraw,ImageFont
P='work/poster/proofs/';F='fonts/Sathiyam-Poster.ttf';REF='/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf'
class Ft:
    def __init__(s,p):
        s.h=hb.Font(hb.Face(hb.Blob.from_file_path(p)));s.f=freetype.Face(p);s.u=s.h.face.upem
    def text(s,im,x,y,t,px,fill=0,feat=None,gid=None):
        s.f.set_pixel_sizes(0,px);q=px/s.u
        if gid is None:
            b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(s.h,b,feat or {});L=[(i.codepoint,p.x_offset,p.y_offset,p.x_advance) for i,p in zip(b.glyph_infos,b.glyph_positions)]
        else:L=[(gid,0,0,0)]
        for g,xo,yo,a in L:
            s.f.load_glyph(g,freetype.FT_LOAD_RENDER|freetype.FT_LOAD_NO_HINTING);bm=s.f.glyph.bitmap
            if bm.width and im is not None:
                A=np.array(bm.buffer,np.uint8).reshape(bm.rows,bm.pitch)[:,:bm.width]
                im.paste(fill,(round(x+xo*q)+s.f.glyph.bitmap_left,round(y-yo*q)-s.f.glyph.bitmap_top),Image.fromarray(A))
            x+=a*q
        return x
me=Ft(F);ref=Ft(REF);lab=ImageFont.load_default(12)
gs=json.load(open('sources/glyphset.json'))
def grid():
    n=[g for g in gs if g['name'] not in('space','uni200C','uni200D')];c=12;W,H=200,215
    im=Image.new('L',(W*c,H*((len(n)+c-1)//c)),255);d=ImageDraw.Draw(im)
    for k,g in enumerate(n):
        x,y=k%c*W,k//c*H;gid=me.f.get_name_index(g['name'].encode());me.f.set_pixel_sizes(0,125)
        me.f.load_glyph(gid,freetype.FT_LOAD_NO_SCALE);m=me.f.glyph.metrics;px=min(125,int(175000/max(1,m.width)))
        d.line([(x,y+135),(x+W,y+135)],fill=225)
        me.text(im,x+(W-m.width*px/1000)/2-m.horiBearingX*px/1000,y+135,'',px,gid=gid);d.text((x+3,y+H-15),g['name'],fill=110,font=lab)
    im.save(P+'a_grid.png')
C='கஙசஞடணதநபமயரலவழளறன'
VS=['','்','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ']
def table():
    B=list(C)+['ஜ','ஶ','ஷ','ஸ','ஹ','க்ஷ'];W=[0]*13
    for b in B:
        for j,v in enumerate(VS):W[j]=max(W[j],me.text(None,0,0,b+v,64)+22)
    im=Image.new('L',(int(sum(W)),112*len(B)),255)
    for i,b in enumerate(B):
        x=8
        for j,v in enumerate(VS):me.text(im,x,i*112+76,b+v,64);x+=W[j]
    im.save(P+'b_uyirmei.png')
T="""யாருக்காக அழுதான்? அவன் எங்கே போனான் என்று யாரும் கேட்கவில்லை. தமிழ் மொழி இனிமையானது; அதன் எழுத்துகள் அழகானவை. ஒவ்வொரு ஊரிலும் ஒரு கோவில், ஒரு குளம், ஒரு பெரிய மரம் இருக்கும். சென்னை நகரின் பழைய திரைப்பட விளம்பரங்களில் ஓவியர்கள் கையால் எழுதிய தலைப்புகள் இன்றும் நினைவில் நிற்கின்றன. ஐந்து கூடை மாம்பழம், ஆறு ஆடுகள், ஈரமான மண், உழவர் பாட்டு, ஔவையார் நூல். ஜெயகாந்தன், ஸ்ரீதர், நாகேஷ், மனோரமா நடித்த படம் 1966 ஆம் ஆண்டு வெளிவந்தது!"""
def wrap(px,w):
    L=[];c=''
    for x in T.split():
        t=(c+' '+x).strip()
        if me.text(None,0,0,t,px)>w:L.append(c);c=x
        else:c=t
    return L+[c]
def para():
    A=[(64,wrap(64,1560)),(30,wrap(30,1560))];H=sum(int(p*1.75)*len(l) for p,l in A)+60
    im=Image.new('RGB',(1600,H),(72,65,52));y=0
    for p,l in A:
        for t in l:
            me.text(im,20,y+int(p*1.15),t,p,fill=(222,188,143));y+=int(p*1.75)
        y+=30
    im.save(P+'c_text.png')
def cmpr():
    tr={'ta-tamil','ka-tamil','aasign-tamil','ra_usign-tamil','ka_pulli-tamil','a-tamil','llla_usign-tamil','nnna_pulli-tamil','nnna-tamil','question','ya-tamil'}
    n=[g for g in gs if g['name'] not in tr and g['description'].strip() and g['name'] not in('uni200C','uni200D')];c=9;W,H=280,170
    for part,s in enumerate((n[:108],n[108:])):
        im=Image.new('RGB',(W*c,H*((len(s)+c-1)//c)),'white');d=ImageDraw.Draw(im)
        for k,g in enumerate(s):
            x,y=k%c*W,k//c*H;t=g['description']
            for f,xx,col in((me,x+4,(0,0,0)),(ref,x+146,(190,60,40))):
                w=f.text(None,0,0,t,80);px=int(min(80,80*126/max(w,1)));f.text(im,xx,y+100,t,px,fill=col)
            d.text((x+3,y+H-15),g['name'],fill=(120,)*3,font=lab)
        im.save(P+f'd_structure_{part+1}.png')
grid();table();para();cmpr()
