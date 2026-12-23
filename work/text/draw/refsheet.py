import sys,cv2,numpy as np; sys.path.insert(0,'../../tools')
import shape
F=shape.load('/tmp/claude-0/s/139101006726/scratchpad/ref/ref.ttf')
b=F.bounds(F.shape('ப')); K=600/b[3]
def cell(t,s=.2,W=None):
    g=F.shape(t); x0,y0,x1,y1=F.bounds(g); W=int((x1-x0)*K*s)+24;H=int(1500*s); a=F.render(g,K*s,(12-x0*K*s,1000*s),(H,W),0,2)
    v=(255-a*200).astype(np.uint8); y=int(1000*s); v[y]=np.minimum(v[y],170); v[int(400*s)]=np.minimum(v[int(400*s)],170); return v
def sheet(items,fn,W=1800,s=.2):
    rows=[];cur=[];w=0
    for t in items:
        c=cell(t,s)
        if w+c.shape[1]>W: rows.append(cur);cur=[];w=0
        cur.append(c);w+=c.shape[1]
    rows.append(cur); cv2.imwrite(fn,np.vstack([np.pad(np.hstack(r),((0,0),(0,W-sum(c.shape[1] for c in r))),constant_values=255) for r in rows]))
sheet('அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ ஃ க ங ச ஜ ஞ ட ண த ந ன ப ம ய ர ற ல ள ழ வ ஶ ஷ ஸ ஹ க்ஷ ஸ்ரீ ௐ ௗ ௦ ௧ ௨ ௩ ௪ ௫ ௬ ௭ ௮ ௯ ௰ ௱ ௲ ௳ ௴ ௵ ௶ ௷ ௸ ௹ ௺'.split(),'crops/ref1.png')
C='கஙசஞடணதநபமயரலவழளறனஜஷ'
sheet([c+'ு' for c in C]+[c+'ூ' for c in C]+[c+'ி' for c in C]+[c+'ீ' for c in C],'crops/ref2.png')
