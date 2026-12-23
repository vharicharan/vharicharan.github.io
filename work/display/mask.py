"""Ink masks for display lines. ink(name, scale) -> float coverage field f (0 bg .. 1 ink) upsampled, crop origin (x0,y0)."""
import numpy as np, cv2, os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC={'hi':('01_title_idhu_sathiyam.png',(0,0,960,191)),
     'lo':('05_full_ad.jpg',(168,250,660,340)),
     'loT':('05_full_ad.jpg',(176,634,600,720))}
def load(n):
    f,(x0,y0,x1,y1)=SRC[n]
    im=cv2.imread(f'{R}/sources/img/{f}').astype(np.float32)
    return im[y0:y1,x0:x1],(x0,y0)
def proj(im):
    g=im@np.float32([.114,.587,.299])
    _,m=cv2.threshold(g.clip(0,255).astype(np.uint8),0,255,cv2.THRESH_OTSU)
    core=cv2.erode(m,np.ones((3,3)))>0; bgc=cv2.dilate(m,np.ones((7,7)))==0
    a=im[core]; b=im[bgc]
    # LDA direction
    S=np.cov(a.T)*len(a)+np.cov(b.T)*len(b)+np.eye(3)
    w=np.linalg.solve(S,a.mean(0)-b.mean(0)); 
    p=im@w; A=np.median(p[core]);B=np.median(p[bgc])
    return (p-B)/(A-B),w/np.abs(w).sum(),a.mean(0),b.mean(0),core,bgc
def field(n,s=8,sig=0.6):
    im,o=load(n); p,w,a,b,core,bg=proj(im.astype(np.float64))
    p=p.astype(np.float32)
    # local ink normalisation: smooth local ink level
    def loc(mask,fallback):
        k=(0,0);sg=25
        num=cv2.GaussianBlur(p*mask.astype(np.float32),k,sg);den=cv2.GaussianBlur(mask.astype(np.float32),k,sg)
        return np.where(den>1e-3,(num+fallback*1e-2)/(den+1e-2),fallback)
    I=loc(core,1.);B=loc(bg,0.)
    p=(p-B)/(I-B)
    u=cv2.resize(p.astype(np.float32),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    u=cv2.GaussianBlur(u,(0,0),sig*s)
    return u,o,(w,a,b,p[core].std(),p[bg].std())
if __name__=='__main__':
    for n in SRC:
        u,o,i=field(n); print(n,u.shape,o,i)
        im,_=load(n)
        cv2.imwrite(f'{R}/work/display/{n}_up.png',cv2.resize(im,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC))
        cv2.imwrite(f'{R}/work/display/{n}_mask.png',((u>.5)*255).astype(np.uint8))
