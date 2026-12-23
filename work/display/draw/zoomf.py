import sys;sys.path.insert(0,'/home/user/vharicharan.github.io/tools');sys.path.insert(0,'.')
import kit,ufoLib2,cv2,numpy as np
from build import ras
u=ufoLib2.Font.open(kit.ROOT+'/sources/Sathiyam-Display.ufo')
ns=sys.argv[2:];im=np.full((330*((len(ns)+3)//4),1480),255,np.uint8);pts=[]
for i,n in enumerate(ns):
    n=n if n in u else n+'-tamil' if n+'-tamil' in u else n+'-tamil.old'
    g=kit.evenodd([kit.contour_pts(c) for c in u[n]]);b=g.bounds;k=min(.27,350/(b[2]-b[0]));x,y=i%4*370+10-b[0]*k,i//4*330+235
    ras(g,k,x,y,im);pts+=[(int(x+p.x*k),int(y-p.y*k)) for c in u[n] for p in c if p.segmentType]
a=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR);a[(a[...,0]<200)]=(170,170,170)
for p in pts:cv2.circle(a,p,2,(0,0,255),-1)
cv2.imwrite(sys.argv[1],a)
