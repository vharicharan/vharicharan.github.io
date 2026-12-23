import ufoLib2,cv2,numpy as np,sys
from fontTools.pens.recordingPen import DecomposingRecordingPen
f=ufoLib2.Font.open('../../sources/Sathiyam-Text.ufo'); pat=sys.argv[1]; s=float(sys.argv[2]) if len(sys.argv)>2 else .3
import re
T=[]
from fontTools.pens.freetypePen import FreeTypePen
for g in sorted(f,key=lambda g:g.name):
    if not re.search(pat,g.name) or not len(g): continue
    b=g.getBounds(f); w=int((b.xMax-b.xMin)*s)+30; p=FreeTypePen(f); g.draw(p); a=p.array(width=w/s,height=1500,transform=(1,0,0,1,15/s-b.xMin,450)) if False else None
    W=int((b.xMax-b.xMin)*s)+30;H=int(1450*s)
    from fontTools.misc.transform import Transform
    a=p.array(width=W,height=H,transform=Transform(s,0,0,s,15-b.xMin*s,430*s),contain=False)
    v=np.repeat((255-a*225).astype(np.uint8)[...,None],3,2).copy(); y0=H-int(430*s);cv2.line(v,(0,y0),(W,y0),(200,160,90),1);y1=int(H-1030*s);cv2.line(v,(0,y1),(W,y1),(200,160,90),1)
    if len(sys.argv)>4:
        for c in g:
            for q in c.points:
                x=int(15+(q.x-b.xMin)*s);y=int(H-(430+q.y)*s)
                cv2.circle(v,(x,y),2 if q.type is None else 4,(0,0,255) if q.type is None else ((0,160,0) if q.smooth else (255,0,0)),-1)
    cv2.putText(v,g.name.replace('-tamil',''),(3,12),0,.38,(0,0,200),1); T.append(v)
rows=[];cur=[];w=0
for t in T:
    if w+t.shape[1]>1900: rows.append(cur);cur=[];w=0
    cur.append(t);w+=t.shape[1]
rows.append(cur); M=max(sum(t.shape[1] for t in r) for r in rows)
cv2.imwrite(sys.argv[3],np.vstack([np.pad(np.hstack(r),((0,0),(0,M-sum(t.shape[1] for t in r)),(0,0)),constant_values=255) for r in rows]))
