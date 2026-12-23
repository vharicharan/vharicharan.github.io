from ink import *
from skimage.measure import label,regionprops
ROI={'fa':(200,226,456,269),'fb':(272,892,556,934),'st':(194,722,628,753),'ch':(326,929,506,958)}
def lowmap(k):
    c,i=coverage('05_full_ad.jpg',ROI[k],pre=.35); return c,i
if __name__=='__main__':
    for k in ROI:
        c,i=lowmap(k); print(k,i); u=up(c); lab=label(u>.5,connectivity=1); s=1
        rng=np.random.default_rng(3); v=np.zeros((*u.shape,3),np.uint8); v[...]=(np.clip(u,0,1)*90).astype(np.uint8)[...,None]
        for p in regionprops(lab):
            if p.area<100: continue
            v[lab==p.label]=rng.integers(110,255,3); 
        for p in regionprops(lab):
            if p.area>=100: cv2.putText(v,str(p.label),(p.bbox[1],p.bbox[0]+14),0,.55,(255,255,255),1)
        for x in range(0,u.shape[1]//8,10): cv2.putText(v,str(ROI[k][0]+x),(x*8,v.shape[0]-3),0,.35,(0,255,255),1)
        for y in range(0,u.shape[0]//8,5): cv2.putText(v,str(ROI[k][1]+y),(0,y*8+4),0,.35,(0,255,0),1)
        if v.shape[1]>2100: v=np.vstack([v[:,:1800],np.pad(v[:,1672:],((0,0),(0,1800-(v.shape[1]-1672)),(0,0)))])
        cv2.imwrite(f'crops/low_{k}.png',v)
