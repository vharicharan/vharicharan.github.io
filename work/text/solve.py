"""Line geometry: baseline angle/offset per line, glyph registration, master scale."""
from reg import *; from base import FLAT
def bottoms(k,l,p):
    a,x0,y0,own=instance(k,l,p); lab=label(a>.5,connectivity=1)
    P=[q for q in __import__('skimage.measure',fromlist=['x']).regionprops(lab)]; q=max(P,key=lambda q:q.area)
    return x0+(q.bbox[1]+q.bbox[3])/16, y0+q.bbox[2]/8, y0+q.bbox[0]/8
def geometry(verbose=True):
    D={n:[t for t in I if t[0] not in LOW] for n,I in group().items()}; names=[n for n,I in D.items() if len(I)>1]; LN=list(LINES)
    G0={n:average(D[n]) for n in names}
    iv={l:2*i for i,l in enumerate(LN)}; gv={n:2*len(LN)+i for i,n in enumerate(names)}; nv=2*len(LN)+len(names)
    st={'c1':'a','c2':'a','c3':'a','c4':'a','s5':'s','s6':'s','b7':'b','p1':'p'}
    A=[];b=[]
    xm={l:500. for l in LN}
    for n in names:
        for t,(px,py) in zip(D[n],G0[n][2]):
            r=np.zeros(nv);x=px+G0[n][0].shape[1]/16; r[gv[n]]=1;r[iv[t[0]]]=1;r[iv[t[0]]+1]=(x-500)/400; A.append(r);b.append(py)
    for L,(k,sty,txt,gs) in LINES.items():
        for n,l,p in gs:
            if n in FLAT:
                x,y,_=bottoms(k,l,p); r=np.zeros(nv);r[iv[L]]=1;r[iv[L]+1]=(x-500)/400;
                w=1.0 if n in('pa','ka','ya','ma','pa_pulli','ka_pulli','ma_pulli','pa_isign') else .4
                A.append(r*w);b.append(y*w)
    # weak prior on slope; bold line has no flat glyphs -> strong
    for L in LN:
        if L in LOW: r=np.zeros(nv);r[iv[L]+1]=1;A.append(r*.5);b.append(0);continue
        r=np.zeros(nv);r[iv[L]+1]=1;w=.3 if L!='b7' else 5; A.append(r*w);b.append((2.0 if L!='b7' else 5)*w)
    # bold: stem bottoms of shri / ra_pulli define baseline
    for l in ([112],[114]):
        k='c'; a,x0,y0,own=instance(k,l,None)
        if l==[112]: y,x=405+317/4,380+330/4
        else: y,x=405+342/4,380+1040/4
        r=np.zeros(nv);r[iv['b7']]=1;r[iv['b7']+1]=(x-500)/400;A.append(r*(1 if 1 else 0));b.append(y)
    s=np.linalg.lstsq(np.array(A),np.array(b),rcond=None)[0]
    out={L:(s[iv[L]],s[iv[L]+1]/400) for L in LN}
    if verbose:
        for L in LN: print(L,'baseline y at x=500: %.2f  angle %.3f deg'%(out[L][0],np.degrees(np.arctan(out[L][1]))))
    return out
if __name__=='__main__': geometry()
