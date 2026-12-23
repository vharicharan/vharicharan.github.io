import sys;sys.path.insert(0,'.')
import fit as FT,other as L,cv2,numpy as np
from kit import *
def ras(g,k,ox,oy,im):
    gs=g.geoms if hasattr(g,'geoms') else [g];P=[]
    f=lambda r:np.round((np.array(r.coords)*[k,-k]+[ox,oy])*16).astype(np.int32)
    for q in gs:P+=[f(q.exterior)]+[f(h) for h in q.interiors]
    m=np.zeros(im.shape,np.uint8);cv2.fillPoly(m,P,255,cv2.LINE_AA,shift=4);np.minimum(im,255-m,out=im)
def sheet(names,path,nc=8,cw=185,ch=175,k=.125):
    im=np.full((ch*((len(names)+nc-1)//nc),cw*nc),255,np.uint8)
    for i,n in enumerate(names):
        g=L.G[n] if isinstance(n,str) else n;b=g.bounds;kk=min(k,(cw-12)/(b[2]-b[0]))
        ras(g,kk,i%nc*cw+6-b[0]*kk,i//nc*ch+int(ch*.68),im)
    cv2.imwrite(path,im)
S_='/tmp/claude-0/s/139101006726/scratchpad/d/'
def zoom(names,path,nc=4):sheet(names,path,nc,cw=370,ch=350,k=.27)
if __name__=='__main__' and len(sys.argv)>2:
    L.G.update({'ta_pulli-tamil':T('ta_pulli-tamil'),'ta_isign-tamil':thi,'ta_usign-tamil':thu,'ma_pulli-tamil':mm})
    zoom([x if x in L.G else x+'-tamil' if x+'-tamil' in L.G else x+'-tamil.old' for x in sys.argv[2:]],S_+sys.argv[1]);sys.exit()
if __name__=='__main__':
    base=[c+'-tamil' for c in L.CONS]+['ta_pulli-tamil']
    t={'ta_pulli-tamil':T('ta_pulli-tamil'),'ta_isign-tamil':thi,'ta_usign-tamil':thu,'ma_pulli-tamil':mm};L.G.update(t)
    sheet(base+['ta_isign-tamil','ta_usign-tamil','i-tamil'],S_+'s1.png')
    sheet([c+s+'-tamil' for c in L.CONS for s in('_usign','_uusign')],S_+'s2.png')
    r=[n for n in L.G if n not in base and not any(n.endswith(s+'-tamil') and n!=s[1:]+'-tamil' for s in('_usign','_uusign','_pulli','_isign','_iisign'))]
    sheet(r+['tta_isign-tamil','tta_iisign-tamil','ka_iisign-tamil','va_isign-tamil','ma_isign-tamil','la_isign-tamil','sa_iisign-tamil','ka_pulli-tamil'],S_+'s3.png')
