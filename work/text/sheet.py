from t1 import *
def tile(a,name,x0,y0,s=7):
    v=cv2.cvtColor((np.clip(cv2.resize(a,None,fx=s/8,fy=s/8,interpolation=cv2.INTER_AREA),0,1.2)*200).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    for P,h in outline(a): cv2.polylines(v,[np.round(P*s).astype(np.int32)],True,(0,0,255),1,cv2.LINE_AA)
    for k in range(0,v.shape[1]//s,10): cv2.putText(v,str(x0+k),(k*s,v.shape[0]-3),0,.3,(0,255,255),1)
    for k in range(0,v.shape[0]//s,10): cv2.putText(v,str(y0+k),(0,k*s+4),0,.3,(0,255,0),1)
    v=cv2.copyMakeBorder(v,16,2,2,4,cv2.BORDER_CONSTANT,value=(60,40,0)); cv2.putText(v,name,(2,12),0,.4,(255,255,255),1); return v
for tag,Ls in {'A':['c1'],'B':['c2'],'C':['c3','c4'],'D':['s5'],'E':['s6']}.items():
    T=[]
    for L in Ls:
        k,st,txt,gs=LINES[L]
        for i,(n,l,p) in enumerate(gs):
            if n in('space','comma','period','colon'): continue
            a,x,y,o=instance(k,l,p); T.append(tile(a,f'{L}{i} {n}',x,y))
    rows=[];cur=[];w=0
    for t in T:
        if w+t.shape[1]>1900: rows.append(cur);cur=[];w=0
        cur.append(t);w+=t.shape[1]
    rows.append(cur); R=[]
    for r in rows:
        h=max(t.shape[0] for t in r); z=np.hstack([np.pad(t,((0,h-t.shape[0]),(0,0),(0,0))) for t in r]); R.append(np.pad(z,((0,0),(0,max(0,2300-z.shape[1])),(0,0)))[:,:2300])
    o=np.vstack(R); o=o[:,:o.any((0,2)).nonzero()[0].max()+1]; cv2.imwrite(f'crops/S{tag}.png',o); print(tag,o.shape)
