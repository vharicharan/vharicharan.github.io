"""Are the sub-samples one design? Stroke/height, width/height, normalised overlap of shared letters."""
import pickle; from reg import *; from skimage.morphology import skeletonize
P=pickle.load(open('crops/trace.pkl','rb')) if os.path.exists('crops/trace.pkl') else None
U={k:float(v[0]) for k,v in P['SC'].items()}
FAM={'c1':'a','c2':'a','c3':'a','c4':'a','s5':'s5','s6':'s6','b7':'b','p1':'p','fa':'fa','fb':'fb','st':'st','ch':'ch'}
D=group()
def norm(t,s=.3):   # mask at s px per unit... common scale: 600 units -> 180 px
    L,i,k,l,p=t; a,x,y,o=instance(k,l,p); f=U[FAM[L]]*s/8; return cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC)
def stroke(a,s=.3):
    m=a>.5; m=np.pad(m,3); d=ndi.distance_transform_edt(m); sk=skeletonize(m); v=2*d[sk]/s; return np.median(v),v
def runs(a,ax,s=.3):  # straight-stem thickness: horizontal runs (vertical stems) / vertical runs (horizontals)
    m=(a>.5); m=m if ax else m.T; R=[]
    for r in m:
        z=np.diff(np.r_[0,r.astype(int),0]); b=np.where(z==1)[0];e=np.where(z==-1)[0]; R+= [(q-p)/s for p,q in zip(b,e) if (q-p)/s<260]
    return np.median(R)
by={}
for n,I in D.items():
    b=n.replace('.small','').replace('.pictures','').replace('.bold','')
    for t in I: by.setdefault(b,{}).setdefault(FAM[t[0]],[]).append(norm(t))
print('stroke thickness, units (600 = pa height): all | vertical stems | horizontals | contrast')
SW={}
for f in U:
    A=[a for n in by for a in by[n].get(f,[]) if n not in('comma','period','colon')]
    v=np.concatenate([stroke(a)[1] for a in A]); 
    # vertical/horizontal split by stems of flat letters
    V=[runs(a,1) for n in by for a in by[n].get(f,[]) if n.split('-')[0] in('pa','ya','ma','aasign','ra','pa_isign','ma_pulli','pa_pulli','ra_pulli','tta','shri','na_pulli','na')]
    H=[runs(a[:, :],0) for n in by for a in by[n].get(f,[]) if n.split('-')[0] in('aasign','tta','ca','ka','ta')]
    SW[f]=np.median(v); print(f'{f:3s} n={len(A):2d}  {np.median(v):5.1f} ({np.median(v)/600:.3f} of height)  V {np.median(V) if V else 0:5.1f}  H {np.median(H) if H else 0:5.1f}  V/H {np.median(V)/np.median(H) if V and H else 0:.2f}')
def wh(a): ys,xs=np.where(a>.5); return (np.ptp(xs)+1)/(np.ptp(ys)+1)
def iou(a,b):
    h=max(a.shape[0],b.shape[0])+80;w=max(a.shape[1],b.shape[1])+80; A=shift(pad_to(a,h,w),20,20);B=shift(pad_to(b,h,w),20,20); dx,dy=register(A,B);B=shift(B,dx,dy); x,y=A>.5,B>.5
    return (x&y).sum()/(x|y).sum(), dist_stats(x,y)[0]*8/.3
print('\nwidth/height ratio and overlap with cast instances (IoU | mean boundary distance, units)')
sm={}
for n in by:
    if 'a' not in by[n] or n in('comma','period','colon'): continue
    ca=by[n]['a']; row=[f"{n[:-6]:14s} cast w/h {np.mean([wh(a) for a in ca]):.2f}"]
    if len(ca)>1:
        z=[iou(ca[i],ca[j]) for i in range(len(ca)) for j in range(i)][:12]; q=np.mean(z,0); sm.setdefault('a',[]).append(q); row.append(f"self {q[0]:.2f}|{q[1]:.0f}")
    for f in U:
        if f!='a' and f in by[n]:
            z=np.mean([iou(a,b) for a in ca[:4] for b in by[n][f]],0); sm.setdefault(f,[]).append(z); row.append(f"{f} w/h {np.mean([wh(a) for a in by[n][f]]):.2f} {z[0]:.2f}|{z[1]:.0f}")
    if len(row)>1: print('  '.join(row))
print('\nmean over letters: '+'  '.join(f"{f} IoU {np.mean(z,0)[0]:.2f} dist {np.mean(z,0)[1]:.0f}u (n={len(z)})" for f,z in sm.items()))
for A_,B_ in (('s5','s6'),('p','fa'),('a','fb')):
    z=[np.mean([iou(a,b) for a in by[n][A_] for b in by[n][B_]],0) for n in by if A_ in by[n] and B_ in by[n]]
    if z: print(A_,'vs',B_,'IoU %.2f dist %.0fu n=%d'%(*np.mean(z,0),len(z)))
# line-to-line scale in cast: best scale of each instance vs mean of other lines
print('\nline-to-line scale (cast): body height px of flat letters')

for f in ('a','p'):
  R={}
  for n in by:
    I=[t for t in D.get(n,[]) if FAM[t[0]]=='a'] if f=='a' else []
    if len({t[0] for t in I})<2 or n in('comma','period'): continue
    hs=[]
    for t in I:
        a,x,y,o=instance(*t[2:]); lab=label(a>.5,connectivity=1); hs.append(max((np.ptp(np.where(lab==q)[0])+1)/8 for q in range(1,lab.max()+1)))
    m=np.mean(hs)
    for t,h in zip(I,hs): R.setdefault(t[0],[]).append(h/m)
  for L in R: print(L,'relative size %.3f +- %.3f (n=%d)'%(np.mean(R[L]),np.std(R[L])/np.sqrt(len(R[L])),len(R[L])))
