from ink import *; from table import *
from skimage.measure import label
from scipy.ndimage import gaussian_filter as G
SRC={'c':'03_credits.png','p':'02_saravana_pictures.png'}
_c={}
def deconv(c,s=1.4,n=3,a=.8,f=.7):
    x=c.copy()
    for _ in range(n): x=x+a*(c-G(x,s))
    return G(x,f)
def maps(k):
    if k not in _c:
        if k in LOW:
            from low import lowmap
            c,i=lowmap(k); u=up(c); lab=label(u>.5,connectivity=1); d=up(deconv(c,1.1,3,.8,.45))
            if k=='fa':   # join the hairline break in the under-sweep of the joined aa form
                yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]]
                for t in np.linspace(0,1,9): d=np.maximum(d,.85*np.exp(-(((xx+.5)/8-(82.3+1.6*t))**2+((yy+.5)/8-(30.5+3.9*t))**2)/(2*.75**2)))
            yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]]; xx=(xx+.5)/8;yy=(yy+.5)/8
            for (x,y,r) in FILLS[k]: d=np.maximum(d,.85*np.exp(-((xx-x)**2+(yy-y)**2)/(2*(r*.92)**2)))
            for (x,y,r) in CUTS.get(k,[]): d=d-.45*np.exp(-((xx-x)**2+(yy-y)**2)/(2*(r*.92)**2))
            _c[k]=(c,u,d.astype(np.float32),lab); return _c[k]
        c,i=coverage(SRC[k]); u=up(c)
        T0=8; cp=np.pad(c,((T0,0),(0,0))); 
        for j in range(1,T0+1): cp[T0-j]=np.clip(c[0]-.3*j,0,None)
        d=up(deconv(cp))[T0*8:]; yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]]; xx=(xx+.5)/8;yy=(yy+.5)/8
        for (x,y,r) in EYES[k]:
            v=d[int(y*8),int(x*8)]; print('eye',k,x,y,'raw %.2f'%u[int(y*8),int(x*8)],'deconv %.2f'%v) ; d-=max(v-.2,0)*np.exp(-((xx-x)**2+(yy-y)**2)/(2*(r*.75)**2))
        for (x,y,r) in FILLS[k]:
            d=np.maximum(d,.9*np.exp(-((xx-x)**2+(yy-y)**2)/(2*(r*.92)**2)))
        d=d.astype(np.float32)
        lab=label(u>.5,connectivity=1)
        _c[k]=(c,u,d,lab)
    return _c[k]
def polymask(poly,shape):
    m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.round(np.array(poly)*UP).astype(np.int32)],1); return m>0
def instance(k,labs,poly,which='d',pad=4):
    """returns (gray patch 8x, x0,y0 px of the patch origin) with everything not belonging to the glyph suppressed"""
    c,u,d,lab=maps(k); m=np.isin(lab,labs)
    if poly is not None: m&=polymask(poly,m.shape)
    ys,xs=np.where(m); x0,x1=xs.min()//8-pad,xs.max()//8+pad+1; y0,y1=ys.min()//8-pad,ys.max()//8+pad+1
    x0=max(x0,0);y0=max(y0,0); y1=min(y1,c.shape[0]);x1=min(x1,c.shape[1])
    sl=np.s_[y0*8:y1*8,x0*8:x1*8]
    src=(d if which=='d' else u)[sl]; own=m[sl]; oth=(lab[sl]>0)&~own
    # voronoi: pixel nearer to other ink than to own ink is masked
    do=ndi.distance_transform_edt(~own); de=ndi.distance_transform_edt(~oth) if oth.any() else np.full(own.shape,1e9)
    a=np.where((do<=de)&(do<24),src,0.)
    if poly is not None: 
        pm=polymask(poly,m.shape)[sl]; a=np.where(pm|(do>0),a,0); a=np.where(~pm&(do<8),0,a)
    return a.astype(np.float32),x0,y0,own
