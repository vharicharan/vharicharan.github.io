"""assemble regular + .init centre-line models for the whole glyph set (font units)"""
import copy,build_ufo as b1,letters
from letters import rise,T,B
W,WI=91,107
XS=1.56
def ymap(y):   # enlargement rule: see REPORT
    if y<B: return 55+(y-B)*1.35
    if y<=T: return 55+(y-B)*1.645
    return 55+(T-B)*1.645+(y-T)*1.1
def enlarge(st,q):
    f=lambda p:p if p=='Z' else (p[0]*XS,ymap(p[1]),*(r*1.5 for r in p[2:]))
    return [[f(p) for p in s] for s in st],[[*(v*XS for v in z[:4]),*(ymap(v) for v in z[4:6])] for z in q]
def models():
    out,place,info,canon=b1.make()
    tr={}
    for n,(St,Q,w) in out.items():
        if '.h' in n: continue
        xs=[p[0] for s in St for p in s if p!='Z'] or [v for z in Q for v in z[:4]];x0=min(xs)
        tr[n]=(letters.sh(St,-x0),letters.shq(Q,-x0),w)
    # default (text) versions: one-off accidents of a single drawing are regularised; the .hN glyphs keep them
    for n in('nna-tamil','nna_isign-tamil'):      # doubled middle stem -> one stem
        st=tr[n][0];st[3]=[(p[0]-14,*p[1:]) for p in st[3]];del st[4]
        for k in(2,3): st[k][0]=(st[k][0][0],541)   # sink the stem heads into the bar
    a=tr['aisign-tamil'];tr['aisign-tamil']=(a[0][:2]+[[(494,556),(300,528,140),(255,69)],a[0][2]],[],a[2])   # wedge stem -> stem of nna
    ma=[[(254,33),(254,551,68),(564,563,82),(564,57,88),(0,35),(0,573)]];tr['ma-tamil']=(ma,[],tr['ma-tamil'][2])  # foot spur
    D=letters.build(tr);R={}
    for n,d in D.items():
        if d['t']: 
            xs=[p[0] for s in d['t'] for p in s if p!='Z'];a,c=min(xs),max(xs)
        else: a,c=(None,None)
        f,q=(d['f'],d['q']) if d.get('flat') or not (d['f'] or d['q']) else rise(d['f'],d['q'],a,c)
        thin=rise(d['thin'],[],*letters.flat_x(d['f'] or d['t'],[]))[0] if d.get('thin') else []
        st=d['t']+f+thin
        R[n]=dict(st=st,q=q+d['tq'],w=[W]*(len(st)-len(thin))+[60]*len(thin),mods=d['mods'],traced=0)
    KEEP=['ka-tamil','ka_pulli-tamil','pa-tamil','pa_pulli-tamil','lla_pulli-tamil','ca_isign-tamil','ra_usign-tamil','ma-tamil','lla_usign-tamil','ka_usign-tamil','nga_pulli-tamil','aasign-tamil','nna_isign-tamil','aisign-tamil','exclam']
    for n in KEEP: R[n]=dict(st=tr[n][0],q=tr[n][1],w=[W]*len(tr[n][0]),mods='TRACED',traced=1)
    V='a aa i ii u uu e ee ai o oo au aytham'.split()
    CO='ka nga ca ja nya tta nna ta na nnna pa ma ya ra rra la lla llla va sha ssa sa ha ka_ssa'.split()
    names=[v+'-tamil' for v in V]+[c+s+'-tamil' for c in CO for s in('','_pulli','_isign','_iisign','_usign','_uusign')]+['shri-tamil','esign-tamil','eesign-tamil','aisign-tamil']+[n for n in R if n.endswith('.old')]
    I={}
    for n in names:
        m=n+'.init'
        if m in tr: I[m]=dict(st=tr[m][0],q=tr[m][1],w=[WI]*len(tr[m][0]),mods='TRACED',traced=1);continue
        if n=='eesign-tamil':   # the squared C of letters.py, sized and tilted like the traced ெ.init
            e=tr['esign-tamil.init'][0][0];br,bl=e[2],e[3];top=e[4][1];r=bl[2]
            k=(br[0]-bl[0])/205;h=(top-bl[1])*letters.EEH/(T-B)   # the sign ெ's lower curl is 205 wide
            def p(x,y,*rad): X=x*k;return (bl[0]+X,y+X*letters.SLOPE,*rad)
            cw,cg=letters.EEW,letters.EEG
            st=[[p(cg,top-h),p(cw,top-h,r),p(cw,top,r),p(0,top,r),p(0,bl[1],r),p(cw,bl[1],r),p(cw,bl[1]+h,r),p(cg,bl[1]+h)]]
            I[m]=dict(st=st,q=[],w=[WI],mods='squared C with mirrored inward curls, proportions of the traced esign.init',traced=0);continue
        st,q=enlarge(R[n]['st'],R[n]['q']);I[m]=dict(st=st,q=q,w=[WI]*len(st),mods='rule from '+n,traced=0)
    return R,I,out,place
def geometry(d):
    ps=b1.outline(d['st'],d['q'],d['w']);return b1.tidy(ps,0)
