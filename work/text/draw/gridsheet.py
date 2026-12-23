import sys,cv2,numpy as np
from fontTools.pens.freetypePen import FreeTypePen
from fontTools.misc.transform import Transform
def raster(gs,name,s,x0,y0,W,H):
    p=FreeTypePen(gs); gs[name].draw(p); return p.array(width=W,height=H,transform=Transform(s,0,0,s,-x0*s,-y0*s),contain=False)
def tile(gs,name,label,x0,x1,y0,y1,s,extra=None):
    W,H=int((x1-x0)*s),int((y1-y0)*s); a=raster(gs,name,s,x0,y0,W,H)
    v=np.repeat((255-a*110)[...,None],3,2).astype(np.uint8)
    for x in range(int(np.ceil(x0/50)*50),int(x1),50):
        X=int((x-x0)*s); cv2.line(v,(X,0),(X,H),(215,215,235) if x%100 else (150,150,230),1)
        if x%100==0: cv2.putText(v,str(x),(X+1,H-3),0,.33,(0,0,200),1)
    for y in range(int(np.ceil(y0/50)*50),int(y1),50):
        Y=H-int((y-y0)*s); cv2.line(v,(0,Y),(W,Y),(215,215,235) if y%100 else ((150,150,230) if y not in(0,600) else (200,90,0)),1)
        if y%100==0: cv2.putText(v,str(y),(1,Y-1),0,.33,(0,120,0),1)
    cv2.putText(v,label,(26,13),0,.45,(0,0,0),1); return cv2.copyMakeBorder(v,0,4,0,6,cv2.BORDER_CONSTANT,value=(0,0,0))
def sheet(T,fn,W=1900):
    rows=[];cur=[];w=0
    for t in T:
        if w+t.shape[1]>W and cur: rows.append(cur);cur=[];w=0
        cur.append(t);w+=t.shape[1]
    rows.append(cur);R=[]
    for r in rows:
        h=max(t.shape[0] for t in r); z=np.hstack([cv2.copyMakeBorder(t,0,h-t.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in r]); R.append(cv2.copyMakeBorder(z,0,0,0,max(0,W-z.shape[1]),cv2.BORDER_CONSTANT,value=(255,255,255)))
    cv2.imwrite(fn,np.vstack(R))
