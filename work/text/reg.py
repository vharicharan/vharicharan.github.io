from inst import *
from collections import defaultdict
def dist_stats(A,B):
    """symmetric boundary distances (source px) between two boolean 8x masks"""
    def edge(m): return m&~ndi.binary_erosion(m)
    ea,eb=edge(A),edge(B)
    da=ndi.distance_transform_edt(~ea);db=ndi.distance_transform_edt(~eb)
    v=np.concatenate([db[ea],da[eb]])/8
    return v.mean(),np.percentile(v,95),v.max()
def pad_to(a,h,w):
    o=np.zeros((h,w),np.float32); o[:a.shape[0],:a.shape[1]]=a; return o
def shift(a,dx,dy):
    return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC)
def register(ref,b):
    """shift (dx,dy, 8x px) to apply to b so it best overlays ref (soft-mask SSD)"""
    s=lambda z:np.clip((z-.25)*2,0,1)
    R,B=s(ref),s(b)
    F=np.fft.irfft2(np.fft.rfft2(R)*np.conj(np.fft.rfft2(B)),s=R.shape)
    y,x=np.unravel_index(F.argmax(),F.shape)
    H,W=F.shape; f=lambda i,j:F[i%H,j%W]
    def sub(a,b,c): d=a-2*b+c; return 0 if d==0 else .5*(a-c)/d
    dy=y+sub(f(y-1,x),f(y,x),f(y+1,x));dx=x+sub(f(y,x-1),f(y,x),f(y,x+1))
    if dy>H/2:dy-=H
    if dx>W/2:dx-=W
    return dx,dy
def group():
    D=defaultdict(list)
    for L,(k,st,txt,gs) in LINES.items():
        for i,(n,l,p) in enumerate(gs):
            if n=='space' : continue
            D[full(n,st)].append((L,i,k,l,p))
    return D
def average(insts,rot=None,iters=3):
    P=[instance(k,l,p) for L,i,k,l,p in insts]
    if rot: P=[(rotp(a,rot[t[0]]),x,y,o) for (a,x,y,o),t in zip(P,insts)]
    h=max(a.shape[0] for a,*_ in P)+64;w=max(a.shape[1] for a,*_ in P)+64
    A=[shift(pad_to(a,h,w),24,24) for a,*_ in P]
    ref=A[0]; sh=[(0,0)]*len(A)
    for _ in range(iters if len(A)>1 else 1):
        sh=[register(ref,a) if len(A)>1 else (0,0) for a in A]
        m=np.mean(sh,0); sh=[(x-m[0],y-m[1]) for x,y in sh]
        R=[shift(a,*s) for a,s in zip(A,sh)]; ref=np.mean(R,0)
    # pos: image px coordinate of avg-canvas origin (0,0) for each instance
    pos=[(x-24/8-s[0]/8, y-24/8-s[1]/8) for (a,x,y,o),s in zip(P,sh)]
    return ref,R,pos
def rotp(a,deg): 
    h,w=a.shape; M=cv2.getRotationMatrix2D((w/2,h/2),deg,1); return cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_CUBIC)
if __name__=='__main__':
    D=group(); sheet=[]
    for n,I in D.items():
        if len(I)<2: continue
        ref,R,pos=average(I); ms=[r>.5 for r in R]
        s=[dist_stats(m,ref>.5) for m in ms]
        pw=[dist_stats(ms[i],ms[j]) for i in range(len(ms)) for j in range(i)]
        area=[m.sum()/64 for m in ms]
        print(f'{n:28s} n={len(I):2d} to-mean mean {np.mean([a[0] for a in s]):.2f} p95',[f'{t[0]}{t[1]}:{a[1]:.1f}' for t,a in zip(I,s)],'| pairwise mean %.2f p95 %.2f'%tuple(np.mean(pw,0)[:2]),'areaCV %.3f'%(np.std(area)/np.mean(area)))
