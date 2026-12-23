"""outline hygiene of the UFO: integer coords, winding, self-intersection/overlap, tiny segments, missing extrema"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ufoLib2,pathops,numpy as np,view
f=ufoLib2.Font.open('sources/Sathiyam-Poster.ufo');bad={}
def B(k,n,v=''):bad.setdefault(k,[]).append(f'{n}{v}')
for g in f:
    n=g.name
    for c in g:
        if any(p.x!=int(p.x) or p.y!=int(p.y) for p in c.points):B('nonint',n)
        if c.points[0].segmentType=='move':B('open',n)
        P=c.points;m=len(P);on=[k for k in range(m) if P[k].segmentType]
        for a,k in enumerate(on):
            j=on[(a+1)%len(on)];L=np.hypot(P[j].x-P[k].x,P[j].y-P[k].y)
            if L<3:B('tiny',n,f'({P[k].x},{P[k].y})')
            if (j-k)%m==3:
                q=np.array([[P[(k+i)%m].x,P[(k+i)%m].y] for i in range(4)],float);t=np.linspace(0,1,60)[:,None]
                b=(1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
                for x in(0,1):
                    if b[:,x].max()>max(q[0,x],q[3,x])+3 or b[:,x].min()<min(q[0,x],q[3,x])-3:B('no-extremum',n,f'({P[k].x},{P[k].y})')
    if not len(g):continue
    p=pathops.Path();g.draw(p.getPen(glyphSet=f));q=pathops.Path(p);q.simplify(fix_winding=True)
    pc,qc=len(list(p.contours)),len(list(q.contours))
    if pc!=qc or abs(abs(p.area)-abs(q.area))>max(30,.0008*abs(q.area)):B('overlap',n,f' {pc}/{qc} {abs(p.area)-abs(q.area):.0f}')
    Q=view.polys(f,g,16);A=[.5*np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1]) for a in Q]
    import cv2
    for i,a in enumerate(Q):
        d=sum(cv2.pointPolygonTest(b.astype(np.float32),tuple(map(float,a[0])),False)>0 for j,b in enumerate(Q) if j!=i)
        if (A[i]>0)!=(d%2==0):B('winding',n)
for k,v in bad.items():print(k,len(v),v[:400//10])
print('glyphs',len(f),'issues',sum(map(len,bad.values())))
