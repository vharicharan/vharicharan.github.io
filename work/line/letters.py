"""Phase 2: every regular-size glyph as centre-lines in the traced construction kit.
Flat design coordinates (T = head bar, B = base bar, F = free stem foot); rise() then tilts all bars
like the scan.  Strokes: [(x,y[,r]),...] or closed with 'Z'.  traced(name) reuses a phase-1 trace."""
import copy,math
T,B,F,TOP=547,45,-14,592
M=340                       # middle bar of ka/ca
II,EYE,I_=850,690,738       # ii-sign top/eye bottom, i-sign top
EEW,EEH,EEG=260,170,135        # ee sign (centre lines): arm length, height of each curl, x where the curled end stops short of the stem
U1,U2=-138,-235             # single sweep, double sweep bottom
TL,TE=-120,-225             # na/ta tail bar and its end
BAR=-88                     # upper bar of the double sweep
R=76
SLOPE=math.tan(math.radians(2.2))
def flat_x(st,q):
    xs=[p[0] for s in st for p in s if p!='Z']+[v for z in q for v in z[:4]];return min(xs),max(xs)
def rise(st,q,x0=None,x1=None):
    a,b=flat_x(st,q)
    if x0 is not None:a,b=x0,x1
    s=min(SLOPE,34/max(b-a,1));c=(a+b)/2
    return [[p if p=='Z' else (p[0],p[1]+s*(p[0]-c),*p[2:]) for p in t] for t in st],[z[:4]+[v+s*((z[0]+z[1])/2-c) for v in z[4:6]] for z in q]
def sh(st,dx,dy=0): return [[p if p=='Z' else (p[0]+dx,p[1]+dy,*p[2:]) for p in s] for s in st]
def shq(q,dx,dy=0): return [[*(v+dx for v in z[:4]),*(v+dy for v in z[4:6])] for z in q]
def box(cx,cy,w,h): return [cx-w/2,cx+w/2,cx-w/2,cx+w/2,cy+h/2,cy-h/2]
def ring(x0,y0,x1,y1,r=R): return [(x0,y0,r),(x1,y0,r),(x1,y1,r),(x0,y1,r),'Z']
def el(x=0,w=215,top=T,mid=300,r=100): return [(x,mid),(x+w,mid,55),(x+w,B,60),(x,B,R),(x,top,r)]
def pul(cx,y=720): return box(cx,y,258,165)
def build(tr):
    """tr: {name:(strokes,quads)} of phase-1 traced models, left edge at 0. returns {name:dict}"""
    D={}
    def put(n,f=(),q=(),t=(),tq=(),mods='',**o): D[n]=dict(f=list(f),q=list(q),t=list(t),tq=list(tq),mods=mods,**o)
    def t(n,dx=0): return sh(tr[n][0],dx)
    # ---------------------------------------------------------------- consonants
    ka=t('ka-tamil');ca=t('ca-tamil');nga=t('nga-tamil');pa=t('pa-tamil');ma=t('ma-tamil');lla=t('lla-tamil')
    nna=t('nna-tamil')
    C={}
    NB=[[(13,303),(258,303)],[(519,T),(306,T-50,170),(233,B)],[(713,T),(523,T-78,167),(523,B)]]  # nna's inner strokes, flat
    C['ka']=dict(t=ka,mods='traced ka',x=(0,624),i=(470,790),p=389)
    C['nga']=dict(t=nga,mods='traced nga',x=(0,801),i=(801,1090),p=520)
    C['ca']=dict(t=ca,mods='traced ca',x=(0,766),i=(523,854),p=448)
    C['pa']=dict(t=pa,mods='traced pa',x=(0,406),i=(406,700),p=203)
    C['ma']=dict(t=ma,mods='traced ma',x=(0,564),i=(409,745),p=330)
    C['lla']=dict(t=lla,mods='traced lla',x=(0,757),i=(600,900),p=370)
    C['nna']=dict(t=nna,mods='traced nna body + stem',x=(0,1208),i=(977,1345),p=640)
    C['nya']=dict(f=[el(210,205,r=95)+[(960,T)],[(700,T),(700,F)],[(700,290),(910,290,R),(910,U1,110),(0,U1,110),(0,320,55),(110,320)]],mods='traced lla_usign without its first stem',x=(0,960),i=(770,1070),p=600)
    C['tta']=dict(f=[[(0,TOP),(0,B),(570,B)]],mods='pa left stem and base',x=(0,570),p=290)
    C['ta']=dict(f=[[(641,T),(169,T),(169,M)],[(389,T),(389,B,95),(0,B,R),(0,M,R),(624,M,62),(624,TL,105),(0,TL,66),(0,TE)]],mods='ka head, bowl; descender depth of ka_usign',x=(0,641),i=(470,790),p=389)
    C['na']=dict(f=[[(0,F+8),(0,T),(600,T)],[(265,T),(265,F+8)],[(265,300),(500,300,R),(500,TL,100),(0,TL,66),(0,TE)]],mods='ra_usign stems, bar and bowl; ta tail',x=(0,600),i=(330,740),p=290)
    C['nnna']=dict(f=[[(0,300),(262,300)],[(980,T),(0,T,102),(0,B,54),(522,B,54),(522,T)],[(520,T),(306,T-22,150),(236,B)],[(745,T),(745,F)]],mods='nna loops 1-2, stem, bar',x=(0,980),i=(745,1110),p=520)
    C['ya']=dict(f=[[(0,TOP),(0,B,90),(300,B)],[(255,TOP),(255,B),(590,B),(590,TOP)]],mods='pa base and stems',x=(0,590),i=(590,890),p=300)
    C['ra']=dict(f=[[(0,F+30),(0,T),(590,T)],[(290,T),(290,8),(262,6),(-205,-128)]],mods='ra.init divided by 1.56; ra_usign stems',x=(0,590),i=(360,730),p=270)
    C['rra']=dict(f=[[(0,F+8),(0,T,85),(290,T)],[(265,F+8),(265,T,85),(555,T,95),(555,TL,105),(0,TL,66),(0,TE)]],mods='ma arch twice; ta tail',x=(0,555),i=(410,745),p=280)
    C['la']=dict(f=[el(0,205)+[(385,T,90),(385,B,R),(660,B,90),(660,470,30),(620,TOP+8)]],mods='lla loop and arch; ma arch inverted',x=(0,660),i=(630,950),p=330)
    C['va']=dict(f=[el(0,215)+[(400,T,90),(400,B)],[(310,B),(700,B),(700,TOP)]],mods='lla loop; nga base and right stem',x=(0,700),i=(700,990),p=360)
    C['llla']=dict(t=ma[:1]and [ [(p[0],p[1],*p[2:]) for p in ma[0][:3]]+[(564,B+10,80),(254,B-2),(254,-205,80),(0,-205,60),(0,-95,45),(80,-95)], [(300,B-2),(0,35),(0,573)] ],f=[[(254,-85),(520,-85)]],mods='ma; hook of ra_usign',x=(0,564),i=(409,745),p=330)
    C['ja']=dict(f=[[(230,T),(230,320,58),(0,320,58),(0,T,R),(650,T,95),(650,150,85),(0,150,70),(0,U2+20,80),(290,U2+20,60),(400,-20,70),(660,-20,60),(660,U2+20,60),(430,U2+20,60),(430,-30)],[(420,T),(420,300)]],mods='bowls of ka, radii of kit',x=(0,650),i=(530,850),p=330)
    C['sha']=dict(f=[[(0,TOP),(0,B,85),(262,B,85),(262,T),(790,T)],[(526,T),(526,B,70),(790,B,70),(790,T+45)]],mods='ya left curve; aasign bar',x=(0,790),i=(790,1090),p=400)
    ssa=lambda x=0:[el(x,215)+[(x+400,T,90),(x+400,B)],[(x+310,B),(x+1010,B),(x+1010,325),(x+590,325,62),(x+590,T,70),(x+800,T,70),(x+800,325),(x+735,-190)]]
    C['ssa']=dict(f=ssa(),mods='va; ka bowl as upper loop',x=(0,1010),i=(700,1150),p=690)
    C['sa']=dict(f=[el(0,205)+[(400,T)],[(400,F+8),(400,T,85),(655,T,85),(655,B,80),(900,B,90),(900,470,30),(862,TOP+8)]],mods='lla loop; ma arch; la right curve',x=(0,900),i=(870,1190),p=460)
    C['ha']=dict(f=[el(0,205)+[(385,T,90),(385,B)],[(300,B),(640,B),(640,T,85),(900,T)],[(890,F+8),(890,T,85),(1170,T,95),(1170,TL,105),(0,TL,66),(0,TE)]],mods='va + rra',x=(0,1170),i=(1030,1365),p=600)
    cs=[[(0+p[0],*p[1:]) for p in s] for s in ca]
    cs[1]=[(700,350)]+cs[1][1:]
    C['ka_ssa']=dict(t=cs,f=ssa(700),mods='traced ca crossbar into ssa',x=(0,1710),i=(1400,1850),p=1390)
    for n,c in C.items(): put(n+'-tamil',c.get('f',()),(),c.get('t',()),(),c['mods'],x=c['x'])
    # ---------------------------------------------------------------- pulli, i, ii
    def comb(n,suf,f,q=(),drop=None,mods='',x=None,**o):
        c=C[n];put(f'{n}_{suf}-tamil',list(c.get('f',()))+list(f),q,c.get('t',()),(),c['mods']+'; '+mods,x=x or c['x'],**o)
    for n,c in C.items():
        comb(n,'pulli',[],[pul(c['p'])],mods='pulli')
        if n=='tta':
            comb(n,'isign',[[(265,B),(265,T,85),(470,T,85),(470,B),(415,-190)]],mods='ma arch, leg')
            comb(n,'iisign',[[(265,B),(265,T,95),(620,T,60),(620,375,52),(440,375,52),(440,T)]],mods='ii eye',x=(0,620));continue
        a,b=c['i'];s=T-10
        if n in('pa','nga','va','ya'): s=B+60
        if n in('la','sa'): s=560
        comb(n,'isign',[[(a,s),(a,I_,105),(b,I_,100),(b,F)]],mods='traced isign',x=(c['x'][0],b))
        comb(n,'iisign',[[(a,s),(a,II,105),(a+400,II,70),(a+400,EYE,56),(a+215,EYE,56),(a+215,II)]],mods='isign start; ii eye',x=(c['x'][0],max(c['x'][1],a+400)))
    # ---------------------------------------------------------------- u / uu
    HOOK=[(0,320,55),(112,320)]; CURL=[(0,T,80),(205,T,55),(205,372,55),(0,372)]
    def sweep(xs,ys,xr,xl,end,yb=U1,r0=R): return [(xs,ys),(xr,ys,r0),(xr,yb,110),(xl,yb,110)]+[(xl+p[0],*p[1:]) for p in end]
    def u(n,suf,f,x,mods,t=(),q=()): put(f'{n}_{suf}-tamil',f,q,t,(),mods,x=x)
    # outer sweeps: ka ca(uu) ma ra lla llla nya
    def kau(end): return [[(774,T),(284,T),(284,M+15)],[(510,T),(510,82,92),(157,82,92),(157,M+15,84),(742,M+15,105),(742,-95,70),(0,-95,91)]+end]
    put('ka_uusign-tamil',[[(730-0,T),(169,T),(169,M)],[(448,T),(448,B,105),(0,B,R),(0,M,58),(600,M)],
        [(590,205),(765,205,45),(765,B,45),(590,B,52),(590,M+60,85),(945,M+60,85),(945,B)],[(870,B),(1120,B)]],mods='ca body; va in small',x=(0,1120))
    put('ra_uusign-tamil',[[(205+160,F+14),(205+160,T),(205+660,T)],[(615,T),(615,F+14)],sweep(615,300,865,0,CURL)],mods='ra_usign; eye',x=(0,865))
    put('lla_uusign-tamil',[el(390,195,r=95)+[(1170,T)],[(760,T),(760,F+8)],[(970,T),(970,F+8)],sweep(970,290,1185,0,CURL)],mods='lla_usign; eye',x=(0,1185))
    def mau(end,d): return [[(d,TOP),(d,B),(d+564,B,90),(d+564,T,82),(d+254,T,68),(d+254,B)],[(d+430,B),(d+430,U1,110),(0,U1,110)]+end]
    put('ma_usign-tamil',mau(HOOK,240),mods='ma; ra_usign sweep',x=(0,804))
    put('ma_uusign-tamil',mau(CURL,365),mods='ma; sweep with eye',x=(0,929))
    def lllau(end,d): return [[(d,TOP),(d,B),(d+564,B,90),(d+564,T,82),(d+254,T,68),(d+254,BAR-2),(d+564,BAR-2,64),(d+564,U2,70),(0,U2,110)]+end]
    put('llla_usign-tamil',lllau(HOOK,240),mods='llla; ra_usign sweep',x=(0,804))
    put('llla_uusign-tamil',lllau(CURL,365),mods='llla; sweep with eye',x=(0,929))
    d=230;put('ca_uusign-tamil',[[(d+640,T),(d+190,T),(d+190,M)],[(d+400,T),(d+400,B,95),(d,B,R),(d,M,62),(d+760,M)],[(d+640,M),(d+640,F)],sweep(d+640,175,d+860,0,HOOK,r0=62)],mods='ca; ra_usign sweep',x=(0,d+860))
    # stem carried down
    ps=[[(0,601),(0,B),(406,B)],[(406,TOP),(406,-205)]]
    ys=[[(0,TOP),(0,B,90),(300,B)],[(255,TOP),(255,B),(590,B)],[(590,TOP),(590,-205)]]
    vs=C['va']['f'][:1]+[[(310,B),(700,B)],[(700,TOP),(700,-205)]]
    ns=nga[:3]+[[(394,34),(801,49)],[(801,572),(801,-190)]]
    put('pa_usign-tamil',ps,mods='pa; stem carried down',x=(0,406));put('ya_usign-tamil',ys,mods='ya; stem carried down',x=(0,590))
    put('va_usign-tamil',vs,mods='va; stem carried down',x=(0,700));put('nga_usign-tamil',(),(),ns,mods='nga; stem carried down',x=(0,801))
    put('ca_usign-tamil',[[(640,M),(640,F)]],(),ca,mods='ca; free stem',x=(0,766))
    def tailhook(xs,x0): return [(xs,B+10),(xs+190,B+10,64),(xs+190,U2,95),(x0,U2,64),(x0,BAR-8,52),(x0+115,BAR-8)]
    def cut(s,y=-62): s=copy.deepcopy(s);s[-1][-1]=(s[-1][-1][0],y);return s
    put('pa_uusign-tamil',cut(ps)+[tailhook(406,0)],mods='pa; ra_usign bowl and hook',x=(0,596));put('ya_uusign-tamil',cut(ys)+[tailhook(590,0)],mods='ya; bowl and hook',x=(0,780))
    put('va_uusign-tamil',cut(vs)+[tailhook(700,0)],mods='va; bowl and hook',x=(0,890));put('nga_uusign-tamil',[tailhook(801,60)],(),cut(ns),mods='nga; bowl and hook',x=(0,991))
    # double sweep: body right side runs under and back to a new stem
    def dbl(body,side,xR,uu):  # side: open path that ends going down the right side
        s=side+[(side[-1][0],U2,95),(0,U2,66),(0,BAR,62),(xR,BAR),(xR,T if uu else TOP)]
        o=body+([s[:-1]+[(xR,T),(xR+500,T)],[(xR+260,T),(xR+260,BAR+20)]] if uu else [s]);return o
    n1=[[(0,300),(262,300)],[(745,T),(0,T,102),(0,B,54),(522,B,54),(522,T)],[(520,T),(306,T-22,150),(236,B)]]
    nn=NB+[[(870,T),(0,T,102),(0,B,45),(754,B,54),(754,T)]]
    BO={'nna':(nn,[(740,T),(985,T,95)],1200),'ta':([C['ta']['f'][0],[(389,T),(389,B,95),(0,B,R),(0,M,R),(400,M)]],[(380,M),(624,M,62)],835),
        'na':(C['na']['f'][:2],[(265,300),(500,300,R)],715),'nnna':(n1,[(510,T),(765,T,95)],980),
        'rra':([C['rra']['f'][0],[(265,F+8),(265,T,85),(310,T)]],[(300,T),(555,T,95)],770),
        'la':([el(0,205)+[(385,T,90),(385,B,R),(660,B,90),(660,470,30),(620,TOP+8)]],[(560,B+8),(560,B)],870),
        'nya':([el(0,205,r=95)+[(740,T)],[(480,T),(480,F+8)]],[(480,290),(690,290,R)],905)}
    for n,(b,s,xR) in BO.items():
        m=C[n]['mods']+'; sweep and pa stem'
        for suf,uu in(('usign',0),('uusign',1)):
            st=dbl(b,s,xR,uu)
            if n=='la': # the tail leaves the bottom of the right curve
                st=b+([ [(545,B),(545,U2,90),(0,U2,66),(0,BAR,62),(xR,BAR),(xR,T),(xR+500,T)],[(xR+260,T),(xR+260,BAR+20)]] if uu else [[(545,B),(545,U2,90),(0,U2,66),(0,BAR,62),(xR,BAR),(xR,TOP)]])
            put(f'{n}_{suf}-tamil',st,mods=m+('; aasign' if uu else ''),x=(0,xR+(500 if uu else 0)))
    put('tta_usign-tamil',[[(205,TOP),(205,F)],[(205,300),(430,300,R),(430,U1,110),(0,U1,115),(0,I_,130),(650,I_,115),(650,F)]],mods='tta stem; isign arch; ra_usign bowl',x=(0,650))
    put('tta_uusign-tamil',[[(205,TOP-10),(205,F)],[(205,300),(430,300,R),(430,U1,110),(0,U1,115),(0,I_,130),(650,I_,80),(650,540,56),(455,540,56),(455,I_)]],mods='tta_usign; eye',x=(0,650))
    # grantha u / uu hang from the head bar
    def gu(x,y=T): return [[(x,y),(x+400,y,75),(x+400,y-205,60),(x+195,y-205,60),(x+195,y)]]
    def guu(x,y=T): return [[(x,y),(x+440,y,62),(x+440,y-185,58),(x+240,y-185,58),(x+240,I_,105),(x+640,I_,105),(x+640,60,95),(x+330,60)]]
    GX={'ja':580,'sha':790,'ssa':760,'sa':655,'ha':1090,'ka_ssa':1460}
    for n,x in GX.items():
        g=C[n];y=T
        fs=copy.deepcopy(list(g.get('f',())))
        if n=='sa': fs[1]=[(400,F+8),(400,T,85),(655,T,85),(655,B,80),(900,B,90),(900,T)];x=890
        if n in('ssa','ka_ssa'): x+= 250
        put(f'{n}_usign-tamil',fs+gu(x-(300 if n in('ssa','ka_ssa') else 0)+(0))  if n not in('ssa','ka_ssa') else fs+[[(x-300,T),(x+400,T,75),(x+400,T-205,60),(x+195,T-205,60),(x+195,T)]],(),g.get('t',()),mods=g['mods']+'; loop sign',x=(0,x+400))
        put(f'{n}_uusign-tamil',fs+guu(x)+([[(x-300,T),(x+20,T)]] if n in('ssa','ka_ssa') else []),(),g.get('t',()),mods=g['mods']+'; loop sign with arch',x=(0,x+640))
    # ---------------------------------------------------------------- shri
    put('shri-tamil',[[(0,TOP),(0,B),(265,B),(265,T,85),(1130,T)],[(530,T),(530,F+8)],[(800,T),(800,F+8)],
        [(800,290),(1040,290,R),(1040,U2+15,110),(30,U2+15,66),(30,BAR,52),(140,BAR)],[(860,T-10),(860,II,105),(1260,II,70),(1260,EYE,56),(1075,EYE,56),(1075,II)]],mods='pa, aasign, ra_usign sweep, ii sign',x=(0,1130))
    # ---------------------------------------------------------------- old ligatures
    def tail3(xs,xe,xl): return [[(xs,T),(xe,T,82),(xe,308,58),(xe-125,308)],[(xe-125,308),(xe+75,308,66),(xe+75,U1-10,112),(xl,U1-10,108),(xl,170,50),(xl+45,270)]]
    put('nna_aasign-tamil.old',tail3(740,1000,-195)+NB+[[(780,T),(0,T,102),(0,B,45),(754,B,54),(754,T)]],mods='nna loops; notch and sweep as in the ad\'s old form; ra_usign sweep',x=(-195,1075))
    put('nnna_aasign-tamil.old',n1[:1]+[[(545,T),(0,T,102),(0,B,54),(522,B,54),(522,T)]]+n1[2:]+tail3(510,790,-195),mods='nnna loops; notch and sweep',x=(-195,865))
    put('rra_aasign-tamil.old',[C['rra']['f'][0],[(265,F+8),(265,T,85),(310,T)]]+tail3(300,560,-195),mods='rra arches; notch and sweep',x=(-195,635))
    trunk=[[(-378,700),(-378,420,54),(-578,420,54),(-578,700,88),(-175,700,100),(-175,345,50),(-615,22)],[(-455,128),(0,128)]]
    for n in('nna','la','lla','nnna'):
        c=copy.deepcopy(C[n])
        if n=='la': c['f']=[el(0,205)+[(385,T,90),(385,B,R),(660,B,90),(660,T,90),(280,T)]]   # right arm curls back to the arch, as in the ad's பாலையா
        put(f'{n}_aisign-tamil.old',list(c.get('f',()))+trunk,(),c.get('t',()),mods=c['mods']+'; trunk after the ad, eye of ii sign',x=(-615,c['x'][1]))
    # ---------------------------------------------------------------- signs
    put('aasign-tamil',t=t('aasign-tamil'),mods='traced',x=(0,533))
    put('aisign-tamil',t=tr['aisign-tamil'][0],tq=tr['aisign-tamil'][1],mods='traced',x=(0,770))
    es=[(0,300),(205,300,55),(205,B,50),(0,B,55),(0,T,98),(430,T,98),(430,F-6)]
    put('esign-tamil',[es],mods='esign.init divided by 1.56',x=(0,430))
    cw,h,cg=EEW,EEH,EEG   # squared C: one left stem, an inward curl below and its mirror image above, both ending inside the C
    ees=[(cg,T-h),(cw,T-h,55),(cw,T,55),(0,T,55),(0,B,55),(cw,B,55),(cw,B+h,55),(cg,B+h)]
    put('eesign-tamil',[ees],mods='squared C with mirrored inward curls',x=(0,cw))
    dc=lambda x:[box(x+150+130*math.cos(a*math.pi/4),300+130*math.sin(a*math.pi/4),46,46) for a in range(8)]
    put('uni25CC',q=dc(0),mods='pulli squares',x=(0,300),adv=1)
    put('isign-tamil',[[(0,F+500),(0,I_,105),(330,I_,100),(330,F)]],mods='traced isign (from nna_isign, ca_isign)',x=(0,330))
    put('iisign-tamil',[[(0,F+500),(0,II,105),(400,II,70),(400,EYE,56),(215,EYE,56),(215,II)]],mods='isign start, eye',x=(0,400))
    put('usign-tamil',gu(0),mods='grantha u loop (spacing form)',x=(0,400));put('uusign-tamil',guu(0),mods='grantha uu (spacing form)',x=(0,640))
    put('pulli-tamil',q=[pul(0)],mods='traced pulli',x=(0,0))
    put('aulengthmark-tamil',t=lla,mods='traced lla',x=(0,757))
    aa=t('aasign-tamil')
    put('osign-tamil',[es],dcq(dc,560),[*sh(aa,1010)],mods='esign, dotted circle, aasign',x=(0,1543))
    put('oosign-tamil',[ees],dcq(dc,395),[*sh(aa,845)],mods='eesign, dotted circle, aasign',x=(0,1543))
    put('ausign-tamil',[es],dcq(dc,560),[*sh(lla,1010)],mods='esign, dotted circle, lla',x=(0,1767))
    # ---------------------------------------------------------------- vowels
    a=[[(400,T),(400,330,55),(200,330,55),(200,T,85),(600,T,98),(600,B,110),(0,B,72),(0,195,66),(800,195)],[(800,TOP),(800,F)]]
    put('a-tamil',a,mods='ka bowl, lla loop, pa stem',x=(0,800))
    put('aa-tamil',a[:1]+[[(800,TOP),(800,-72)],tailhook(800,560)],mods='a; ra_usign bowl and hook',x=(0,990))
    put('i-tamil',[[(790,F),(790,I_,130),(40,I_,140),(40,112,25),(372,-250,25),(645,-250,72),(645,22,60),(-60,22,60),(-60,-250,72),(248,-250,25),(580,112,25),(580,T,90),(215,T,80),(215,300,55),(400,300,55),(400,T)]],mods='isign arch; a eye; crossing under-loops',x=(-60,790))
    put('ii-tamil',[[(0,F),(0,T),(760,T)],[(420,T),(420,F)]],[box(210,275,125,125),box(630,275,125,125)],mods='aasign; square dots from pulli',x=(0,760))
    uv=[(240,T),(240,352,52),(35,352,52),(35,T,80),(460,T,92),(460,198,76),(0,198,70),(0,B,70)]
    put('u-tamil',[uv+[(800,B)]],mods='a eye; ka base bar',x=(0,800))
    put('uu-tamil',[uv+[(1300,B)],[(640,370),(815,370,48),(815,192,48),(640,192,52),(640,T,85),(1330,T)],[(980,T),(980,146)],[(1160,T),(1160,146)]],mods='u; lla raised on the bar',x=(0,1330))
    e=[(0,302),(208,302,50),(208,B,52),(0,B,60),(0,T,88),(785,T)]
    put('e-tamil',[e,[(474,T),(474,F)]],mods='e.init divided by 1.56',x=(0,785))
    put('ee-tamil',[e,[(474,T),(474,8),(440,0),(190,-128)]],mods='e; ra leg',x=(0,785))
    put('ai-tamil',[[(230,T),(230,320,58),(0,320,58),(0,T,R),(660,T,95),(660,150,85),(0,150,70),(0,U2+20,80),(660,U2+20,80),(660,35)],[(420,T),(420,300)],[(330,U2+20),(330,-5)]],mods='ja top; ka bowls',x=(0,660))
    def o(loop): return [el(0,205)+[(690,T,98),(690,315,60),(455,315)],[(455,465),(455,U2+(-20 if loop else 15),92)]+([(110,U2-20,60),(110,-95,50),(290,-95,50),(290,U2-20)] if loop else [(150,U2+15,80),(150,-50)]),[(455,B),(740,B)]]
    put('o-tamil',o(0),mods='lla loop; ka bowl; ta tail',x=(0,740));put('oo-tamil',o(1),mods='o; closed tail loop',x=(0,740))
    put('au-tamil',o(0),(),sh(lla,890),mods='o + traced lla',x=(0,1650))
    # ---------------------------------------------------------------- anusvara, aytham, om
    put('anusvara-tamil',[ring(0,620,190,800,62)],mods='ring',x=(0,190))
    put('aytham-tamil',[ring(0,B,195,235,64),ring(330,B,525,235,64),ring(165,365,360,T+5,64)],mods='kit rings',x=(0,525))
    put('om-tamil',[[(0,500),(215,500,50),(215,330,50),(0,330,55),(0,I_,110),(740,I_,110),(740,470,62),(500,470)],[(500,620),(500,U2+15,92),(-25,U2+15,80),(-25,140)],[(500,20),(780,20)]],[box(300,200,66,58)],mods='o enlarged; ma_pulli in small (stroke 60)',x=(-25,780),
        thin=[[(95,120),(95,-70),(375,-70),(375,120,42),(235,120,42),(235,-70)]])
    # ---------------------------------------------------------------- Tamil digits & symbols
    put('zero-tamil',[ring(0,B,360,T,125)],mods='kit ring',x=(0,360))
    put('one-tamil',(),(),ka,mods='traced ka',x=(0,624));put('two-tamil',[uv+[(700,B)]],mods='u',x=(0,700))
    put('three-tamil',[[(0,F),(0,T),(590,T)],[(290,T),(290,F)],[(300,285),(560,305,85),(540,B)],[(390,B),(860,B)]],mods='nga without right stem',x=(0,860))
    put('four-tamil',[[(560,T),(190,T),(190,M)],[(400,T),(400,B,95),(0,B,R),(0,M,58),(770,M),(770,TOP)]],mods='ca; stem',x=(0,770))
    put('five-tamil',[[(230,F+14),(230,T),(730,T)],[(480,T),(480,F+14)],[(480,300),(735,300,R),(735,U1,110),(0,U1,115),(0,I_,130),(560,I_,70),(690,680)]],mods='ra_usign; isign arch',x=(0,735))
    put('six-tamil',[[(660,T),(190,T),(190,M)],[(400,T),(400,B,95),(0,B,R),(0,M,58),(900,M)],[(590,M),(590,F)],[(790,M),(790,F)]],mods='ca; two stems',x=(0,900))
    put('seven-tamil',[e,[(474,T),(474,F)]],mods='e',x=(0,785));put('eight-tamil',a,mods='a',x=(0,800))
    put('nine-tamil',[[(700,T),(169,T),(169,M)],[(420,T),(420,B,95),(0,B,R),(0,M,58),(570,M)],[(560,205),(735,205,45),(735,B,45),(560,B,52),(560,M+60,85),(920,M+60,85),(920,110,40),(860,10)]],mods='ca; va in small',x=(0,920))
    put('ten-tamil',[[(0,TOP),(0,B,90),(300,B)],[(265,TOP),(265,B,85),(590,B,105),(590,I_,125),(330,I_,40),(290,I_-40)]],mods='ya; isign arch',x=(0,590))
    put('hundred-tamil',[[(0,F),(0,T,85),(300,T)],[(265,T),(790,T)],[(280,T),(280,F)],[(540,T),(540,F)]],mods='rra arch, aasign',x=(0,790))
    put('thousand-tamil',[[(640,T),(190,T),(190,M)],[(400,T),(400,B,95),(0,B,R),(0,M,58),(850,M)],[(610,M),(610,F+8)],[(610,205),(830,205,66),(830,TL,95),(0,TL,66),(0,TE)]],mods='ca; na tail',x=(0,850))
    put('day-tamil',[el(0,215)+[(400,T,90),(400,B)],[(310,B),(720,B)]],mods='va without stem',x=(0,720))
    def mini(x,y): return [[(x,y+118),(x+165,y+118,44),(x+165,y,44),(x,y,44),(x,y+235,80),(x+330,y+235,80),(x+330,y)],[(x+275,y),(x+490,y)]]
    put('month-tamil',(),(),ma,thin=mini(520,650)+[[(420,T),(420,768,60),(530,768)]],mods='traced ma; va in small',x=(0,1010))
    put('year-tamil',[el(210,215)+[(610,T,90),(610,B)],[(520,B),(860,B),(860,T),(1370,T)],[(1120,T),(1120,F+14)],[(1120,300),(1370,300,R),(1370,U1-5,130),(0,U1-5,140),(0,I_,150),(1560,I_,130),(1560,B,85),(1820,B,90),(1820,470,30),(1780,TOP)]],mods='va, ra_usign, la curve, isign arch',x=(0,1820))
    put('debit-tamil',[[(0,TOP),(0,B),(406,B)],[(406,TOP),(406,U2,95),(0,U2,66),(0,BAR,62),(680,BAR),(680,TOP)]],mods='pa; double sweep',x=(0,680))
    put('credit-tamil',[[(0,302),(208,302,50),(208,B,52),(0,B,60),(0,T,88),(720,T)],[(420,T),(420,F)],[(420,230),(620,230)],[(610,205),(785,205,45),(785,B,45),(610,B,52),(610,M+30,85),(960,M+30,85),(960,B)],[(890,B),(1130,B)]],mods='e; va in small',x=(0,1130))
    put('asabove-tamil',[[(0,300),(170,300,45),(170,B,45),(0,B,60),(0,I_,120),(490,I_,115),(490,B,55),(320,B,55),(320,T,85),(760,T,90),(760,B)],[(670,B),(1370,B),(1370,325),(950,325,62),(950,T,70),(1160,T,70),(1160,325),(1095,-190)]],mods='esign arch, loop, ssa',x=(0,1370))
    put('rupee-tamil',[[(230,F+14),(230,T),(730,T)],[(480,T),(480,F+14)],[(480,300),(735,300,R),(735,U1,110),(0,U1,115),(0,783,110),(215,783)]],thin=mini(210,680),mods='ra_usign; va in small',x=(0,735))
    put('number-tamil',C['na']['f'],thin=mini(640,650)+[[(550,T),(550,768,55),(650,768)]],mods='na; va in small',x=(0,1130))
    # ---------------------------------------------------------------- Latin & punctuation (top 700)
    H=655;Y=350
    W=350
    put('zero',[ring(0,B,W,H,130)],mods='kit',x=(0,W));put('one',[[(20,505),(165,H-30)],[(170,H+45),(170,0)]],mods='kit',x=(0,170),adv=0)
    put('two',[[(0,560,40),(0,H,95),(W,H,95),(W,390,90),(0,130,30),(0,B),(W+15,B)]],mods='kit',x=(0,W))
    put('three',[[(0,H),(W,H,95),(W,Y+5,80),(110,Y+5)],[(110,Y+5),(W,Y+5,80),(W,B,95),(0,B)]],mods='kit',x=(0,W))
    put('four',[[(270,0),(270,H+45)],[(262,H-20),(0,215),(0,165),(W+50,165)]],mods='kit',x=(0,W+50))
    put('five',[[(W-10,H),(0,H),(0,400),(W,400,90),(W,B,95),(-10,B)]],mods='kit',x=(0,W))
    put('six',[[(W-20,H),(0,H,120),(0,B,95),(W,B,95),(W,390,90),(0,390)]],mods='kit',x=(0,W))
    put('seven',[[(0,H),(W,H),(W,H-90,40),(110,0)]],mods='kit',x=(0,W))
    put('eight',[[(0,Y+10,70),(W,Y+10,70),(W,B,90),(0,B,90),'Z'],[(25,Y+10,65),(W-25,Y+10,65),(W-25,H,85),(25,H,85),'Z']],mods='kit',x=(0,W))
    put('nine',[[(20,B),(W,B,120),(W,H,95),(0,H,95),(0,310,90),(W,310)]],mods='kit',x=(0,W))
    dot=lambda x,y:box(x,y,113,113)
    put('period',q=[dot(0,57)],mods='exclam dot',x=(0,0));put('comma',q=[[-57,57,-85,-5,114,-105]],mods='exclam dot, cut',x=(0,0))
    put('colon',q=[dot(0,57),dot(0,450)],mods='exclam dot',x=(0,0));put('semicolon',q=[[-57,57,-85,-5,114,-105],dot(0,450)],mods='exclam dot',x=(0,0))
    put('question',[[(0,800,40),(0,950,95),(340,950,95),(340,640,90),(170,480,40),(170,255)]],[dot(170,57)],mods='exclam height and dot; kit',x=(0,340))
    put('hyphen',[[(0,300),(290,300)]],mods='kit',x=(0,290));put('quotesingle',q=[[-50,50,-36,36,1010,740]],mods='exclam taper',x=(0,0))
    put('quotedbl',q=[[-50,50,-36,36,1010,740],[150,250,164,236,1010,740]],mods='exclam taper',x=(0,200))
    put('parenleft',[[(200,1000),(0,1000,170),(0,-150,170),(200,-150)]],mods='kit',x=(0,200),flat=1);put('parenright',[[(0,1000),(200,1000,170),(200,-150,170),(0,-150)]],mods='kit',x=(0,200),flat=1)
    put('slash',[[(0,-60),(400,1000)]],mods='kit',x=(0,400),flat=1)
    put('uni0964',[[(0,I_),(0,-60)]],mods='pa stem',x=(0,0));put('uni0965',[[(0,I_),(0,-60)],[(210,I_),(210,-60)]],mods='pa stem',x=(0,210))
    put('uni20B9',[[(0,H),(440,H)],[(0,455),(440,455)],[(100,H),(330,H,95),(330,265,95),(0,265)],[(110,265),(370,0)]],mods='kit',x=(0,440))
    return D
def dcq(dc,x): return dc(x)
