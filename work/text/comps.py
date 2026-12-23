import sys; from ink import *
from skimage.measure import label,regionprops
def show(name,tag,rows,roi=None,th=.5):
    c,info=coverage(name,roi); print(tag,info); u=up(c); m=u>th
    lab=label(m,connectivity=1); 
    P=[p for p in regionprops(lab) if p.area>150]
    vis=cv2.cvtColor((np.clip(u,0,1)*140).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    rng=np.random.default_rng(1)
    for p in P:
        vis[lab==p.label]=rng.integers(90,255,3)
    for p in P:
        y,x=p.coords[0]; 
        cv2.putText(vis,str(p.label),(int(p.bbox[1]),int(p.bbox[0])+24),0,.9,(255,255,255),2)
    for i,(a,b,x0,x1) in enumerate(rows):
        cv2.imwrite(f'crops/lab_{tag}{i}.png',cv2.resize(vis[a*8:b*8,x0*8:x1*8],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    np.save(f'crops/u_{tag}.npy',u); return P
if __name__=='__main__':
    R=[]
    for a,b in [(0,85),(75,150),(150,225),(232,300),(290,345),(335,412)]: R+= [(a,b,20,330),(a,b,310,620),(a,b,600,920)]
    R+=[(405,518,380,690)]
    P=show('03_credits.png','c',R)
    P=show('02_saravana_pictures.png','p',[(20,153,60,380),(20,153,360,680),(20,153,660,980)])
