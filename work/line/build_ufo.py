import sys,json,datetime
from glyphs import *
CP={'ka-tamil':0xb95,'pa-tamil':0xbaa,'ma-tamil':0xbae,'ra-tamil':0xbb0,'e-tamil':0xb8e,'esign-tamil':0xbc6,'aisign-tamil':0xbc8,'aasign-tamil':0xbbe,'exclam':0x21,'space':0x20}
OVER=-140
PARTS={'lla-tamil':('lla_pulli-tamil',0xbb3),'nga-tamil':('nga_pulli-tamil',0xb99),'ca-tamil':('ca_isign-tamil',0xb9a),'nna-tamil':('nna_isign-tamil',0xba3),'isign-tamil':('nna_isign-tamil',0xbbf),'usign-tamil':('ra_usign-tamil',0xbc1),'pulli-tamil':(None,0xbcd)}
INIT={'ra-tamil.init','e-tamil.init','esign-tamil.init','ka-tamil.init'}
ALT=['L1.03','L1.10','L2.03','L2.10','L2.11','L1.09','L1.12','L2.08','L1.04','L1.06','L2.04','L2.12']
def T_BAR(St):  # height of nna's head bar at its last stem (which carries the i-sign arch in the scan)
    a,b=St[1][0],St[1][1];x=St[5][0][0];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
def make(own_w=False):
    """returns glyphs {name:(contourpath)}, placement {inst:(name,dx_units)}"""
    out={};place={};info={}
    def put(name,insts,part=None,pul=None,w=None):
        g,k,v,off,resd=average(insts,part);St,Q=tomodel(g,k,v)
        info[name]=dict(insts=insts,sd=float(np.sqrt((resd[:,k!='r']**2).mean())) if len(insts)>1 else None,
            wid=[(FIT[i]['wv']+FIT[i]['wh'])/2 for i in insts],dy=off[:,1].tolist())
        W=w or (OPT['winit'] if name in INIT else OPT['w'])
        if own_w and g['strokes']: W=float(np.mean(info[name]['wid']))*S
        regularise(name,g,St)
        # hidden stroke ends: pull onto the bar they join
        if name=='ka-tamil.init':
            a,b=St[1][1],St[1][2];e=St[2][2];e[1]=a[1]+(b[1]-a[1])*(e[0]-a[0])/(b[0]-a[0]);St[2][1][1]=a[1]+(b[1]-a[1])*(St[2][1][0]-a[0])/(b[0]-a[0])
        if Q and name not in('exclam','aisign-tamil'): Q=[pulli(q) for q in Q]
        if name.startswith('lla_pulli'):  # one continuous (slightly bent) head bar; first stem springs from it with a curve
            a,bar=St[0],St[1];xl=a[4];c=a[5]
            St[0]=a[:5]+[[c[0],c[1]],list(bar[1])]
            t=.45;St[1]=[[c[0]+(xl[0]-c[0])*t,c[1]+(xl[1]-c[1])*t],[c[0],c[1],c[2]],a[6]]
        if name=='ma-tamil':  # sink the base into the right leg and the left stem (its foot blot, ~1 px, is dropped)
            a,b,l=St;p,q=a[3],a[4];y=b[0][1];b[0][0]=p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]);St[:]=[a,b[:1]+[[l[0][0],b[1][1]],l[0]]]
        if name=='aisign-tamil':  # first stem: hairline top, full-weight foot; close the joint and sink the ends
            a,c=Q;m=(a[5]+c[4])/2;L=(a[2]+c[0])/2;Rt=(a[3]+c[1]+a[1]+c[3])/4
            Q=[[a[0],Rt,L,Rt,a[4]+20,m],[L,Rt,L,Rt,m+1,St[1][1][1]]]
        if name=='exclam':
            q=Q[0];c0=(q[0]+q[1])/2;cx=np.mean([q[0]+q[1],q[2]+q[3]])/2;wt=q[1]-q[0];wb=q[3]-q[2]
            d=Q[1];dw=(d[1]-d[0]+d[3]-d[2])/4;Q=[[cx-wt/2,cx+wt/2,cx-wb/2,cx+wb/2,q[4],q[5]],[cx-dw,cx+dw]*2+d[4:]and [cx-dw,cx+dw,cx-dw,cx+dw,d[4],d[5]]]
        if pul:   # add pulli averaged over the listed instances, relative to body offset
            r=[]
            for i in pul:
                gi,ki,vi=SPEC[i],None,None
                _,k1,v1,o1,_=average([i],part)
                q=pulli([c*S for c in FIT[i]['quads'][0][:4]]+[-(c-BASE[SPEC[i]['line']])*S for c in FIT[i]['quads'][0][4:]])
                r.append([ (q[0]+q[1])/2-o1[0][0]*S,(q[4]+q[5])/2+o1[0][1]*S])
            cx,cy=np.mean(r,0);cy-=off[:,1].mean()*S
            Q=[[cx-PULLI[0]*S/2,cx+PULLI[0]*S/2]*2+[cy+PULLI[1]*S/2,cy-PULLI[1]*S/2]]
        out[name]=(St,Q,W)
        for i,o in zip(insts,off): place[i]=[name,o[0]*S]
    K=['L1.03','L1.10','L2.03','L2.10','L2.11'];KP=['L1.09','L1.12','L2.08']
    put('ka-tamil',K+KP,3);p0={i:place[i] for i in K+KP}
    put('ka_pulli-tamil',K+KP,3,KP)
    put('pa-tamil',['L1.06','L1.04'],1)
    put('pa_pulli-tamil',['L1.06','L1.04'],1,['L1.04'])
    put('lla_pulli-tamil',['L2.04','L2.12'])
    canon={i:list(place[i]) for i in ALT}
    for i in K: canon[i][0]='ka-tamil'
    canon['L1.06'][0]='pa-tamil'
    n={}
    for g in G:   # as-lettered alternates .h1, .h2 ... in reading order
        if g['inst'] in ALT:
            c=n[g['name']]=n.get(g['name'],0)+1; put(f"{g['name']}.h{c}",[g['inst']])
    for g in G:
        if g['inst'] not in place: put(g['name'],[g['inst']])
    # parts of traced glyphs that need their own code point (no new drawing)
    import copy
    C=lambda n:copy.deepcopy(out[n])
    for n,p in(('lla-tamil','lla_pulli-tamil'),('nga-tamil','nga_pulli-tamil')):
        St,Q,W=C(p);out[n]=(St,[],W)
    St,Q,W=C('ca_isign-tamil');out['ca-tamil']=(St[:2],[],W)
    St,Q,W=C('nna_isign-tamil');out['isign-tamil']=(St[5:],[],W);nb=St[:5]+[[[St[5][0][0],T_BAR(St)],[*St[5][0]]]]
    out['nna-tamil']=(nb,[],W)
    St,Q,W=C('ra_usign-tamil');out['usign-tamil']=(St[2:],[],W)
    St,Q,W=C('ka_pulli-tamil');out['pulli-tamil']=([],Q,W)
    info.update({n:dict(insts=[],sd=None) for n in PARTS})
    return out,place,info,canon
def contours(St,Q,W):
    ps=outline(St,Q,W);return ps
def tidy(ps,shift):
    """round to integers, drop duplicate / collinear on-curve points and slivers"""
    from fontTools.pens.recordingPen import RecordingPen
    rec=RecordingPen();ps.draw(rec);C=[];cur=None
    for op,a in rec.value:
        a=[(round(x+shift),round(y)) for x,y in a]
        if op=='moveTo':cur=[('l',a[0])];C.append(cur)
        elif op=='lineTo':cur.append(('l',a[0]))
        elif op=='curveTo':cur.append(('c',*a))
        elif op=='qCurveTo':raise Exception('q')
    R=[]
    for c in C:
        if c[0][1]==c[-1][-1] and len(c)>1:
            first=c[0]; c=c[1:]           # closing segment already returns to start
        # c: cyclic list of segments each ending at seg[-1]
        ch=True
        while ch and len(c)>2:
            ch=False
            for i in range(len(c)):
                p=c[i-1][-1];s=c[i];nx=c[(i+1)%len(c)]
                if s[-1]==p: del c[i];ch=True;break
                if s[0]=='l' and nx[0]=='l':
                    a,b,d=np.array(p),np.array(s[-1]),np.array(nx[-1]);L=np.hypot(*(d-a))
                    dist=abs((b-a)[0]*(d-a)[1]-(b-a)[1]*(d-a)[0])/max(L,1e-6)
                    if dist<1.2 and (b-a)@(d-b)>0: del c[i];ch=True;break
                if s[0]=='l' and np.hypot(s[-1][0]-p[0],s[-1][1]-p[1])<9.5 and len(c)>4:
                    # merge micro segment
                    pr=c[i-1]; c[i-1]=pr[:-1]+(s[-1],);del c[i];ch=True;break
        ar=0;pts=[s[-1] for s in c]
        for a,b in zip(pts,pts[1:]+pts[:1]): ar+=a[0]*b[1]-a[1]*b[0]
        R.append((ar/2,c))
    sg=1 if max(R,key=lambda r:abs(r[0]),default=(1,))[0]>0 else -1
    # no real counter is smaller than 1500; this removes slivers between overlapping strokes
    R=[c for ar,c in R if (ar*sg>0 and abs(ar)>300) or abs(ar)>1500]
    return R
def draw(pen,C):
    for c in C:
        pen.moveTo(c[-1][-1])
        for i,s in enumerate(c):
            if s[0]=='l':
                if i<len(c)-1 or True: pen.lineTo(s[1])
            else: pen.curveTo(*s[1:])
        pen.closePath()
def bounds(C):
    from fontTools.pens.boundsPen import BoundsPen
    b=BoundsPen(None);draw(b,C);return b.bounds
def build(path,own_w=False,verbose=True):
    del LOG[:]
    out,place,info,canon=make(own_w)
    cplace={**place,**canon}
    geo={}
    for n,(St,Q,W) in out.items():
        ps=contours(St,Q,W);b=ps.bounds;C=tidy(ps,0);geo[n]=C
    # ---- spacing: x of body origin per instance is place[i][1]
    insts=[g['inst'] for g in G];WG=(('L1.04','L1.05'),('L2.04','L2.05'))
    def gaps(pl):
        ink={i:(pl[i][1]+bounds(geo[pl[i][0]])[0],pl[i][1]+bounds(geo[pl[i][0]])[2]) for i in insts}
        P=[(a,b,ink[b][0]-ink[a][1]) for a,b in zip(insts,insts[1:]) if a[:2]==b[:2]]
        return [p for p in P if p[:2] not in WG],[p for p in P if p[:2] in WG]
    fam=lambda n:n.split('.h')[0]
    pairs,sp=gaps(cplace);hp,hs=gaps(place)
    names=[n for n in geo if '.h' not in n and n not in PARTS];ix={n:i for i,n in enumerate(names)};N=len(names)
    # huge overhangs (enlarged initials) and the two outlier pairs do not define side bearings
    d=np.median([p[2] for p in pairs])/2;A=[];y=[]
    for a,b,gp in pairs:
        if gp<0: continue
        r=np.zeros(2*N);r[ix[cplace[a][0]]]=1;r[N+ix[cplace[b][0]]]=1;A.append(r);y.append(gp)
    for i in range(N):
        for o in(0,N):
            r=np.zeros(2*N);r[o+i]=.7;A.append(r);y.append(.7*d)
    x=np.linalg.lstsq(np.array(A),np.array(y),rcond=None)[0];rsb=np.round(x[:N]);lsb=np.round(x[N:])
    for i,n in enumerate(names):    # free head bar of the enlarged initials overhangs the next letter
        if n in('ra-tamil.init','e-tamil.init'):rsb[i]=OVER
    for a,b in(('ka-tamil','ka_pulli-tamil'),('pa-tamil','pa_pulli-tamil')):
        for v in(rsb,lsb): v[ix[a]]=v[ix[b]]=round((v[ix[a]]+v[ix[b]])/2)
    SB=lambda pl,a,b:rsb[ix[fam(pl[a][0])]]+lsb[ix[fam(pl[b][0])]]
    space=round(np.mean([gp-SB(cplace,a,b) for a,b,gp in sp]))
    kern={}
    for pl,P,Q in((cplace,pairs,sp),(place,hp,hs)):
        kk={}
        for a,b,gp in P: kk.setdefault((pl[a][0],pl[b][0]),[]).append(gp-SB(pl,a,b))
        for a,b,gp in Q:
            if pl is place: kk[(pl[a][0],'space')]=[gp-SB(pl,a,b)-space]
        kern.update({k:round(float(np.mean(v))) for k,v in kk.items() if abs(np.mean(v))>=4})
    f=ufoLib2.Font();I=f.info;I.familyName='Sathiyam';I.styleName='Line';I.unitsPerEm=1000
    I.versionMajor=0;I.versionMinor=1
    gl=f.newGlyph('.notdef');gl.width=500;p=gl.getPen()
    for q in([(50,0),(450,0),(450,600),(50,600)],[(130,80),(130,520),(370,520),(370,80)]):
        p.moveTo(q[0]);[p.lineTo(z) for z in q[1:]];p.closePath()
    s=f.newGlyph('space');s.width=space;s.unicodes=[0x20]
    def addg(n,C,l,r):
        b=bounds(C);g=f.newGlyph(n);sh=int(round(l-b[0]))
        C=[[(s[0],)+tuple((q[0]+sh,q[1]) for q in s[1:]) for s in c] for c in C]
        draw(g.getPen(),C);g.width=int(round(b[2]-b[0]+l+r))
        if n in CP:g.unicodes=[CP[n]]
    CP.update({n:c for n,(p,c) in PARTS.items()})
    for n,(p,c) in PARTS.items():
        if p: addg(n,geo[n],lsb[ix[p]] if n!='isign-tamil' else 60,rsb[ix[p]])
        else: addg(n,geo[n],-490,490-(bounds(geo[n])[2]-bounds(geo[n])[0]))   # zero-width mark, centred over a preceding ka
    for n in geo:
        if n not in PARTS: addg(n,geo[n],lsb[ix[fam(n)]],rsb[ix[fam(n)]])
    for n in('ra-tamil','e-tamil','esign-tamil'): addg(n,geo[n+'.init'],lsb[ix[n+'.init']],rsb[ix[n+'.init']])
    for (a,b),v in list(kern.items()):
        if a.endswith('.init') and a!='ka-tamil.init': kern[(a[:-5],b)]=v
        if b.endswith('.init') and b!='ka-tamil.init': kern[(a,b[:-5])]=v
    f.kerning.update(kern)
    ys=[f[n].getBounds(f) for n in names];lo=min(b.yMin for b in ys);hi=max(b.yMax for b in ys);m=.05*(hi-lo)
    I.ascender=I.openTypeHheaAscender=I.openTypeOS2TypoAscender=I.openTypeOS2WinAscent=int(round(hi+m))
    I.descender=I.openTypeHheaDescender=I.openTypeOS2TypoDescender=int(round(lo-m));I.openTypeOS2WinDescent=int(round(m-lo))
    I.openTypeHheaLineGap=I.openTypeOS2TypoLineGap=0;I.xHeight=600;I.capHeight=int(round(f['e-tamil.init'].getBounds(f).yMax))
    f.lib['public.glyphOrder']=['.notdef','space']+[n for n in f.keys() if n not in('.notdef','space')]
    f.save(path,overwrite=True)
    if verbose:
        for n in geo:
            if n in PARTS: print(f'{n:22s} w{f[n].width}  part of {PARTS[n][0]}');continue
            g=f[n];b=g.getBounds(f);print(f"{n:22s} w{g.width:5d} lsb{int(lsb[ix[fam(n)]]):4d} rsb{int(rsb[ix[fam(n)]]):4d} y[{b.yMin},{b.yMax}] pts {[len(c) for c in g]} inst {len(info[n]['insts'])} sd {info[n]['sd']}")
        print('space',space,'kern',kern);print('gapsL',[(a,b,round(gp)) for a,b,gp in pairs],[(a,round(gp)) for a,b,gp in sp])
        print('free segments',LOG)
    return dict(out=out,place=place,info=info,geo=geo,space=space,kern=kern)
if __name__=='__main__': raise SystemExit('phase-1 module; run build_all.py')
