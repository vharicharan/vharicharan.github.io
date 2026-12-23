from inst import *
def bbox(k,labs,poly):
    a,x0,y0,own=instance(k,labs,poly); 
    m=a>.5; 
    # exclude pulli: keep y range of largest comp? handled by caller
    ys,xs=np.where(m&own); return x0+(xs.min()+.0)/8,y0+ys.min()/8,x0+(xs.max()+1)/8,y0+(ys.max()+1)/8
FLAT={'pa','ka','ya','ma','va','ka_pulli','pa_pulli','ma_pulli','va_isign','ca','ca_isign','ca_iisign','ca_usign','nna','nnna_pulli','nnna','e','sa_pulli','eesign','aisign','a','esign','pa_isign'}
STRICT={'pa','ka','ya','ma','pa_pulli','ka_pulli','ma_pulli','pa_isign'}
if __name__=='__main__':
  for L,(k,st,txt,gs) in LINES.items():
    rows=[(n,)+bbox(k,l,p) for n,l,p in gs if n!='space' and l]
    F=[(n,(r[0]+r[2])/2,r[3]) for n,*r in rows if n in FLAT]
    if len(F)>3:
        x=np.array([f[1] for f in F]);y=np.array([f[2] for f in F]);
        keep=np.ones(len(x),bool)
        for _ in range(4):
            A=np.polyfit(x[keep],y[keep],1); r=y-np.polyval(A,x); keep=np.abs(r)<max(1.0,2*np.std(r[keep]))
        print(L,'slope deg %.3f'%np.degrees(np.arctan(A[0])),'y@0 %.2f'%A[1],'resid sd %.2f'%r[keep].std())
        s=[(n,round(yy-np.polyval(A,xx),2)) for n,xx,yy in F if n in STRICT]; print('   strict',s)
        for n,*r in rows:
            if n in STRICT: b=np.polyval(A,(r[0]+r[2])/2); print('     ',n,'top %.2f bot %.2f'%(b-r[1],b-r[3]), 'w %.1f'%(r[2]-r[0]))
