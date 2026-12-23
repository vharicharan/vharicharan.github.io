"""Ink coverage maps: colour projection, local bg/ink normalisation, upsampling."""
import cv2, numpy as np, os
from scipy import ndimage as ndi
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
UP=8; cv2.setNumThreads(1)
def coverage(name, roi=None, pre=0.6):
    im=cv2.imread(f'{ROOT}/sources/img/{name}').astype(np.float32)
    if roi: x0,y0,x1,y1=roi; im=im[y0:y1,x0:x1]
    g=im.mean(2); t,_=cv2.threshold(g.astype(np.uint8),0,255,cv2.THRESH_OTSU)
    ink=ndi.binary_erosion(g>t+10,iterations=1); bg=~ndi.binary_dilation(g>t-15,iterations=3)
    mi,mb=im[ink].mean(0),im[bg].mean(0)
    # LDA direction: background noise covariance whitens the ink-bg difference
    S=np.cov(im[bg].T)+np.cov(im[ink].T)+np.eye(3)*20
    w=np.linalg.solve(S,mi-mb); w=np.clip(w,0,None); w/=w.sum()
    p=(im*w).sum(2)
    p=ndi.gaussian_filter(p,pre)
    # local bg level
    def loc(m,s):
        a=ndi.gaussian_filter(np.where(m,p,0),s); b=ndi.gaussian_filter(m.astype(np.float32),s)
        glob=p[m].mean(); return (a+glob*1e-3)/(b+1e-3)
    B=loc(bg,25); 
    # local ink level = upper envelope along stroke cores
    core=(p==ndi.maximum_filter(p,3))&(p>t)
    I=loc(core,12)
    I=np.maximum(I,p[core].mean()*0.85)
    c=(p-B)/(I-B)
    info=dict(w=w.round(3).tolist(),ink=mi.round(1).tolist(),bg=mb.round(1).tolist(),snr=float((mi-mb)@w/p[bg].std()))
    return c,info
def up(c,k=UP):
    # pixel-centre-correct cubic upsample: output pixel (i) centre maps to (i+.5)/k-.5
    h,w=c.shape
    return cv2.resize(c.astype(np.float32),(w*k,h*k),interpolation=cv2.INTER_CUBIC)
