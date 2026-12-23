import sys,io,contextlib;sys.path[:0]=['work/display','tools']
with contextlib.redirect_stdout(io.StringIO()):
    import make_ufo as M
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import minimize
P=lambda Cs:np.vstack([M.area(S)[1] for S in Cs]);G=M.G
def al(a,b,name,scale=False):
    K=cKDTree(b);best=None;a0=a.min(0);
    f=lambda q:np.minimum(K.query((a-a0)*(1+q[2]*scale)+a0+q[:2])[0],60).mean()
    for dx in range(-160,161,40):
        for dy in(-60,0,60):
            t=np.array([b[:,0].min()-a[:,0].min()+dx,dy,0.]);v=f(t)
            if best is None or v<best[0]:best=(v,t)
    r=minimize(f,best[1],method='Nelder-Mead',options=dict(initial_simplex=best[1]+np.array([[0,0,0],[20,0,0],[0,20,0],[0,0,.05]]),maxiter=600))
    d=K.query((a-a0)*(1+r.x[2]*scale)+a0+r.x[:2])[0];print(name,'d',r.x[:2].round(),'scale',round(1+r.x[2]*scale,3),'median/p75/p95',np.percentile(d,[50,75,95]).round(1))
th=P(M.low(G['ta_pulli-tamil']));ti=P(G['ta_isign-tamil']);tl=P(G['ta-tamil']);tu=P(G['ta_usign-tamil'])
al(th,ti,'ta(th.) in ti');al(tl,th,'lo ta in ta(th.)');al(tl,th,'lo ta in ta(th.) scaled',True)
b=th[th[:,1]>60];al(b,tu,'upper ta(th.) in thu')
al(P(G['ya-tamil']),P(G['ya-tamil.alt']),'ya in ya.alt');al(P(G['ya-tamil.alt']),P(G['ya-tamil']),'ya.alt in ya')
al(P(M.low(G['ka_pulli-tamil'])),P(G['ka-tamil']),'ka(k.) in ka')
al(P(M.high(G['ta_pulli-tamil'])),P(M.high(G['ma_pulli-tamil'])),'triangle');al(P(M.high(G['ka_pulli-tamil'])),P(M.high(G['nnna_pulli-tamil'])),'ring')
for n in('ta_pulli-tamil','ta_isign-tamil','ta_usign-tamil','ca-tamil','ka-tamil','ta-tamil','aasign-tamil'):
    for S in G[n][:9]:
        L=[(s[0],s[-1]) for s in S if np.hypot(*(np.array(s[-1])-s[0]))>150]
        for a,b in L:
            v=np.array(b)-a
            if abs(v[1])<.3*abs(v[0]) and min(a[1],b[1])>560:print(n,'head top angle',round(np.degrees(np.arctan2(v[1],v[0]))%180,1),'ends y',round(a[1]),round(b[1]))
import compare
L={l['id']:l for l in compare.load_lines()}['05-yaar']
R=[]
for f in('fonts/Sathiyam-Display.ttf','work/display/test-altya.ttf'):
    r=compare.compare(f,L['text'],L['image'],[175,254,652,333],erase=[[175,254,560,265]],out_prefix='work/display/overlays/05-yaar_fullbox_'+('altya' if 'alt' in f else 'default'));R.append(dict(r,id='full-'+f[-9:-4]))
compare.table(R)
