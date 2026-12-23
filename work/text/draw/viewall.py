import sys; sys.path.insert(0,'draw'); from kit import *; import all as A, re
def tile(n,s=.16):
    d=A.ALL[n]; a,x0,y0=ink(d['st'],d['w'],d['dots']); f=G*s; w=int(a.shape[1]*f)+4;H=int(1480*s); M=np.float32([[f,0,2],[0,f,(y0+480)*s]]); v=cv2.warpAffine(np.clip((a.astype(np.float32)-.5)*3+.5,0,1),M,(max(w,60),H),flags=cv2.INTER_AREA)
    v=(255-v[::-1]*225).astype(np.uint8); 
    for y in(0,600): Y=H-1-int((480+y)*s); v[Y]=np.minimum(v[Y],175)
    cv2.putText(v,n.replace('-tamil','').replace('sign',''),(1,H-3),0,.33,90,1); return v
def sheet(ns,fn,W=1700,s=.16):
    rows=[];cur=[];w=0
    for n in ns:
        t=tile(n,s)
        if w+t.shape[1]>W: rows.append(cur);cur=[];w=0
        cur.append(t);w+=t.shape[1]
    rows.append(cur); cv2.imwrite(fn,np.vstack([np.pad(np.hstack(r),((0,0),(0,W-sum(t.shape[1] for t in r))),constant_values=255) for r in rows]))
if __name__=='__main__':
    N=list(A.ALL); ui=[n for n in N if re.search('_(u|uu)sign',n)]; ii=[n for n in N if re.search('_(i|ii)sign|_pulli',n)]
    if len(sys.argv)>1: sheet(sys.argv[2:],sys.argv[1]); sys.exit()
    sheet([n for n in N if n not in ui+ii],'crops/v1.png'); sheet(ui,'crops/v2.png'); sheet(ii,'crops/v3.png')
    import json; G_={e['name'] for e in json.load(open('../../sources/glyphset.json'))}; print(len(N),'missing',sorted(G_-set(N)),'extra',sorted(set(N)-G_))
