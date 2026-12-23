import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[_v]="1"
import sys,json,math
from solve import *; from t1 import outline; from fit import *; from refine import refine
from concurrent.futures import ProcessPoolExecutor
GEO=geometry(False)
FAM={'c1':'a','c2':'a','c3':'a','c4':'a','s5':'s5','s6':'s6','b7':'b','p1':'p','fa':'fa','fb':'fb','st':'st','ch':'ch'}
PREF=['a','s6','p','b','s5','fb','ch','st','fa']
def primary(I): return min((FAM[t[0]] for t in I),key=PREF.index)
ANG={L:math.degrees(math.atan(g[1])) for L,g in GEO.items()}
def avg(insts):
    P=[]
    for L,i,k,l,p in insts:
        a,x0,y0,o=instance(k,l,p); a=rotp(a,ANG[L]); h,w=a.shape
        cx,cy=x0+w/16,y0+h/16; b,m=GEO[L]; t=math.atan(m); dx,dy=cx-500,cy-b
        X=dx*math.cos(t)+dy*math.sin(t); Y=-dx*math.sin(t)+dy*math.cos(t)
        P.append((a,X-w/16,Y-h/16))
    h=max(a.shape[0] for a,*_ in P)+64;w=max(a.shape[1] for a,*_ in P)+64
    A=[shift(pad_to(a,h,w),24,24) for a,*_ in P]; ref=A[0]; sh=[(0,0)]*len(A)
    if len(A)>1:
        for _ in range(4):
            sh=[register(ref,a) for a in A]; m=np.mean(sh,0); sh=[(x-m[0],y-m[1]) for x,y in sh]
            R=[shift(a,*s) for a,s in zip(A,sh)]; ref=np.mean(R,0)
    else: R=A
    pos=[(x-3-s[0]/8,y-3-s[1]/8) for (a,x,y),s in zip(P,sh)]
    return ref,R,pos
TS={'a':(.45,.7,.58),'s5':(.455,.7,.55),'s6':(.45,.7,.55),'p':(.455,.9,.7),'b':(.485,.8,.6),'fa':(.47,.5,.45),'fb':(.47,.5,.42),'st':(.46,.45,.35),'ch':(.46,.5,.4)}
def mk(arg):
    gray,yp,U,yb,F,kind=arg; out=[]; th,sm,tol=TS[F]; q={'avg':1.45,'one':1.28,'alt':1.05}[kind] if U<25 else 1.; sm*=1+(q-1)*.8; tol*=q
    for P,hole in outline(gray,th=th,minpx=1.5 if U<25 else .6):
        if not hole and abs(.5*np.sum(P[:-1,0]*P[1:,1]-P[1:,0]*P[:-1,1]))<(6 if U<25 else 2.5): continue
        Q=np.c_[P[:,0]*U,-(P[:,1]+yp)*U-yb]
        segs,cor=refine(Q,U,hole=hole,sm=sm,tol=tol)
        out.append((hole,segs,cor))
    return out
if __name__=='__main__':
    D=group(); AV={}
    for n,I in D.items():
        pf=primary(I)
        if any(FAM[t[0]]!=pf for t in I):
            m=[t for t in I if FAM[t[0]]==pf]; ref,R,pos=avg(m); X=[]; q=0
            for t in I:
                if FAM[t[0]]==pf: X.append((R[q],pos[q]));q+=1
                else: x=avg([t]); X.append((x[1][0],x[2][0]))
            AV[n]=(ref,[x[0] for x in X],[x[1] for x in X],float(np.mean([p[1] for p in pos])))
        else: ref,R,pos=avg(I); AV[n]=(ref,R,pos,float(np.mean([p[1] for p in pos])))
    # exemplar instead of mean where the lettered instances differ in construction or the mean smears a low-res ring
    for n,L in (('va_isign-tamil','c2'),('nga_pulli-tamil','st')):
        j=[i for i,t in enumerate(D[n]) if t[0]==L][-1]; AV[n]=(AV[n][1][j],AV[n][1],AV[n][2],float(AV[n][2][j][1]))
    # --- scales
    from skimage.measure import regionprops
    def bod(r,yp):
        q=max(regionprops(label(r>.5,connectivity=1)),key=lambda q:q.area); return -(q.bbox[2]/8+yp),-(q.bbox[0]/8+yp),(q.bbox[3]-q.bbox[1])/8
    def ext(n): return bod(AV[n][0],AV[n][3])
    b0,t0,_=ext('pa-tamil'); b1,t1,_=ext('pa_pulli-tamil'); yb=(b0*2+b1)/3; yt=(t0*2+t1)/3
    UA=600/(yt-yb); SC={'a':(UA,yb*UA)}
    for L,ns in {'s5':['ka','ya','aasign'],'s6':['ka','ca','va','ka']}.items():
        rat=[]
        for n in dict.fromkeys(ns):
            f=n+'-tamil.small'; A_=ext(n+'-tamil')
            for t,r,p in zip(D[f],AV[f][1],AV[f][2]):
                if t[0]==L: c=bod(r,p[1]); rat.append((n,round((c[1]-c[0])/(A_[1]-A_[0]),3),round(c[2]/A_[2],3)))
        rh=np.mean([r[1] for r in rat]); print(L,'/cast (height,width) ratios',[(a,float(b),float(c)) for a,b,c in rat],'-> h %.3f w %.3f'%(rh,np.mean([r[2] for r in rat]))); SC[L]=(UA/rh,0.)
    def instb(n,L): j=[t[0] for t in D[n]].index(L); return AV[n][1][j],AV[n][2][j][1]
    for L,n in (('fa','pa_isign-tamil.pictures'),('fb','pa_isign-tamil')):
        r,yp=instb(n,L); m=r>.5; xs=np.where(m.any(0))[0]; a,b=xs.min(),xs.max(); ys=np.where(m[:,int(a+(b-a)*.06):int(a+(b-a)*.17)].any(1))[0]; t,bb=-(ys.min()/8+yp),-(ys.max()/8+yp); SC[L]=(600/(t-bb),bb*600/(t-bb))
    for L,ns in (('st',['ka','aasign']),('ch',['ca'])):
        rat=[]
        for n in ns:
            A_=ext(n+'-tamil')
            for t,r,p in zip(D[n+'-tamil'],AV[n+'-tamil'][1],AV[n+'-tamil'][2]):
                if t[0]==L: c=bod(r,p[1]); rat.append((c[1]-c[0])/(A_[1]-A_[0]))
        print(L,'/cast heights',np.round(rat,3)); SC[L]=(UA/np.mean(rat),0.)
    def col(n,x0,x1):  # vertical extent of ink in columns x0..x1 (fraction of glyph width)
        r,_,pos,_y=AV[n]; m=r>.5; xs=np.where(m.any(0))[0]; a,b=xs.min(),xs.max(); z=m[:,int(a+(b-a)*x0):int(a+(b-a)*x1)]; ys=np.where(z.any(1))[0]; yp=np.mean([p[1] for p in pos])
        return -(ys.max()/8+yp),-(ys.min()/8+yp)
    r,yp=instb('pa_isign-tamil.pictures','p1'); m=r>.5; xs=np.where(m.any(0))[0]; a,b=xs.min(),xs.max(); ys=np.where(m[:,int(a+(b-a)*.08):int(a+(b-a)*.2)].any(1))[0]; pt,pb=-(ys.min()/8+yp),-(ys.max()/8+yp); SC['p']=(600/(pt-pb),pb*600/(pt-pb))
    sb,stp=col('shri-tamil.bold',.115,.20); 
    r,_,pos,_y=AV['shri-tamil.bold']; m=r>.5; xs=np.where(m.any(0))[0]; a,bb=xs.min(),xs.max(); z=m[:,int(a+(bb-a)*.16)]; run=np.where(z)[0]; 
    # first stem run (stop at first gap)
    e=run[0]; 
    for q in run[1:]:
        if q!=e+1: break
        e=q
    yp=pos[0][1]; stp,sb=-(run[0]/8+yp),-(e/8+yp); SC['b']=(600/(stp-sb),sb*600/(stp-sb))
    print('units/px',{k:(round(v[0],3),round(v[1],1)) for k,v in SC.items()})
    jobs=[];keys=[]
    for n,(ref,R,pos,ym) in AV.items():
        fam=primary(D[n]); U,yb_=SC[fam]; keys.append((n,None)); jobs.append((ref,ym,U,yb_,fam,'avg' if sum(FAM[t[0]]==fam for t in D[n])>1 else 'one'))
        if len(R)>1:
            for j,(r,p,t) in enumerate(zip(R,pos,D[n])): U,yb_=SC[FAM[t[0]]]; keys.append((n,j)); jobs.append((r,p[1],U,yb_,FAM[t[0]],'alt'))
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(mk,jobs,chunksize=2))
    O=dict(zip(keys,res))
    import pickle
    pickle.dump(dict(O=O,D=dict(D),pos={n:v[2] for n,v in AV.items()},SC=SC,GEO=GEO,ANG=ANG),open('crops/trace.pkl','wb'))
    print(len(O),'outlines')
