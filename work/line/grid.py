import sys,cv2,numpy as np
def poly(C):
    P=[]
    for c in C:
        cur=c[-1][-1];pl=[cur]
        for s in c:
            if s[0]=='l':pl.append(s[1])
            else:
                p=[np.array(cur,float)]+[np.array(q,float) for q in s[1:]]
                for t in np.linspace(0,1,10)[1:]:pl.append(tuple((1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]))
            cur=s[-1]
        P.append(pl)
    return P
def cell(name,C,k=.17,W=330,H=270,base=185):
    P=poly(C);im=np.full((H*2,W*2),255,np.uint8);x0=min((p[0] for q in P for p in q),default=0)
    im[base*2]=200;im[int((base-600*k)*2)]=200
    cv2.fillPoly(im,[np.array([((p[0]-x0)*k*2+30,(base-p[1]*k)*2) for p in q],np.int32) for q in P],0)
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA);cv2.putText(im,name,(4,H-6),0,.42,90);return im
def sheet(items,fn,n=7,**k):
    r=[cell(a,c,**k) for a,c in items];r+=[np.full_like(r[0],255)]*(-len(r)%n);cv2.imwrite(fn,np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
