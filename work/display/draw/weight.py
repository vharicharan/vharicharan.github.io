"""Stroke width statistics: skeleton x distance transform, all glyphs rasterised at 0.25 px/unit."""
import sys,json;sys.path.insert(0,'.')
import numpy as np,ufoLib2,cv2
from scipy import ndimage as ni
from skimage.morphology import skeletonize
from kit import *
K=.25
def ink(g):
    b=g.bounds;w=int((b[2]-b[0])*K)+12;h=int((b[3]-b[1])*K)+12;m=np.zeros((h,w),np.uint8)
    f=lambda r:np.round(((np.array(r.coords)-[b[0],b[1]])*K+5.5)*16).astype(np.int32)
    P=[f(r) for q in(g.geoms if hasattr(g,'geoms') else [g]) for r in [q.exterior,*q.interiors]]
    cv2.fillPoly(m,P,1,shift=4);return m
def widths(g):
    m=np.pad(ink(g),2);d=ni.distance_transform_edt(m)
    s=skeletonize(m>0)
    # drop spurs running into corners and junction blobs: keep places where the width changes slowly along the skeleton
    nb=ni.convolve(s.astype(int),np.ones((3,3)),mode='constant')-1
    keep=s&~ni.binary_dilation(s&(nb>2),iterations=5)&~ni.binary_dilation(s&(nb==1),iterations=5)
    lo=ni.minimum_filter(np.where(s,d,1e9),7);hi=ni.maximum_filter(np.where(s,d,0),7)
    keep&=(hi-lo)<2.2
    return (2*d[keep]-1)/K
def cls(w):
    a=w[(w>=40)&(w<95)];b=w[(w>=115)&(w<190)];return np.median(a),np.median(b),len(a)/(len(a)+len(b)+1e-9)
if __name__=='__main__':
    u=ufoLib2.Font.open(ROOT+'/sources/Sathiyam-Display.ufo');p1=ufoLib2.Font.open(P1)
    geo=lambda f,n:evenodd([contour_pts(c) for c in f[n]])
    TR=[n+'-tamil' for n in 'i ta_usign ca ta_pulli ta_isign ya ma_pulli'.split()]
    low=lambda g:g
    tr=[widths(geo(p1,n)) for n in TR];W=np.concatenate(tr)
    names=[g['name'] for g in json.load(open(ROOT+'/sources/glyphset.json'))]
    skip=set(TR)|{'ma-tamil','pulli-tamil','.notdef','uni25CC'}
    dn=[n for n in names if n not in skip and len(u[n]) and (n.endswith('-tamil') or n.endswith('.old'))];la=[n for n in names if n not in skip and len(u[n]) and n not in dn]
    X={n:widths(geo(u,n)) for n in dn+la};D=np.concatenate([X[n] for n in dn]);Lw=np.concatenate([X[n] for n in la])
    q=[10,25,50,75,90]
    print('pct',q)
    for t,w in(('traced',W),('drawn Tamil',D),('Latin',Lw)):
        a,b,f=cls(w);print(f'{t:12s} pct {np.percentile(w,q).round()} thin median {a:.0f} thick median {b:.0f} thin share {f:.2f}  hist',np.histogram(w,[40,55,70,85,100,115,130,145,160,190])[0]*100//len(w))
    for n,w in zip(TR,tr):print('  ',n,[round(float(x),2) for x in cls(w)])
    if len(sys.argv)>1:
        for n in dn:
            a,b,f=cls(X[n]);print('  ',n,round(a),round(b),round(f,2))
