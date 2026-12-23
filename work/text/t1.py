import sys,time; from reg import *; from fit import *; from refine import refine
from skimage.measure import find_contours
HS=1
def outline(gray,px=1.0,minpx=1.5,th=.5):
    cs=[]
    for c in find_contours(np.pad(gray,2),th):
        if len(c)<8 or not np.allclose(c[0],c[-1]): continue
        P=np.c_[c[:,1]-2+.5,c[:,0]-2+.5]/8.   # px from canvas origin, y down
        A=.5*np.sum(P[:-1,0]*P[1:,1]-P[1:,0]*P[:-1,1])
        if abs(A)<minpx: continue
        g=gray; hole=A*HS<0
        cs.append((P,hole))
    return cs
if __name__=='__main__':
    D=group(); tiles=[]
    for n in sys.argv[1:]:
        ref,R,pos=average(D[n]); t=time.time()
        s=12; H,W=ref.shape
        v=cv2.cvtColor((np.clip(cv2.resize(ref,None,fx=s/8,fy=s/8),0,1.2)*130).astype(np.uint8),cv2.COLOR_GRAY2BGR); tot=0
        for P,hole in outline(ref,th=.45):
            segs,cor=refine(P,1.,hole=hole); tot+=len(segs)
            f=flat(segs); cv2.polylines(v,[np.round(P*s*16).astype(np.int32)],True,(0,0,255),1,cv2.LINE_AA,4)
            cv2.polylines(v,[np.round(f*s*16).astype(np.int32)],True,(0,255,0),1,cv2.LINE_AA,4)
            for sg,c in zip(segs,cor):
                p=tuple(int(q) for q in sg[1]*s); cv2.circle(v,p,4,(0,255,255) if c else (255,160,0),-1)
                if sg[0]=='c':
                    for a,b in ((1,2),(4,3)): cv2.line(v,tuple(int(q) for q in sg[a]*s),tuple(int(q) for q in sg[b]*s),(255,100,255),1)
        cv2.putText(v,f'{n} {tot}',(5,18),0,.5,(255,255,255),1); print(n,tot,'%.1fs'%(time.time()-t)); tiles.append(v[20:])
    H=max(t.shape[0] for t in tiles); row=np.hstack([np.pad(t,((0,H-t.shape[0]),(0,6),(0,0))) for t in tiles]); cv2.imwrite('crops/fit.png',row)
