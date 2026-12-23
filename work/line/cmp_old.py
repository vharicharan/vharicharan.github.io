"""proofs: old forms beside the Text-style traces; e/ee/ai set beside the reference skeleton"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../../tools']
import numpy as np,cv2,ufoLib2,shape
from fontTools.pens.recordingPen import DecomposingRecordingPen
def flat(u,n):
    p=DecomposingRecordingPen(u);u[n].draw(p);o=[];c=None
    for op,a in p.value:
        if op=='moveTo':o.append([a[0]])
        elif op=='lineTo':o[-1].append(a[0])
        elif op=='curveTo':
            P=[np.array(q,float) for q in(c,*a)];o[-1]+=[tuple((1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]) for t in np.linspace(0,1,12)[1:]]
        if a:c=a[-1]
    return o
def cell(u,n,tag):
    im=np.full((430,640),255,np.uint8)
    if n in u:
        P=flat(u,n);x0=min(x for q in P for x,y in q);cv2.fillPoly(im,[np.array([(20+(x-x0)*.36,300-y*.36) for x,y in q],np.int32) for q in P],0)
    cv2.putText(im,tag+' '+n+('' if n in u else ' ABSENT'),(6,420),0,.5,90);return im
L=ufoLib2.Font.open(H+'/../../sources/Sathiyam-Line.ufo');T=ufoLib2.Font.open(H+'/../../sources/Sathiyam-Text.ufo')
print(sorted(n for n in T.keys() if '.old' in n))
if __name__=='__main__':
    ns=['nna_aasign-tamil.old','nnna_aasign-tamil.old','rra_aasign-tamil.old','la_aisign-tamil.old','nnna_aisign-tamil.old','nna_aisign-tamil.old','lla_aisign-tamil.old'];r=[]
    for n in ns: r.append(np.hstack([cell(T,n,'Text'),cell(T,n+'.pictures',''),cell(L,n,'Line')]) if n=='nna_aasign-tamil.old' else np.hstack([cell(T,n,'Text'),np.full((430,640),255,np.uint8),cell(L,n,'Line')]))
    h=[np.hstack([x[:,:640],x[:,1280:]]) for x in r[1:]];h=[np.hstack([r[0][:,:640],r[0][:,1280:]])]+h+[np.hstack([r[0][:,640:1280],np.full((430,640),255,np.uint8)])]
    cv2.imwrite(H+'/proofs/e_oldforms.png',np.vstack([np.hstack(h[i:i+2]) for i in range(0,len(h),2)]))
    F=shape.load(H+'/../../fonts/Sathiyam-Line.ttf');R=shape.load('/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf')
    def row(t,f,feat=None):
        c=f.render(f.shape(t,feat),.105,(20,140),(200,2100),0,2);return 255-(c*255).astype(np.uint8)
    o=[]
    for t in('கெ கே கை  கொ கோ கௌ  கள்','பேசும் நாகேஷ் ணொ ணோ னொ னோ'): o+=[row(t,F),row(t,F,'ss03'),row(t,R)]
    cv2.imwrite(H+'/proofs/f_esigns.png',np.vstack(o))
