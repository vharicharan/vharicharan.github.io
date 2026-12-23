"""Per-occurrence outlines of ா (3x) and க (2x) in the source line -> alternates used only by ss02.
Starts from the consensus fit and refits each occurrence alone against the scan. Writes instances.pkl (font units)."""
import os,sys,pickle;os.chdir(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'.')
import numpy as np,ufoLib2,refine
F=pickle.load(open('fit.pkl','rb'));B=63.0;UU=600/(63.0-33.2);out={}
import spec
def dirv(v):return v/np.hypot(*v)
for n in('aasign-tamil','ka-tamil'):
    f=F[n];cons=refine.contours('lo');ids=[I[0] for I in spec.INST[n]]
    for j,(dx,dy) in enumerate(f['inst']):
        d=np.array([dx,dy]);Ns=[]
        for C,ty in zip(f['contours'],f['types']):
            N=[]
            for (p,i,o,l),t in zip(C,ty):
                h=o-p if o is not None else (p-i if i is not None else np.array([1.,0]))
                a=dict(p=p+d,ty=t,line=l,pin=False,i=0,t=dirv(h))
                if o is not None:a['ho']=o-p
                if i is not None:a['hi']=i-p
                N.append(a)
            Ns.append(N)
        it=iter(Ns);refine.build=lambda *_:next(it)
        g=refine.fit_glyph('lo',f'{n}#{j}',{c:None for c in ids[j]},None if False else None)
        # font units in the frame of the consensus glyph (its spacing offset removed)
        out[n,j]=[[tuple(None if q is None else (float((q[0]-dx)*UU),float((B-q[1])*UU)) for q in (p,i,o))+(l,) for p,i,o,l in C] for C in g['contours']]
        c0=[[tuple(None if q is None else (float(q[0]*UU),float((B-q[1])*UU)) for q in (p,i,o))+(l,) for p,i,o,l in C] for C in f['contours']]
        out[n]=min(P[0] for C in c0 for P,*_ in C)
pickle.dump(out,open('instances.pkl','wb'))
