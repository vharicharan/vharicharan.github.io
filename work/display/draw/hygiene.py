import sys;sys.path.insert(0,'.')
import numpy as np,ufoLib2,os
from kit import *
from shapely.validation import explain_validity
u=ufoLib2.Font.open(ROOT+'/sources/Sathiyam-Display.ufo');p1=ufoLib2.Font.open(P1)
bad=[];mn=[]
for g in u:
    P=[contour_pts(c,40) for c in g]
    if not P and g.name not in('space','uni200C','uni200D'):bad.append((g.name,'EMPTY'))
    pg=[Polygon(p) for p in P]
    for i,a in enumerate(pg):
        if not a.is_valid:bad.append((g.name,'selfx',i,[tuple(np.round(x)) for x in [np.array(explain_validity(a).split('[')[1][:-1].split(),float)]]))
        for b in pg[i+1:]:
            if a.exterior.crosses(b.exterior):bad.append((g.name,'cross'))
    for c in g:
        pts=c.points;on=[(p.x,p.y) for p in pts if p.segmentType];n=len(on)
        sh=[round(np.hypot(on[k][0]-on[k-1][0],on[k][1]-on[k-1][1]),1) for k in range(n)]
        if n>3 and min(sh)<4:bad.append((g.name,'short',min(sh),on[int(np.argmin(sh))]))
        a=np.array(contour_pts(c,40));s=.5*np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1])
        if any(p.x!=int(p.x) or p.y!=int(p.y) for p in pts):bad.append((g.name,'nonint'))
print(len(bad));[print(b) for b in bad[:60]]
