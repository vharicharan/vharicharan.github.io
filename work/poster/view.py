"""view.py UFO out.png names... : render glyphs with names, with guide lines (raw outlines, no build)"""
import sys,ufoLib2,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
def polys(f,g,n=10):
    p=DecomposingRecordingPen(f);g.draw(p);out=[];cur=[]
    for op,a in p.value:
        if op=='moveTo':cur=[a[0]]
        elif op=='lineTo':cur.append(a[0])
        elif op=='curveTo':
            s=np.array((cur[-1],)+tuple(a),float);t=(np.arange(n)+1)[:,None]/n
            cur+=[tuple(q) for q in ((1-t)**3*s[0]+3*(1-t)**2*t*s[1]+3*(1-t)*t*t*s[2]+t**3*s[3])]
        else: out.append(np.array(cur,float));
    return out
def raster(P,ox,oy,s,W,H,SS=4):
    """nonzero fill"""
    acc=np.zeros((H*SS,W*SS),np.int16)
    for q in P:
        a=.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
        m=np.zeros((H*SS,W*SS),np.uint8)
        pts=np.round(np.c_[(ox+q[:,0]*s)*SS,(oy-q[:,1]*s)*SS]*16).astype(np.int32)
        cv2.fillPoly(m,[pts],1,shift=4);acc+=m.astype(np.int16)*(1 if a>0 else -1)
    return cv2.resize(((acc>0)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA)
def sheet(f,names,out,s=.2,cols=8,asc=1150,desc=450,minw=0,label=True):
    H=int((asc+desc)*s)+16;x=0;rows=[[]];
    cw=max([minw]+[int(((f[n].getBounds(f) and max(f[n].getBounds(f).xMax,f[n].width)) or f[n].width)*s)+24 for n in names if n in f])
    R=(len(names)+cols-1)//cols
    im=Image.new('L',(cw*cols,H*R),255);d=ImageDraw.Draw(im);ft=ImageFont.load_default(11)
    for k,n in enumerate(names):
        cx,cy=(k%cols)*cw,(k//cols)*H;by=cy+int(asc*s)
        for y in(0,600):d.line([(cx,by-y*s),(cx+cw,by-y*s)],fill=205)
        if n in f:
            m=raster(polys(f,f[n]),12,asc*s,s,cw,H);im.paste(0,(cx,cy),Image.fromarray(m))
        if label:d.text((cx+3,cy+H-14),n.replace('-tamil',''),fill=90,font=ft)
    im.save(out)
if __name__=='__main__':
    f=ufoLib2.Font.open(sys.argv[1]);sheet(f,sys.argv[3:],sys.argv[2],s=.33,cols=4)
