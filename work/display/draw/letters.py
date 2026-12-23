"""All Tamil letterforms. Each consonant: base geometry + how signs attach."""
from kit import *
G={};META={};SRC={}
class C: pass
def reg(n,g,src,**m):
    G[n+'-tamil' if not n.endswith('.') else n[:-1]]=g;SRC[n+'-tamil' if not n.endswith('.') else n[:-1]]=src;META[n+'-tamil' if not n.endswith('.') else n[:-1]]=m;return g
# ---- shared strokes
def V(x=0,tail=(),b=None,cb=None,top=568):
    """ring + arch of va/la/na.. : ring at lower left, stroke climbs the left side and arches right"""
    p=[(58,300,30),(120,372,50),(206,348,76),(248,222,104),(219,100,88),(148,48,74),(78,102,80),(44,250,92),(76,430,96),(160,540,92),(268,top+6,80)]
    return S([(x+a,y,w) for a,y,w in p]+[(x+a,y,w) for a,y,w in tail],b=b,cb=cb)
def bowl(x=0,k=1.0):  # right bowl of ta, from the stem at x+505
    return [(x+500,390,60),(x+590,388,66),(x+668,245,127)]
def headj(x0,x1,y0=606,slope=6,te=126):
    """head stroke growing out of an arch (left end buried in the arch)"""
    L=x1-x0;y1=y0+L*np.tan(np.radians(slope))
    return Q((x0,y0-62),(x0,y0-14),((x0+.12*L,y0),(x0+.7*L,y0+.55*(y1-y0)),(x1,y1)),(x1-17,y1-te-10),((x1-70,y1-te-6),(x0+.6*L,y0-88),(x0+.35*L,y0-92)),((x0+.2*L,y0-92),(x0+.08*L,y0-84),(x0,y0-62)))
def lbar(x1,x0=318):
    return Q((x0,-2),((x0+70,20),(x0+160,18),(x1,12)),(x1,95),((x0+190,97),(x0+130,98),(x0+110,99)),((x0+40,90),(x0+16,50),(x0,-2)))
def foot(cx,w=142,y0=0,h=235):return clip(leg(cx-w/2,w,y0=y0),y1=y0+h)
RINGT=[(54,440,30),(104,488,46),(182,494,66),(246,420,88),(218,324,84),(140,288,78),(56,346,90),(38,466,98),(108,566,92),(240,594,86)]
OV=[(436,512,110),(546,300,142),(466,56,100),(388,64,78),(370,250,62)]
TAIL=[(610,75,112),(450,-35,74),(230,-108,72)]
def ta_tail(x=0,end=(20,-158,104)):
    return S(bowl(x)+[(x+a,y,w) for a,y,w in TAIL+[end]],cb=80)
def under(pre,xs,xl,yb=0,stemkw=None,uu=False,mid=None):
    """u-sign of thu: bowl sweeps left under the baseline, turns and runs right along it into a stem"""
    xr=pre[-1][0];m=mid or (xr+xl)/2
    r=S(pre+[(xr-42,75+yb,112),(m+70,-84+yb,88),(m-50,-114+yb,96),(xl+62,-100+yb,96),(xl+38,-42+yb,66),(xl+105,-6+yb,52),(xl+215,8+yb,48)])
    b=Q((xl+90,-24+yb),((xl+250,-26+yb),(xs-120,16+yb),(xs+20,12+yb)),(xs+20,94+yb),((xs-120,92+yb),(xl+300,62+yb),(xl+90,42+yb)))
    if not uu:s=stem(xs,132,'bar',top=608,rise=-14)
    else:
        s=U(leg(xs,118,585,y0=24,fl=0).union(clip(leg(xs,118,585,y0=0,fl=0),y0=-4)),head(xs-28,xs+470,603,7),leg(xs+232,140))
    return U(r,b,s)
def hook(xl,xr,join,yb=0,curl=False):
    """left-hand u-sign: from the upper left, round under the letter and up into its right side"""
    st=[(xl-28,505,84),(xl-98,390,92),(xl-128,210,106),(xl-92,10,116),(xl+20,-128,114),(.5*(xl+xr),-184+yb,98)]
    if curl:
        st=[(xl-62,352,46),(xl-8,340,62),(xl+44,420,84),(xl+20,520,84),(xl-56,548,82),(xl-122,450,96),(xl-140,250,106),(xl-104,20,116),(xl+14,-126,114),(.5*(xl+xr),-184+yb,98)]
    return S(st+join,a=None,ca=None if curl else 5)
def stemI(xs,xe=None):return dict(ix=xs+18-594)
def loopI(x1):return dict(ix=x1-763)
# ---- ka family
ka=U(core,S([(498,392,62),(588,386,68),(664,238,128),(560,72,112),(400,44,90)]))
ka=U(core,S([(498,392,62),(588,386,68),(664,238,128),(560,74,108),(400,40,78),(300,40,60)]));reg('ka',ka,'ca core (loop, box, stem, head) + bowl of ta closed to the baseline',**loopI(728),cx=430)
reg('ta',U(core,ta_tail()),'ca core + bowl of ta, tail shortened',**loopI(728),cx=430)
# na: two legs + bowl and tail
def pi(x=0,w1=92,x2=250,x1=560,w2=142,y2=0):
    return U(head(x,x1,603,8),leg(x+14,w1),leg(x+x2,w2) if y2==0 else S([(x+x2+w2/2,560,w2),(x+x2+w2/2,y2,w2)]))
def mvp(P,dx,dy=0):return [(x+dx,y+dy,w) for x,y,w in P]
na=U(head(0,590,603,8),leg(16,68),S([(322,570,146),(321,330,142),(319,96,142)]),S(mvp(bowl(),-120)+[(495,72,112),(330,-40,76),(130,-104,72),(-60,-146,104)],cb=80))
reg('na',na,'head of ca, stems of ma, bowl and tail of ta',**loopI(590),cx=300)
# nga
nga=U(head(0,560,603,8),leg(16,68),S([(306,560,142),(305,186,138)]),S([(352,332,56),(462,368,66),(556,250,128),(510,60,108)]),
      bar(236,760,12,92),stem(728,146,'bar'))
reg('nga',nga,'head of ca, stems and bar of ya, bowl of ta',**stemI(728),cx=420)
# ca as traced
reg('ca',ca,'traced',ix=728-763,cx=430)
# pa
pa=U(stem(62,140,'barL'),stem(424,148,'bar',top=606,rise=30),bar(120,470,20,96,6))
reg('pa',pa,'left stem of ma, middle/right stems and bar of ya',**stemI(424),cx=330)
# tta
tta=U(stem(62,146,'barL'),Q((150,28),((270,28),(420,14),(560,-6)),(578,112),((470,98),(330,96),(150,96))))
reg('tta',tta,'left stem and bar of ma/ya',ix=0,cx=300)
reg('ma',ma,'traced',ix=8,cx=356);reg('ya',ya,'traced',**stemI(626),cx=520)
# ra
def rtail(x,w=142,ext=0):
    return U(S([(x+w/2+1,565,w),(x+w/2,300,w-2),(x+w/2-3,30,w-6)]),
             S([(x+w/2+30,66,96),(x+w/2-34,-10,98),(x-70-ext*.4,-84,82),(x-250-ext,-150,108)],cb=78))
ra=U(head(0,560,603,8),leg(16,68),rtail(268))
reg('ra',ra,'head of ca, thin leg of ta box, stem of ya, tail end of ta',**loopI(560),cx=290)
aa=U(head(0,540,603,8),leg(18,72),leg(262,144))
# la va
la=V(0,[(388,470,128),(446,250,128),(560,58,104),(690,170,112),(722,360,108),(668,560,80)],b='w',cb=26)
reg('la',la,'ring of i, bowls of ta/ma',ix=70,cx=420)
va=U(V(0,[(400,440,134),(422,260,138),(386,56,92)]),lbar(630),stem(600,148,'bar',top=604,rise=26))
reg('va',va,'ring of i, bar and stem of ya',**stemI(600),cx=430)
# llla
def llla_(x=0):
    return U(ma,S([(262,70,126),(262,-40,118),(275,-112,96)]),Q((222,-152),((300,-140),(400,-146),(468,-158)),(482,-58),((400,-66),(330,-62),(222,-68))),
             S([(292,-92,82),(212,-208,98),(108,-236,96),(22,-172,94),(62,-94,60),(120,-86,44)]))
reg('llla',llla_(),'ma traced + under-loop of thu',ix=8,cx=356)
lla=U(V(0,[(394,470,130),(430,250,140),(430,90,142)]),foot(430),headj(290,878,612,4.5),leg(608,146))
reg('lla',lla,'ring of i, head of ca, stem of ma',**loopI(878),cx=560)
# rra
def rra_(tail):return U(foot(66,88),foot(312),S([(64,90,88),(66,130,88),(74,390,84),(150,556,82),(240,540,98),(300,400,136),(312,200,140),(312,90,142)]),S([(322,390,44),(372,512,68),(466,572,80),(566,500,108),(606,320,128)]+tail))
RT=[(556,96,116),(400,-34,76),(200,-104,72),(0,-150,104)]
reg('rra',rra_(RT[:]) ,'bowl of ma, stems of ya, tail of ta',ix=-15,cx=390)
# nnna / nna
def oval(x):   # second bowl: down the right side, round, up the left side to the head
    return [(x,250,0)]
def N(k,x1=None,xs=None,leg_=True):
    st=[];x=0
    tail=[*OV]
    d=0
    path=list(tail)
    if k==2:
        path+=[(438,470,66),(556,574,80)]+mvp([(672,490,116),(774,290,142),(694,56,100),(616,64,78),(598,250,62)],34)
        d=262
    end=[(436+d,462,66),(516+d,552,74),(640+d,574,66)]
    return V(0,path+end),d
g,d=N(1);nnna=U(g,headj(560,962,604,7.5),leg(694,146));reg('nnna',nnna,'ring of i, oval of ma bowl, head of ca, stem of ma',**loopI(962),cx=560)
g,d=N(2);nna=U(g,headj(822,1224,604,7.5),leg(956,146));reg('nna',nna,'as nnna with a second oval',**loopI(1224),cx=680)
# e, ee
def e_(last):return U(V(0,[(350,582,70)]),headj(290,664,612,6),last)
e=e_(leg(400,146));ee=e_(rtail(400))
# nya
def nya_(tail,x=0,hd=720):return U(V(0,[(350,582,70)]),headj(290,hd,612,5.5),S([(462,570,146),(461,330,142),(459,90,142)]),foot(459),S([(505,350,58),(606,372,66),(712,232,130)]+tail))
nya=U(nya_([(640,20,118),(440,-150,100),(230,-194,100),(6,-134,112),(-118,20,116),(-150,220,106),(-116,410,92),(-40,540,84)]))
reg('nya',nya,'ring of i, head of ca, stem of ma, bowl of ta, left hook',**loopI(752),cx=430)
# grantha
ja=U(S(RINGT+[(348,520,112),(376,400,124),(372,296,118)]),
     S([(372,330,60),(416,500,92),(530,572,88),(646,470,118),(652,280,128),(530,120,96),(330,92,80),(150,70,92),(58,-40,112),(120,-172,112),(260,-178,100),(400,-70,92),(500,40,86),(590,20,92),(640,-80,112),(580,-180,100),(500,-140,92),(486,-50,70),(520,20,46)]))
reg('ja',ja,'ring and spiral of i, bowls of ma, under-sweep of thu',ix=20,cx=410)
sha=U(clip(ya,x1=300),S([(230,560,146),(230,300,146),(196,96,132)]),head(330,900,603,5),S([(420,560,130),(420,300,134),(380,90,124),(270,50,96),(180,70,88)]))
def sha_(x=0):
    a=S([(60,625,150),(62,480,104),(62,230,104),(104,90,92),(186,46,84),(270,110,108),(304,290,138),(306,560,142)],a='w')
    b=U(head(232,960,600,5),S([(588,560,142),(588,250,142),(628,100,106),(722,46,84),(816,110,108),(858,290,138),(862,580,140)]))
    return U(a,b)
sha=sha_();reg('sha',sha,'left bowl of ya, stems of ya, head of ca',**loopI(960),cx=560)
def xdiag(x,y0=-168,top=560):return S([(x+80,330,112),(x+52,140,126),(x+6,-60,118),(x-30,y0,136)],cb=8)
ssa=U(V(0,[(396,440,128),(424,280,132),(386,56,92)]),lbar(770),stem(728,120,'bar',top=420,rise=24,fl=.7),
      S([(560,150,70),(498,300,84),(488,450,96),(560,568,92),(650,500,104),(648,360,122),(606,150,126),(560,-60,116),(528,-160,136)],cb=8))
reg('ssa',ssa,'ring of i, bar and stem of ya, i-sign loop',ix=60,cx=470)
sa=U(V(0,[(392,470,132),(424,250,140),(424,90,142)]),foot(424),S([(432,410,56),(480,530,90),(566,574,94),(652,470,126),(690,240,130),(790,56,104),(908,170,112),(938,360,108),(884,560,80)],b='w',cb=26))
reg('sa',sa,'ring of i, stem of ma, bowls of ta/ma',ix=290,cx=560)
def ha_(tail):return U(foot(856),V(0,[(400,440,134),(422,260,138),(386,56,92)]),lbar(570),S([(604,20,146),(600,200,144),(608,400,134),(694,556,90),(792,540,102),(846,400,136),(856,200,140),(856,90,142)]),
      S([(862,380,56),(922,512,80),(1014,572,90),(1118,480,112),(1146,300,130)]+tail))
ha=ha_([(1096,60,118),(930,-58,86),(620,-96,78),(300,-100,80),(80,-150,104)]);reg('ha',ha,'va + arches of rra, tail of ta',ix=530,cx=660)
# ka_ssa : ka whose bar runs into ssa
kss=U(core,S([(498,382,82),(610,386,66),(690,300,92)]),mv(ssa,612));reg('ka_ssa',kss,'ca core joined to ssa',ix=672,cx=940,py=8)
# ---- signs
isg=U(clip(isign,x0=595).difference(box(637,500,845,668)),Q((597,566),(637,562),(637,668),(595.5,668)))
def isn(dx):return mv(isg,dx)
def iis(dx,dy=0):
    return mv(S([(614,575,52),(614,680,62),(668,776,88),(778,806,92),(872,742,96),(868,652,84),(796,622,72),(738,668,64),(760,728,56),(812,734,44)]),dx,dy)
CONS='ka nga ca nya tta nna ta na pa ma ya ra la va llla lla rra nnna ja sha ssa sa ha ka_ssa'.split()
def right(n):return G[n+'-tamil'].bounds[2]
def shoulder(x):
    """rra / ha have no head bar: a short head grows from the round shoulder into the foot of the i / ii sign"""
    return S([(x,570,72),(x+66,594,86),(x+128,610,108),(x+154,615,108)])
SH=dict(rra=486,ha=1034)
IX=dict(la=-10,ma=8)
for n in CONS:
    b=G[n+'-tamil'];m=META[n+'-tamil'];dx=m['ix']
    if n=='tta':continue
    if n not in('ma','ta'):reg(n+'_pulli',U(b,pulli(m['cx'],m.get('py',0))),n+' + traced triangle')
    if n in SH:b_=U(b,shoulder(SH[n]))
    else:b_=b
    if n!='ta':reg(n+'_isign',U(b_,isn(dx)),n+' + traced i-sign arc of ti')
    reg(n+'_iisign',U(b_ if n!='ta' else mv(U(core,ta_tail()),0),iis(dx)),n+' + i-sign arc closed into a ring')
reg('tta_pulli',U(tta,pulli(330)),'tta + triangle')
reg('tta_isign',U(tta,S([(292,70,64),(262,230,84),(300,430,96),(396,560,94),(500,500,104),(520,360,124),(470,130,122),(404,-90,118),(372,-196,136)],cb=8)),'tta + loop and diagonal')
reg('tta_iisign',U(tta,S([(410,60,58),(300,120,84),(262,280,100),(316,440,98),(430,500,92),(530,440,104),(520,330,92),(440,300,72),(392,352,62),(430,410,44)])),'tta + ringed curl')
# ---- u / uu
JR=lambda x,y=0:[(x-70,-96,114),(x+18,70,124),(x+22,230,116),(x-40,338,72),(x-110,344,60)]
def core_u():return U(core,S([(498,392,62),(560,390,64)]))
reg('ka_usign',U(core,hook(-58,690,[(610,-90,114),(700,80,124),(706,250,120),(620,382,70),(498,392,62)])),'ca core + ta bowl + left hook',)
reg('ka_uusign',U(core,S([(498,382,80),(620,388,66),(690,300,96),(660,180,92),(590,150,78),(536,210,80),(560,330,84),(660,430,92),(776,400,112),(810,240,120),(750,60,96)]),Q((700,14),((800,18),(880,10),(960,-8)),(976,108),((880,96),(800,94),(700,96)))),'ca core + curl and bar')
def tick(x,w=126):return S([(x+w/2+8,70,w),(x+w/2+4,-60,w-10),(x+w/2,-190,w+14)],b='w',cb=6)
def loopL(x0,xe):  # uu under-loop of puu, vuu ...: from the stem down, round left, curling back
    return S([(xe-30,30,116),(xe-34,-60,112),(xe-10,-130,60),(xe+80,-44,72),(xe+166,-60,100),(xe+168,-170,112),(xe+40,-262,98),(.5*(x0+xe),-276,92),(x0+50,-250,98),(x0+14,-176,84),(x0+90,-128,62),(x0+190,-138,56)],)
def puu(n,xs):
    b=G[n+'-tamil'];x0=b.bounds[0]
    return U(b,S([(xs+70,40,124),(xs+66,-150,116)]),S([(xs+80,-88,56),(xs+138,-50,64),(xs+194,-118,104),(xs+126,-226,98),(xs-30,-262,92),(x0+170,-258,92),(x0+52,-214,94),(x0+70,-140,70),(x0+190,-122,56)]))
for n,xs in(('nga',728),('pa',424),('ya',626),('va',600)):
    reg(n+'_usign',U(G[n+'-tamil'],tick(xs)),n+' + right stem carried below the line');reg(n+'_uusign',puu(n,xs),n+' + under-curl')
reg('ca_usign',U(ca,Q((560,340),((580,240),(600,120),(560,-14)),((600,8),(680,8),(742,-22)),((700,120),(706,240),(710,350)))),'ca traced + short stem')
def cauu():
    return U(core,Q((495,337),(500,420),((620,420),(700,436),(776,470)),(762,346),((700,346),(600,340),(495,337))),S([(640,380,128),(640,180,122),(640,120,124)]),hook(-58,800,[(700,-130,112),(812,0,122),(800,140,116),(740,196,70),(660,190,58)]))
reg('ca_uusign',cauu(),'ca + second stem and bowl + left hook')
reg('ta_pulli',U(G['ta-tamil'],tri_ta),'short-tailed ta + traced triangle')
reg('ta_isign',U(G['ta-tamil'],isn(loopI(728)['ix'])),'short-tailed ta + traced arc')
# under-loop group
reg('ta_uusign',under and U(core,under(bowl(),742,140,uu=True)),'ca core + under-loop of thu + aa-sign')
nab=U(head(0,590,603,8),leg(16,68),S([(322,570,146),(321,330,142),(319,110,142)]))
reg('na_usign',U(nab,under(mvp(bowl(),-120),640,-10)),'na + under-loop and stem of thu');reg('na_uusign',U(nab,under(mvp(bowl(),-120),640,-10,uu=True)),'na + under-loop + aa-sign')
nyb=nya_([],hd=700)
reg('nya_usign',U(nyb,under([(505,350,58),(606,372,66),(712,232,130)],820,20)),'nya + under-loop and stem of thu');reg('nya_uusign',U(nyb,under([(505,350,58),(606,372,66),(712,232,130)],820,20,uu=True)),'nya + under-loop + aa-sign')
lab=V(0,[(388,470,128),(446,250,128),(560,62,104)])
LAp=[(560,62,100),(690,180,112),(722,360,108),(664,560,76)]
def lau(uu):
    a=V(0,[(388,470,128),(438,280,128),(520,130,100),(590,120,92),(700,230,112),(722,380,108),(668,565,76)],cb=20)
    b=S([(560,150,70),(545,60,100),(450,-62,92),(300,-110,96),(110,-98,96),(82,-42,66),(150,-6,52),(260,8,48)])
    xs=800
    ba=Q((130,-24),((290,-26),(xs-120,16),(xs+20,12)),(xs+20,94),((xs-120,92),(330,62),(130,42)))
    s=stem(xs,132,'bar',top=608,rise=-14) if not uu else U(leg(xs,118,585,fl=.4),head(xs-28,xs+470,603,7),leg(xs+232,140))
    return U(a,b,ba,s)
reg('la_usign',lau(0),'la + under-loop and stem of thu');reg('la_uusign',lau(1),'la + under-loop + aa-sign')
def rrau(uu):
    base=U(S([(64,60,120),(66,130,88),(74,390,84),(150,556,82),(240,540,98),(300,400,136),(312,200,140),(312,60,140)]))
    pre=[(322,390,44),(372,512,68),(466,572,80),(566,500,108),(606,320,128)]
    return U(base,under(pre,700,20,uu=uu))
reg('rra_usign',rrau(0),'rra + under-loop and stem of thu');reg('rra_uusign',rrau(1),'rra + under-loop + aa-sign')
def nnu(k,uu):
    d=0 if k==1 else 262
    path=[*OV]
    if k==2:path+=[(438,470,66),(556,574,80)]+mvp([(672,490,116),(774,290,142),(694,60,100),(616,68,78),(598,250,62)],34)
    g=V(0,path+[(440+d,470,66),(532+d,566,84)]);pre=[(532+d,566,84),(656+d,530,108),(726+d,360,132)]
    return U(g,under(pre,831+d,40,uu=uu,mid=(300+d*.6)))
for n,k in(('nnna',1),('nna',2)):
    reg(n+'_usign',nnu(k,0),n+' + under-loop and stem of thu');reg(n+'_uusign',nnu(k,1),n+' + under-loop + aa-sign')
# left-hook group
def muH(curl):return U(ma,S([(262,70,132),(258,-10,120)]),hook(-20,360,[(250,-120,104),(268,20,122)],curl=curl))
reg('ma_usign',muH(0),'ma traced + left hook');reg('ma_uusign',muH(1),'ma traced + ringed left hook')
rab=U(head(0,560,603,8),leg(16,68),leg(268,142))
def ruH(curl):return U(rab,hook(-20,520,[(450,-100,114),(552,60,124),(556,230,116),(490,340,70),(400,330,58)],curl=curl))
reg('ra_usign',ruH(0),'ra + ta bowl + left hook');reg('ra_uusign',ruH(1),'ra + ta bowl + ringed left hook')
def zhuH(curl):return U(ma,S([(262,70,126),(262,-40,118),(275,-90,110)]),hook(-20,470,[(400,-170,104),(480,-90,104),(420,-24,72),(320,-52,56)],curl=curl,yb=-30))
reg('llla_usign',zhuH(0),'llla + left hook');reg('llla_uusign',zhuH(1),'llla + ringed left hook')
llab=U(V(0,[(394,470,130),(430,250,140),(430,90,142)]),foot(430),headj(290,878,612,4.5),leg(608,146))
def lluH(curl):return U(llab,hook(-20,900,[(790,-100,114),(890,60,124),(892,230,116),(830,340,70),(738,330,58)],curl=curl))
reg('lla_usign',lluH(0),'lla + ta bowl + left hook');reg('lla_uusign',lluH(1),'lla + ta bowl + ringed left hook')
reg('tta_usign',U(stem(262,140,190,top=604,rise=18),S([(320,250,60),(420,330,78),(500,240,122),(470,20,124),(350,-140,112),(200,-150,112),(80,-10,118),(40,240,110),(80,520,112),(210,740,118),(420,812,118),(590,730,118),(640,520,112),(640,300,112),(644,-6,136)],b='w'),),'stem of ya + enclosing curve (top arc of i)')
reg('tta_uusign',U(stem(262,140,190,top=604,rise=18),S([(320,250,60),(420,330,78),(500,240,122),(470,20,124),(350,-140,112),(200,-150,112),(80,-10,118),(40,240,110),(80,520,112),(210,740,118),(420,812,118),(570,750,112),(600,610,104),(520,540,84),(440,590,72),(470,670,60),(530,680,44)])),'as tu, ending in a ring')
# grantha u / uu : trailing hooks
def gu(x,y=0):return S([(x-60,480+y,70),(x+60,488+y,78),(x+190,440+y,112),(x+212,290+y,116),(x+130,200+y,96),(x+50,270+y,88),(x+70,370+y,80),(x+170,420+y,56)])
def guu(x):return S([(x-60,470,70),(x+80,480,78),(x+230,400,112),(x+220,250,112),(x+130,200,92),(x+60,290,96),(x+110,480,104),(x+280,590,108),(x+440,500,124),(x+470,280,132),(x+370,80,112),(x+190,40,104),(x+90,110,92)],b='w')
for n,x in(('ja',690),('sha',960),('ssa',880),('sa',1010),('ha',1170),('ka_ssa',1492)):
    b=G[n+'-tamil'];
    conn=dict(ja=684,sha=920,ssa=800,sa=930,ha=1164,ka_ssa=1412)[n]
    reg(n+'_usign',U(b,mv(gu(0,0),conn+40)),n+' + hooked u-sign');reg(n+'_uusign',U(b,mv(guu(0),conn+40)),n+' + hooked uu-sign')
# ---- vowels
def a_(x=0):return U(S([(300,300,50),(250,360,84),(276,470,100),(370,500,96),(420,400,112),(360,292,100),(230,262,88),(120,262,74),(52,190,96),(90,70,104),(250,28,112),(430,60,118),(560,220,122),(560,420,116),(440,560,104),(290,590,112),(170,520,116),(150,400,110),(200,300,90),(280,270,70)]))
a_core=U(S([(262,330,52),(210,392,92),(170,470,108),(256,580,110),(420,586,104),(560,470,112),(590,280,124),(480,80,124),(260,26,118),(90,64,110),(46,170,96),(110,262,78),(300,282,78),(640,274,92)]),
         S([(180,440,100),(212,330,92),(300,300,76),(392,360,88),(384,460,96),(300,540,76)]))
reg('a',U(a_core,stem(664,146,'free',top=606,rise=16)),'spiral of i, bowl of ca, stem of ya')
reg('aa',U(a_core,stem(664,140,40,top=606,rise=16),S([(734,90,136),(730,-70,122)]),S([(742,60,60),(836,122,78),(924,40,120),(880,-120,112),(730,-196,96),(560,-190,92),(494,-120,78),(570,-64,60),(650,-76,48)])),'a + curled foot')
reg('i',i_,'traced')
reg('ii',U(head(0,640,603,7),leg(20,120),leg(330,146),Point(226,285).buffer(58),Point(566,300).buffer(60)),'head of ca, stems of ma, two dots')
def u_(x1):return U(S(RINGT+[(384,480,122),(330,310,106),(190,206,80),(72,136,86),(62,72,84),(140,48,78),(260,50,80)]),Q((130,8),((400,18),(x1-200,14),(x1-16,-10)),(x1,112),((x1-200,96),(400,98),(130,88))))
reg('u',u_(860),'ring of i, bar of ya')
reg('uu',U(u_(1560),mv(sc(lla,.92,.80,(0,0)),590,96)),'u + lla on the bar')
reg('e',e,'ring of i, head of ca, stem of ma');reg('ee',ee,'e with the tail of ra')
ai=U(S(RINGT+[(348,520,112),(376,400,124),(372,296,118)]),
     S([(372,330,60),(416,500,92),(530,572,88),(650,470,118),(658,290,126),(546,130,100),(340,110,80),(160,96,96),(60,-10,112),(100,-160,116),(250,-196,108),(350,-110,112),(360,20,100)],b='w'),S([(330,-90,70),(420,-190,104),(550,-180,112),(616,-70,116),(590,40,96)],b='w'))
reg('ai',ai,'spirals of i, bowls of ma')
def o_(tail):
    return U(S([(58,300,30),(116,366,50),(198,342,74),(240,232,100),(214,122,84),(148,78,72),(80,124,80),(46,255,92),(76,430,98),(220,570,100),(430,592,104),(650,490,116),(706,310,124),(628,160,90),(536,200,80),(524,310,72),(580,424,54)]),
             S([(596,438,64),(474,392,74),(394,290,104),(402,130,112),(486,38,92)]),mv(tail,50))
ot=Q((400,-4),((500,10),(600,4),(690,-12)),(704,104),((600,90),(520,92),(400,92)))
reg('o',U(o_(U(ot,S([(500,50,70),(420,-90,110),(270,-196,108),(130,-150,108),(96,-84,88),(104,-36,66)],b='w')))),'spirals of i, foot of thu')
reg('oo',U(o_(U(ot,S([(500,50,70),(420,-90,110),(260,-196,104),(118,-150,100),(128,-62,80),(222,-48,78),(262,-116,70),(236,-180,58)])))),'o with a ringed foot')
reg('au',U(o_(U(ot,S([(500,50,70),(420,-90,110),(270,-196,108),(130,-150,108),(96,-84,88),(104,-36,66)],b='w'))),mv(lla,826)),'o + lla')
def ring(cx,cy,rx,ry,w=88,wt=62):return S([(cx+rx,cy,w),(cx,cy+ry,wt),(cx-rx,cy,w),(cx,cy-ry,wt)],closed=True)
reg('aytham',U(ring(150,120,100,96),ring(520,116,102,98),ring(338,480,98,94)),'three ring bowls of i')
# ---- spacing signs
reg('aasign',aa,'head of ca, thin leg, stem of ma')
reg('isign',mv(isg,-594),'traced arc of ti')
reg('iisign',mv(iis(0),-594),'arc of ti closed into a ring')
reg('usign',U(gu(60)),'hooked u-sign');reg('uusign',U(guu(60)),'hooked uu-sign')
es=lambda k:U(S([(250,96,60),(190,60,84),(176,190,0)]) if 0 else None,k)
def esg():return U(foot(520),S([(206,60,60),(180,170,86),(230,270,92),(330,220,110),(312,70,104),(190,30,100),(76,130,108),(40,360,112),(100,620,116),(260,790,120),(440,740,112),(512,560,112),(518,300,138),(520,90,142)]))
def eesg():return S([(206,60,60),(180,170,86),(230,270,92),(330,220,110),(312,70,104),(190,30,100),(76,130,108),(40,360,112),(100,620,116),(250,790,120),(420,756,112),(470,620,104),(400,530,84),(316,570,76),(300,680,72),(330,760,50)])
reg('esign',esg(),'bowls and top arc of i, stem of ma');reg('eesign',eesg(),'bowls and top arc of i')
def aisg():return V(0,[*OV,(436,462,66),(536,566,80),(662,510,112),(726,330,132),(676,110,128),(636,-14,136)],b='w',cb=8)
reg('aisign',aisg(),'as nnna, open right bowl')
def join(*a):
    x=0;o=[]
    for g,gap in a:o.append(mv(g,x-g.bounds[0]));x+=g.bounds[2]-g.bounds[0]+gap
    return U(*o)
DOT=None
reg('aulengthmark',lla,'lla')
reg('anusvara',mv(ring(0,0,78,82,72,54),0,790),'small ring at pulli height');reg('pulli',tri,'traced')
# ---- old orthography
def curlR(x):  # aa-sign fused as a hook: head bar runs right, turns down and curls under to the left
    return [(x,590,96),(x+120,560,112),(x+176,420,126),(x+120,290,96),(x+20,300,70)]
def oldaa(base_path,x,nleft):
    """head of the letter turns over and sweeps down and under the letter to the left (ad: ணா)"""
    return S(base_path+[(x+60,560,112),(x+124,430,128),(x+60,310,100),(x-26,330,62)])
def nnaa(k):
    d=0 if k==1 else 262
    path=[*OV]
    if k==2:path+=[(438,470,66),(556,574,80)]+mvp([(672,490,116),(774,290,142),(694,56,100),(616,64,78),(598,250,62)],34)
    x=586+d
    return U(V(0,path+[(436+d,462,66),(532+d,562,82),(640+d,540,108),(694+d,400,126),(676+d,266,82),(728+d,180,70),(828+d,194,90),(880+d,60,126),(790+d,-90,112),(590+d,-140,86),(330+d*.5,-138,86),(110,-152,88),(-10,-112,94),(-72,-10,88),(-38,84,62)],b='w'))
reg('nna_aasign-tamil.old.',nnaa(2),'nna + hooked under-sweep');reg('nnna_aasign-tamil.old.',nnaa(1),'nnna + hooked under-sweep')
def rraa():return U(foot(66,88),foot(312),S([(64,90,88),(66,130,88),(74,390,84),(150,556,82),(240,540,98),(300,400,136),(312,200,140),(312,90,142)]),
    S([(322,390,44),(372,512,68),(466,572,80),(560,500,112),(590,370,120),(570,250,84),(624,170,76),(724,190,92),(774,60,124),(690,-90,112),(500,-140,92),(280,-138,86),(110,-152,88),(-10,-112,94),(-72,-10,88),(-38,84,62)],b='w'))
reg('rra_aasign-tamil.old.',rraa(),'rra + hooked under-sweep')
def trunk():
    """old ai: closed curl under an arch, the arch running diagonally down to a blunt lower-left end (ad: பாலையா, சென்னை)"""
    return U(S([(96,470,104),(136,606,80),(272,678,88),(424,630,108),(476,510,132),(406,380,112),(268,268,92),(60,70,134)],cb=132),
             ring2())
def ring2():return S([(96,470,104),(196,388,68),(294,470,104),(196,552,62)],closed=True)
def oldai(n,w=510):
    """second stroke: from the blunt end up to the letter's left wall at half height"""
    return U(trunk(),S([(92,84,84),(238,108,66),(388,172,78),(w+58,278,92)]),mv(G[n+'-tamil'],w))
for n in('nna','la','lla','nnna'):reg(n+'_aisign-tamil.old.',oldai(n),'arch with inner curl and diagonal, rising stroke to '+n)
# ---- shri
reg('shri',U(stem(62,132,'barL'),bar(120,400,20,96),S([(420,30,140),(416,250,140),(424,420,130),(494,556,94),(572,520,104),(610,380,134),(612,90,140)]),foot(612,140),head(560,1090,603,7),leg(800,140),
   S([(860,340,60),(960,350,70),(1040,220,124),(960,-20,118),(740,-160,104),(460,-190,96),(180,-180,96),(70,-110,92),(120,-40,66),(230,-50,50)]),iis(1090-763)),'bar of pa, arches of rra, ra, ii-sign')
