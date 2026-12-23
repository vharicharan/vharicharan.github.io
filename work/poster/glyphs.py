"""Every Poster glyph as a recipe. Coordinates are font units; traced parts keep their own coordinates."""
from kit import *
G={}      # name -> dict(shape, lsb, rsb, x0, x1, src)
C=96;V=88
def add(n,shape,lsb=25,rsb=25,x0=None,x1=None,src='',amp=5):
    G[n+('' if '.' in n or n in LATIN else '-tamil') if '-tamil' not in n else n]=dict(s=shape,lsb=lsb,rsb=rsb,x0=x0,x1=x1,src=src,amp=amp)
LATIN=set('space exclam quotedbl quotesingle parenleft parenright comma hyphen period slash zero one two three four five six seven eight nine colon semicolon question uni0964 uni0965 uni200C uni200D uni20B9 uni25CC'.split())
# ================= traced parts =================
SPI=U(clip('nnna-tamil',(-50,-60),(228,-60),(228,300),(236,330),(236,480),(304,480),(304,700),(-50,700)),
      S((222,307,128,0),(300,283,105),(341,212,106),(308,110,108),(222,40,106,180)))
SL=clip('nnna-tamil',(-50,-60),(640,-60),(640,300),(585,420),(540,500),(478,570),(425,583),(330,700),(-50,700))      # spiral + 2nd loop + crossing
TP=clip('nnna-tamil',(610,700),(610,500),(650,500),(650,-60),(1000,-60),(1000,700))             # head + stem of ன
AR=(292,590.5,87,0)                                                                                  # arch pick-up point on SPI
CAL=U(clip('ta-tamil',(-60,412),(-60,700),(700,700),(700,412)),
      clip('ta-tamil',(-60,420),(458,420),(458,200),(432,112),(380,38),(320,-2),(250,-20),(100,-40),(-60,-40)))   # head, stem, loop, 2nd stem of த
KAL=U(clip('ka-tamil',(-60,412),(-60,700),(700,700),(700,412)),
      clip('ka-tamil',(-60,420),(446,420),(450,116),(415,40),(385,75),(330,-30),(-60,-60)))
KAR=clip('ka-tamil',(430,420),(720,420),(720,-60),(395,-60),(385,75),(430,110))
TAR=clip('ta-tamil',(440,410),(440,260),(455,215),(432,112),(380,38),(320,-2),(250,-20),(100,-40),(-60,-60),(-60,-300),(720,-300),(720,410)) # bowl + tail of த
PA=clip('ya-tamil',(240,700),(255,618),(290,440),(319,360),(321,290),(320,203),(284,14),(270,-60),(900,-60),(900,700))
_b=bb(PA);PA=off(PA,-14.5);_c=bb(PA)   # ய's stems are heavier than the family: ப is thinned and restored to its outer size
PA=T(PA,_b[0]-_c[0],_b[1]-_c[1],(_b[2]-_b[0])/(_c[2]-_c[0]),(_b[3]-_b[1])/(_c[3]-_c[1]),at=(_c[0],_c[1]))
YAR=clip('ya-tamil',(500,700),(500,-60),(900,-60),(900,700))                                       # base bar + right stem of ய
MA=clip('llla_usign-tamil',(190,700),(230,430),(243,340),(237,270),(230,205),(226,132),(170,60),(165,-60),(200,-60),(269,8),(463,12),(583,19),(640,-10),(900,-10),(900,700))
RAH=clip('ra_usign-tamil',(150,700),(195,440),(214,333),(211,240),(203,150),(188,60),(164,-4),(217,11),(225,-20),(560,-20),(545,40),(541,90),(523,169),(516,250),(517,331),(530,420),(750,420),(750,720))
AA=traced('aasign-tamil')
RK=clip('ka_pulli-tamil',(200,640),(640,640),(640,1000),(200,1000));RK=[p for p in RK if min(v[1] for v in p)>648*K]
RK=I(traced('ka_pulli-tamil'),poly((262,640),(300,640),(470,640),(600,700),(600,1000),(200,1000),(200,700)));RK=[p for p in RK if min(v[1] for v in p)/K>646]
RN=[p for p in traced('nnna_pulli-tamil') if min(v[1] for v in p)/K>650]
DOT=T(clip('question',(0,30),(500,30),(500,-300),(0,-300)),0,0)     # diamond, 106..378 x -274..4
QH=clip('question',(0,60),(700,60),(700,1200),(0,1200))
DOTS=[p for p in DOT if pc.Orientation(p)]                          # without its hole
# ================= construction helpers =================
def ring(cx,cy,s=1,k=0,fat=0):
    r=RK if k==0 else RN;c=(415,785) if k==0 else (503,794);x=T(r,cx-c[0],cy-c[1],s,s,at=c);return off(x,fat) if fat else x
def dot(cx,cy,s=.62,hole=False):return T(DOT if hole else DOTS,cx-242,cy+135,s,s,at=(242,-135))
def pulli(cx,dy=0,k=0):return ring(cx,(785 if k==0 else 794)+dy,k=k)
def fat(s,d):return off(s,d)
def _hk(xa,ya,dl,hook):
    return [(hook[0],hook[1],78),(xa-dl+42,ya-22,88),(xa-dl-2,ya+84,90)] if hook else [(xa+8,ya-40,92),(xa-dl+6,ya+70,93)]
def isign(xa,xs,ya=600,top=842,y0=0,w=84,dl=34,hook=None):
    """arch from the head (xa,ya), over, down to a stem at xs"""
    r=(xs-xa)
    return U(S(*_hk(xa,ya,dl,hook),(xa+r*.26,top-32,88),(xa+r*.56,top,92),(xs-22,top-120,94),(xs,ya-90,86),(xs,ya-260,82)),
             stem(xs,y0,ya-200,w=82,top=84,bot=146))
def iisign(xa,ya=600,dl=30,hook=None):
    """arch ending in a small closed curl"""
    c=(xa+178,ya+168)
    return U(S(*_hk(xa,ya,dl,hook),(xa+64,ya+228,95),(xa+188,ya+278,99),(xa+293,ya+176,99),(xa+203,ya+62,96),(xa+89,ya+146,92),(xa+136,ya+240,76)))
def cradle(xs,ys,xr,yr,xl,yb=-163,hy=350,start=None,hx=140,cut=-62,bx=None):
    """bowl from (xs,ys) to right extreme xr, under, up to the open left hook (ரு)"""
    bx=bx if bx is not None else xl+(xr-xl)*.37
    st=start or [(xs,ys,70)]
    return S(*st,(xr-70,yr+175,104),(xr,yr,116),(xr-165,-78,104),(bx,yb,90),(xl+42,-48,86),(xl,158,92),(xl+hx,hy,96),a1=cut)
def loophook(xs,ys,xr,yr,xl,yb=-163,start=None,bx=None,top=560):
    """as cradle, but the left end closes into a curl (ரூ ளூ மூ)"""
    bx=bx if bx is not None else xl+(xr-xl)*.4
    st=start or [(xs,ys,70)]
    return S(*st,(xr-70,yr+175,104),(xr,yr,116),(xr-165,-78,104),(bx,yb,90),(xl+48,-40,86),(xl,200,90),(xl+34,top-90,86),(xl+128,top,86),(xl+196,top-96,84),(xl+120,top-190,78),(xl+18,top-150,60))
def under(nodes,xl,xr,top=600,yb=-268,yu=-112,aa=False):
    """து: bowl sweeps under to the left, returns as a bar, rises as the u-stem (or ா for the long vowel)"""
    n=[*nodes,(xl+225,yb,92),(xl+45,yb+62,80),(xl+120,yu,76)]
    if not aa:
        return U(S(*n,((xl+xr)/2,yu,82),(xr,yu,90,'c'),(xr,60,88),(xr,300,86)),stem(xr,120,top,w=86,top=156,bot=86,sag=0,fl=230))
    a=D(AA,box(-50,-100,200,300))
    return U(S(*n,((xl+xr)/2,yu,82),(xr,yu,90,'c'),(xr,60,86),(xr,300,80,90),(xr,340,80)),T(a,xr-101))
def uuhook(sx,xl,ye=-100,yb=-262):
    """பூ: bowl from the lengthened stem, under, to a short left hook"""
    return U(S((sx-6,6,70),(sx+96,72,92),(sx+186,-58,100),(sx+70,-205,96),((sx+xl)/2,yb-6,92),(xl+50,yb+38,84),(xl+24,yb+106,76),(xl+122,ye+6,84),a1=64))
def tail(x0,y0,xr,xe,ye=-132,start=None,yr=195):
    """bowl + long flat tail of த"""
    st=start or [(x0,y0,72)]
    return S(*st,(xr-66,yr+150,92),(xr,yr,93),(xr-108,34,96),((xr+xe)/2+60,-56,92),(xe+165,-112,97),(xe,ye,98),a1=97)
def slash(x,xe,ye=-150,y=130):
    """foot of ர / ஏ: the stem bends and leaves to the lower left"""
    return S((x,340,88,-90),(x+2,200,92),(x-18,40,94),(x-112,-56,92),(xe,ye,104),a1=102)
def rstem_down(x,yb=-235,w=90,tw=110):
    """right stem of ப/ய/வ carried below the line"""
    return stem(x,yb,260,w=min(90,tw),top=tw,bot=150,sag1=0,fl=200)
def cutr(b,x,h=54):return D(b,poly((x+h,250),(x+300,250),(x+300,-60),(x+min(h,46),-60),(x+min(h,47),100)))
def arch2(x,h=0):
    """from the crossing of the first two loops, up and over into a further loop: nodes shifted by x"""
    return [(440+x,432,66),(474+x,526,78),(560+x,594,84),(672+x,512,82)]
def wall(d=0,to=540):
    """right wall of வ falling to the base-line corner, then the base bar"""
    return U(S(AR,(430,515,84),(512+d,318,88),(486+d,140,92),(452+d,30,96)),poly((396+d,15),(560+d,18),(560+d,127),(486+d,127)),bar(500+d,to,72.5,109))
B=bar
def small(s,k,x,y,f=0):
    """scaled part with its weight restored"""
    r=T(s,0,0,k,k);r=off(r,f) if f else r;b=bb(r);return T(r,x-b[0],y)
# ================= traced glyphs (kept byte-exact; recorded for the report) =================
TRACED=['ta-tamil','ka-tamil','aasign-tamil','ra_usign-tamil','ka_pulli-tamil','a-tamil','llla_usign-tamil','nnna_pulli-tamil','nnna-tamil','question','ya-tamil','space']
# ================= base consonants =================
KA=traced('ka-tamil');TA=traced('ta-tamil');YA=traced('ya-tamil');NNNA=traced('nnna-tamil')
CA=U(CAL,B(430,655,358,84,0,44,a1=84,dy=10))
add('ca',CA,22,14,src='த head/stem/loop; mid bar with flared end')
NGA0=U(stem(92,0,560,top=112,sag1=0),head(18,560),S((420,560,110),(414,400,92),(412,200,96),(414,60,112),a1=0),
       S((430,250,66),(520,338,84),(600,250,98),(592,120,96),(548,40,90)),poly((352,14),(620,18),(620,122),(440,124),(380,80)),B(540,820,71,106))
NGA=U(NGA0,T(YAR,140))
add('nga',NGA,25,40,src='ய base bar/right stem; stems after ா; head after ா; bowl after ரு')
E0=U(SPI,S(AR,(410,570,89,2)),T(TP,-218))
add('e',E0,24,20,src='ன spiral + ன head/stem')
STE=(528,600)
EE=U(SPI,S(AR,(410,570,89,2)),T(clip(TP,(500,700),(500,300),(1000,300),(1000,700)),-218),slash(528,180,-168))
add('ee',EE,24,20,src='எ + diagonal foot of ர')
NYH=lambda d:U(SPI,S(AR,(400,574,90,-4)),T(TP,d))
nyb=[(545,235,62),(600,300,80)]
NYA0=T(U(SPI,S(AR,(410,570,89,2)),T(TP,-218)),150)
NYA=U(NYA0,cradle(0,0,880,110,45,yb=-182,hy=430,start=[(690,215,60),(746,292,84)],hx=70,cut=-55))
add('nya',NYA,20,25,src='எ + ரு bowl/cradle')
TTA=U(stem(92,0,600,top=156,sag=0),poly((60,8),(170,12),(170,122),(60,124)),B(120,570,67,108,0,44,a1=82,dy=6))
add('tta',TTA,28,10,src='ய stem and base bar; flared end after ா head')
D2=246
NN0=U(SL,S(*arch2(0),(828,285,86),(722,46,116),(594,212,88),(672,440,78)))
NNA=U(NN0,T(TP,D2),S((672,440,78),(740,535,84),(872,570,89,2)))
add('nna',NNA,24,41,src='ன spiral/loop, loop repeated, ன head/stem')
NH=U(RAH)
NA=U(NH,tail(0,0,700,96,start=[(500,210,60),(566,316,84)],yr=180))
add('na',NA,25,25,x0=150,src='ரு head/stems + த tail')
add('pa',PA,26,82-20,src='ய: second stem, base bar, right stem')
add('ma',MA,26,24,src='ழு: stems, base bar, bowl')
RA=U(clip(RAH,(0,700),(900,700),(900,331),(380,331),(380,-60),(0,-60)),slash(472,120,-168))
add('ra',RA,25,10,x0=162,src='ரு head/stems + foot after த tail')
def rra(tl=True,st2=300):
    s=U(stem(92,0,440,w=86,top=86,sag1=0),S((92,330,86,90),(108,490,84),(196,598,88),(284,490,84),(st2,330,86,-90)),stem(st2,0,440,w=86,top=86,sag1=0))
    return s
RR=[(300,400,70),(318,520,80),(432,600,90),(566,500,92)]
RRA=U(rra(),S(*RR,(610,250,96),(520,34,96),(380,-62,92),(190,-114,97),(24,-132,98),a1=97))
add('rra',RRA,25,28,src='stems after ா; arch after ழு bowl; த tail')
LAp=[AR,(436,515,84),(505,320,88),(520,170,94),(640,44,116),(766,190,98),(766,400,94),(700,560,104),(640,650,146)]
LA=U(SPI,S(*LAp,a1=14))
add('la',LA,24,28,src='ன spiral; bowl after ழு/க')
AAC=clip(AA,(110,700),(110,506),(20,506),(-50,-80),(600,-80),(600,700))
LLA=U(SPI,S(AR,(420,562,89),(512,546,90,0)),T(AAC,395))
add('lla',LLA,24,8,src='ன spiral + ா')
LT=U(S((510,60,96),(520,-40,92),(600,-92,86),(790,-84,96),a1=80),S((640,-92,84),(560,-190,92),(400,-268,92),(262,-196,84),(272,-88,80),(372,-60,92),a1=70))
LLLA=U(MA,LT)
add('llla',LLLA,26,24,src='ழு body + drawn foot (hook weight of ழு)')
VA=U(SPI,wall(0,600),T(YAR,66))
add('va',VA,24,62,src='ன spiral; ய base bar/right stem')
def usha(x):return S((x,470,92),(x+6,240,92),(x+132,44,118),(x+262,240,96),(x+264,480,92))
SHA=U(stem(92,300,600,w=90,top=156,bot=90,sag=0),usha(92),head(300,1010),usha(560),stem(356,300,560,bot=90,top=100,sag=0,sag1=0),stem(560,300,560,bot=90,top=100,sag=0,sag1=0),stem(824,300,560,bot=90,top=100,sag=0,sag1=0))
SHA=U(SHA)
SHB=U(stem(92,300,600,w=90,top=156,bot=90,sag=0),usha(92),head(300,960,rise=2,drop=96),usha(560),stem(356,300,560,bot=90,top=100,sag=0,sag1=0),stem(560,300,560,bot=90,top=100,sag=0,sag1=0),stem(824,300,560,bot=90,top=100,sag=0,sag1=0))
add('sha',SHA,28,10,src='bowls after க; stems/head after ா')
def ssa(rs=970):
    return U(SPI,wall(0,rs),stem(rs,12,360,w=92,top=140,bot=150,sag=0),
      S((rs-10,318,80),(rs-110,232,84),(rs-226,300,92),(rs-250,460,90),(rs-160,592,88),(rs-82,480,92),(rs-130,220,90),(rs-190,0,92),(rs-240,-190,126),a1=4))
SSA=ssa()
add('ssa',SSA,24,30,src='வ + drawn loop and slash')
SAR=[(500,400,70),(520,520,80),(622,598,88),(724,480,88),(738,240,92),(868,44,116),(996,200,98),(994,410,94),(932,566,104),(876,650,146)]
SA=U(SPI,S(AR,(420,535,88),(500,400,88,-90)),stem(500,0,480,w=88,top=88,sag1=0),S(*SAR,a1=14))
add('sa',SA,24,28,src='ன spiral; ா stem; ல bowl')
def ha():
    return U(SPI,wall(0,640),S((640,60,100),(640,250,90),(650,480,84),(744,598,88),(838,480,84),(844,330,86)),poly((580,17),(690,17),(690,127),(580,127)),stem(844,0,440,w=86,top=86,sag1=0))
HAR=[(844,400,70),(862,520,80),(972,600,90),(1102,500,92)]
HAT=[(1144,240,96),(1050,20,96),(850,-86,92),(400,-110,92),(150,-112,97),(24,-134,98)]
HA=U(ha(),S(*HAR,*HAT,a1=97))
add('ha',HA,24,28,src='வ + ற + த tail')
JAt=[S((62,440,60,90),(116,546,76),(258,600,90),(366,500,88),(380,380,88),(380,318,120),a1=0),ring(176,418,.98,fat=20),
     S((378,430,70),(420,540,84),(524,600,90),(648,430,98),(560,238,96),(330,196,88),(120,130,90),(50,-20,94),(160,-186,102),(330,-120,92),(440,-20,88),(560,2,90),(640,-90,92),(560,-190,92),(478,-110,78),(520,-30,60))]
JA=U(*JAt)
add('ja',JA,24,28,src='curl after pulli ring, bowls after க/ழு')
# ================= vowels =================
A=traced('a-tamil')
AAs=[p for p in A]
add('aa',U(A,uuhook(884,420,-128,-262)),88,25,src='அ + hook after ழு/ரு cradle')
def curl2(end=None):
    """உ: closed curl, arch, sweep to the base line"""
    return U(S((106,404,76),(150,530,84),(284,600,92),(474,430,100),(400,240,94),(210,130,92),(80,72,106)),
             S((106,404,76),(196,306,88),(290,400,90),(206,480,78),cyc=True))
def U_(xe=760):return U(curl2(),poly((22,18),(150,18),(150,126),(60,126),(26,112)),B(110,xe,71,104,0,44,a1=84,dy=4))
add('u',U_(),24,18,src='curl after அ; base bar of ய')
UUs=U(U_(1160),small(U(SPI,S(AR,(420,562,89),(500,548,89,0))),.68,526,206,14),head(836,1130,614,th=88,rise=34,drop=98),stem(886,196,560,w=84,top=92,bot=108,sag1=0),stem(1026,196,560,w=84,top=92,bot=108,sag1=0))
add('uu',UUs,24,14,src='உ + reduced ள')
Ip=[(470,60,92),(260,-92,100),(92,-40,92),(120,110,90),(330,176,88),(560,150,88),(700,30,92),(628,-104,100),(436,-20,94),(210,190,92),(110,460,92),(196,740,92),(440,852,100),(700,740,100),(800,470,94),(806,240,90)]
II=U(S((326,420,78),(352,540,84),(462,606,90),(590,480,96),(580,250,94),*Ip),S((326,410,78),(400,330,86),(478,408,88),(404,478,78),cyc=True),stem(806,0,304,w=86,top=86,sag1=0))
add('i',II,24,40,src='curl after அ; outer arch after ி; lobes after ழு')
add('ii',U(stem(92,0,560,top=110,sag1=0),stem(420,0,560,top=110,sag1=0),head(24,700),dot(256,290,.5),dot(590,290,.5)),25,10,src='ா stems/head; dots after ? diamond')
AI=U(ring(176,418,.98,fat=20),S((62,440,60,90),(116,546,76),(258,600,90),(366,500,88),(380,390,88),(380,322,122),a1=0),
     S((378,430,70),(420,540,84),(524,600,90),(650,430,98),(550,240,96),(330,196,88),(120,130,90),(48,-20,94),(170,-190,104),(340,-110,92),(376,20,92),(378,104,122),a1=0),
     S((350,-60,60),(420,-160,90),(530,-190,102),(660,-60,98),(650,70,96),(620,132,120),a1=16))
add('ai',AI,24,26,src='curl after pulli ring; bowls after க')
def oo_(ring_=False):
    s=U(SPI,S(AR,(480,574,90),(700,500,96),(796,340,98),(700,214,92),(606,282,86),(640,400,92),a1=30),
        S((640,376,76),(520,300,92),(476,180,94),(560,80,92),(780,72,110),a1=84))
    s=U(s,S((560,84,84),(510,-80,90),(350,-232,98),(180,-206,88),*(([(136,-116,82),(236,-84,92)]) if not ring_ else [(112,-134,82),(196,-78,78),(268,-146,78),(190,-206,66)]),a1=(None if ring_ else 60)))
    return s
O=oo_();add('o',O,24,28,src='ன spiral; hook after ழு')
OO=oo_(True);add('oo',OO,24,28,src='ஒ with closed lower curl')
def llaau():
    """ள of ஔ: the offset stretches the two inner foot tips into each other after curve fitting; trim them apart"""
    r=small(LLA,.80,870,0,9);return D(r,box(1314,-100,1338,-8))
add('au',U(O,llaau()),24,14,src='ஒ + reduced ள')
# ================= signs =================
add('isign',isign(60,330),-60,45,src='ி arch, stem after ா')
add('iisign',iisign(60),-330,20,src='ீ arch and curl')
def gu(x):  # Grantha u: bar at the head line, curl
    return S((x,556,92),(x+170,556,90),(x+300,540,92),(x+390,400,96),(x+300,262,92),(x+206,360,86),(x+262,470,60))
def guu(x):
    return U(S((x,556,92),(x+170,556,88),(x+330,540,88),(x+420,420,90),(x+330,300,88),(x+236,400,84),(x+250,620,86),(x+410,760,96),(x+600,600,98),(x+640,330,98),(x+520,70,98),(x+330,16,92),(x+190,96,110),a1=-40))
add('usign',gu(0),0,25,src='head bar of ா, curl after அ')
add('uusign',guu(0),0,25,src='head bar of ா, curl, outer arch')
ES=U(SPI,S(AR,(430,524,88),(520,330,92),(528,200,88)),stem(528,0,260,w=88,top=88,sag1=0))
def esg():return U(SPI,S(AR,(440,540,88),(536,350,92),(540,220,86)),stem(540,0,300,w=86,top=86,sag1=0))
ES=esg();add('esign',ES,24,34,src='ன spiral + arch into ா foot (form of கதை: ஜெ in the ad)')
EES=U(clip(SPI,(-50,-60),(420,-60),(420,350),(290,360),(200,340),(125,262),(-50,262)),S((69,258,92,90),(94,450,92),(180,660,90),(310,742,94),(438,640,96),(380,500,92),(276,540,80),(300,650,62)))
add('eesign',EES,24,26,src='ன ring; upper curl after ீ')
AIS=U(SL,S(*arch2(0),(800,320,90),(790,130,92),(742,10,130),a1=8))
add('aisign',AIS,24,30,src='ன spiral/loop + arch, stem foot')
AAd=lambda x:T(AA,x-9)
def pre(s,w):return s
add('osign',U(ES,AAd(655)),24,-37,src='ெ + ா')
add('oosign',U(EES,AAd(520)),24,-37,src='ே + ா')
add('ausign',U(ES,T(LLA,655-24)),24,8,src='ெ + ள')
add('aulengthmark',LLA,24,8,src='ள')
add('pulli',ring(0,785),-434,0,src='traced ring of க்')
add('anusvara',ring(0,794,k=1),-434,0,src='traced ring of ன்')
add('aytham',U(ring(180,160,1.16,fat=18),ring(600,160,1.16,1,fat=18),ring(390,500,1.16,fat=18)),24,24,src='traced rings of க் and ன், thickened')
# ================= syllables =================
def syl(c,body,rs,xi,xs,xii=None,lsb=25,rsb=25,x0=None,px=None,pdy=0,ya=600,u=None,uu=None,ursb=25,uursb=25,ulsb=None,uulsb=None,ux0=None,pk=0,irsb=45,src='',hook=None):
    kw=dict(lsb=lsb,x0=x0)
    if px is not None:add(c+'_pulli',U(body,pulli(px,pdy,pk)),rsb=rsb,src=f'{c} + traced ring',**kw)
    if xi is not None:add(c+'_isign',U(body,isign(xi,xs,ya,hook=hook)),rsb=irsb,src=f'{c} + ி',**kw)
    if xi is not None:add(c+'_iisign',U(body,iisign(xii if xii is not None else xi-25,ya,hook=hook)),rsb=20,src=f'{c} + ீ',**kw)
    if u is not None:add(c+'_usign',u,rsb=ursb,src=src,lsb=ulsb if ulsb is not None else 25,x0=ux0)
    if uu is not None:add(c+'_uusign',uu,rsb=uursb,src=src,lsb=uulsb if uulsb is not None else 25,x0=ux0)
SRC_CR='ரு bowl and cradle';SRC_UN='த bowl swept under, bar, ய stem';SRC_DN='right stem carried down; hook after ழு'
# ka
KU=U(CAL,cradle(0,0,770,150,-78,yb=-172,hy=432,start=[(440,362,84),(560,362,90)],hx=74,cut=-60))
KUU=U(CAL,B(430,640,358,84),S((604,180,90),(706,40,110),(806,180,96),(706,306,88),cyc=True),
      S((604,180,84,90),(660,430,86),(786,520,92),(900,380,94),(884,190,92),(846,60,96)),poly((790,17),(960,19),(960,124),(850,128)),B(880,1090,71,104,0,44,a1=84,dy=4))
syl('ka',KA,12,440,800,lsb=25,u=KU,uu=KUU,ulsb=-10,src=SRC_CR,ursb=20,uursb=10)
# nga
def down(b,x,xl,tw=110):b=cutr(b,x,54 if tw>100 else 42);return U(b,rstem_down(x,tw=tw)),U(b,stem(x,-50,260,w=min(94,tw),top=tw,bot=112,sag1=0),uuhook(x,xl))
NGx=804
d,h=down(NGA,NGx,360)
syl('nga',NGA,40,720,1010,hook=(770,500),lsb=25,rsb=40,px=470,u=d,uu=h,ursb=40,src=SRC_DN)
# ca
CU=U(CAL,B(430,760,358,84,0,44,a1=84,dy=10),stem(600,0,380,w=88,top=96,sag1=0))
CUU=U(CAL,B(430,740,358,84,0,44,a1=84,dy=8),stem(606,16,380,w=88,top=94,bot=128,sag1=0),cradle(0,0,880,90,-90,yb=-184,hy=432,start=[(620,130,60),(690,214,80)],hx=78,cut=-60))
syl('ca',CA,14,440,790,lsb=22,rsb=14,px=390,u=CU,uu=CUU,ursb=10,uulsb=-10,src='ச bar + ா stem; ரு cradle')
# nya
def ub(body,b,xl,xr,**k):return U(body,under(b,xl,xr,**k)),U(body,under(b,xl,xr,aa=True,**k))
u,uu=ub(E0,[(538,235,62),(600,320,84),(722,200,98),(640,-40,94)],24,900)
syl('nya',NYA,25,640,1010,lsb=20,px=560,u=u,uu=uu,ursb=40,uursb=-20,src=SRC_UN)
# tta
TI=U(TTA,S((430,90,80),(338,250,90),(352,430,88),(446,520,88),(518,390,92),(470,130,92),(420,-60,92),(376,-215,128),a1=4))
TII=U(TTA,S((372,80,84),(280,260,90),(330,480,88),(480,560,92),(584,440,90),(490,330,80),(404,400,72),(440,500,60)))
add('tta_pulli',U(TTA,pulli(330,-40)),28,10,src='ட + traced ring')
add('tta_isign',TI,28,10,src='ட + drawn loop/slash');add('tta_iisign',TII,28,10,src='ட + curl of ீ')
TU=U(stem(318,0,560,w=88,top=150),S((330,250,62),(420,340,86),(556,190,98),(480,-60,96),(300,-176,100),(112,-40,92),(48,300,92),(110,660,90),(330,850,96),(570,740,96),(700,460,92),(708,230,86)),stem(708,0,300,w=86,top=86,sag1=0))
TUU=U(stem(318,0,560,w=88,top=150),S((330,250,62),(420,340,86),(556,190,98),(480,-60,96),(300,-176,100),(112,-40,92),(48,300,92),(110,660,90),(320,850,96),(540,790,94),(620,630,90),(530,520,84),(440,610,76),(480,720,60)))
add('tta_usign',TU,24,45,src='ா stem, ரு bowl, ி outer arch');add('tta_uusign',TUU,24,25,src='ா stem, ரு bowl, ீ curl')
# nna
u,uu=ub(SL,[*arch2(0),(828,285,86),(722,46,116),(594,212,88),(672,440,78),(740,540,84),(850,592,88),(1010,480,94),(1050,240,98),(900,-60,94),(620,-240,90)],30,1240)
syl('nna',NNA,41,1040,1330,lsb=24,rsb=41,px=750,u=u,uu=uu,ursb=40,uursb=-20,src=SRC_UN)
# ta
tb=[(440,362,84),(560,358,90),(650,200,94),(560,-20,94)]
u,uu=ub(CAL,tb,10,830)
syl('ta',TA,25,440,800,lsb=22,x0=22,px=400,u=u,uu=uu,ursb=40,uursb=-20,src=SRC_UN)
# na
u,uu=ub(NH,[(500,210,60),(576,316,84),(706,180,96),(620,-30,94)],110,880)
syl('na',NA,25,480,820,lsb=25,x0=150,px=440,u=u,uu=uu,ursb=40,uursb=-20,src=SRC_UN)
# pa ya va
d,h=down(PA,664,300,84);syl('pa',PA,0,570,860,hook=(648,520),lsb=26,rsb=62,px=520,pdy=0,ya=600,u=d,uu=h,ursb=50,src=SRC_DN)
d,h=down(YA,664,190);syl('ya',YA,0,570,860,hook=(630,500),lsb=28,rsb=70,px=400,u=d,uu=h,ulsb=28,uulsb=28,ursb=50,src=SRC_DN)
d,h=down(VA,730,200);syl('va',VA,0,640,926,hook=(696,500),lsb=24,rsb=62,px=430,pdy=20,u=d,uu=h,ulsb=24,uulsb=24,ursb=50,src=SRC_DN)
# ma
MU=U(MA,S((510,60,98),(504,-70,96),(420,-196,96),(270,-226,96),(110,-110,86),(42,60,82),(112,250,92),a1=-62))
MUU=U(MA,S((510,60,98),(504,-70,96),(400,-206,96),(200,-226,96),(10,-90,88),(-60,190,90),(-40,430,86),(54,530,86),(132,430,84),(60,330,78),(-40,370,60)))
syl('ma',MA,24,610,1000,lsb=26,rsb=24,px=520,pdy=12,ya=610,u=MU,uu=MUU,ulsb=22,uulsb=22,src='ழு body and cradle')
# ra
RUU=U(RAH,loophook(0,0,700,130,-60,start=[(500,220,60),(570,316,84)]))
syl('ra',RA,10,500,800,lsb=25,rsb=10,x0=162,px=440,uu=RUU,uulsb=22,src='ரு with closed hook')
G['ra_uusign-tamil']['x0']=None
# rra la nnna
u,uu=ub(rra(),[*RR,(612,250,96),(520,-20,94)],10,810)
syl('rra',RRA,28,470,790,lsb=25,rsb=28,px=380,pdy=22,ya=610,u=u,uu=uu,ursb=40,uursb=-20,src=SRC_UN)
LX=U(SPI,S(*LAp,a1=14))
def lau(aa):return U(LX,under([(655,60,90),(640,-60,94),(520,-190,92)],30,950,aa=aa))
syl('la',LA,28,720,970,lsb=24,rsb=28,px=440,pdy=22,ya=600,u=lau(False),uu=lau(True),ursb=40,uursb=-20,src=SRC_UN)
NN2=[*arch2(0),(800,300,96),(690,-10,94)]
u,uu=ub(SL,[*arch2(0),(796,290,96),(690,-20,94)],24,980)
syl('nnna',NNNA,41,790,1090,lsb=24,rsb=41,u=u,uu=uu,ursb=40,uursb=-20,src=SRC_UN)
# llla
Lh=clip('llla_usign-tamil',(-50,-400),(900,-400),(900,8),(560,8),(470,12),(463,12),(269,6),(190,-60),(178,-41),(212,134),(222,190),(236,250),(200,330),(-50,330))
LLUU=U(MA,clip(Lh,(330,-400),(900,-400),(900,40),(330,40)),S((380,-330,94),(230,-306,96),(20,-110,88),(-60,190,90),(-40,430,86),(54,530,86),(132,430,84),(60,330,78),(-40,370,60)))
syl('llla',LLLA,24,610,1000,lsb=26,rsb=24,px=520,pdy=12,ya=610,uu=LLUU,uulsb=22,src='ழு with closed hook')
# lla
LLb=LLA
def lls(d):return T(LLb,d)
LLU=U(lls(150),cradle(0,0,1050,120,45,yb=-186,hy=430,start=[(850,215,60),(912,300,84)],hx=70,cut=-55,bx=420))
LLUUs=U(lls(200),loophook(0,0,1100,120,30,yb=-190,start=[(900,215,60),(962,300,84)],bx=460,top=590))
syl('lla',LLA,8,760,1060,lsb=24,rsb=8,px=560,u=LLU,uu=LLUUs,ulsb=20,uulsb=20,src=SRC_CR)
# grantha
syl('ja',JA,28,560,790,lsb=24,rsb=28,px=440,pdy=22,ya=610)
add('ja_usign',U(JA,gu(600)),24,25,src='ஜ + ு');add('ja_uusign',U(JA,guu(600)),24,25,src='ஜ + ூ')
syl('sha',SHA,10,860,1120,lsb=28,rsb=10,px=590)
add('sha_usign',U(SHB,gu(900)),28,25,src='ஶ + ு');add('sha_uusign',U(SHB,guu(900)),28,25,src='ஶ + ூ')
syl('ssa',SSA,30,840,1130,lsb=24,rsb=30,px=640,pdy=16,ya=600)
add('ssa_usign',U(SSA,gu(830)),24,25,src='ஷ + ு');add('ssa_uusign',U(SSA,guu(840)),24,25,src='ஷ + ூ')
syl('sa',SA,28,950,1200,lsb=24,rsb=28,px=640,pdy=16,ya=600)
add('sa_usign',U(SA,gu(960)),24,25,src='ஸ + ு');add('sa_uusign',U(SA,guu(960)),24,25,src='ஸ + ூ')
syl('ha',HA,28,1010,1320,lsb=24,rsb=28,px=740,pdy=22,ya=610)
add('ha_usign',U(HA,gu(1000)),24,25,src='ஹ + ு');add('ha_uusign',U(HA,guu(1000)),24,25,src='ஹ + ூ')
# ksha
KS=560
KSSA=U(CAL,B(430,KS+110,358,84),T(ssa(),KS))
add('ka_ssa',KSSA,25,30,src='க/ச + ஷ joined by the mid bar')
syl('ka_ssa',KSSA,30,840+KS,1130+KS,lsb=25,rsb=30,px=560,ya=600)
add('ka_ssa_usign',U(KSSA,gu(830+KS)),25,25,src='க்ஷ + ு');add('ka_ssa_uusign',U(KSSA,guu(840+KS)),25,25,src='க்ஷ + ூ')
# shri (form of ஸ்ரீதர் in the ad)
SH=U(stem(92,0,600,top=160),poly((20,16),(200,16),(200,124),(40,124)),B(92,330,70,104),stem(330,14,600,top=120,sag=0),head(270,1010),stem(560,0,560,top=100,sag1=0),stem(770,0,560,top=100,sag1=0),
     cradle(0,0,1010,110,-60,yb=-176,hy=210,start=[(780,215,60),(850,300,84)],hx=46,cut=-40,bx=430),iisign(800,600))
add('shri',SH,20,20,src='ய/ா stems, ரு cradle, ீ; topology of the ad')
# old ligatures
def aaold(s,x):
    """notched double bowl of the old -ா ligature (சரவணா in the ad)"""
    return s
NAO=U(SL,S(*arch2(0),(828,285,86),(722,46,116),(594,212,88),(672,440,78),(740,540,84),(850,594,88),(990,522,94),(982,408,94),(862,326,88)),
      cradle(0,0,1090,110,-70,yb=-184,hy=330,start=[(862,326,86),(1000,292,96)],hx=30,cut=-30,bx=330))
add('nna_aasign-tamil.old',NAO,20,25,src='ண + ரு cradle; notch as in சரவணா')
NAN=U(SL,S(*arch2(0)[:3],(728,520,92),(738,400,96),(652,320,86)),cradle(0,0,846,110,-70,yb=-184,hy=330,start=[(652,320,84),(752,300,96)],hx=30,cut=-30,bx=280))
add('nnna_aasign-tamil.old',NAN,20,25,src='ன + ரு cradle; notch as in மனோரமா')
RAO=U(rra(),S((300,400,70),(318,520,80),(424,600,90),(560,520,92),(570,400,96),(484,320,86)),cradle(0,0,676,110,-60,yb=-184,hy=330,start=[(484,320,84),(584,300,96)],hx=30,cut=-30,bx=220))
add('rra_aasign-tamil.old',RAO,20,25,src='ற + ரு cradle, notch as in ணா')
def tw(x=0):
    """old ai: closed curl under an arch, set high; the arch runs down-left into a blunt terminal"""
    return U(S((92,500,76),(140,628,84),(280,696,92),(470,560,98),(412,392,92),(258,242,92),(62,34,120),a1=-46),
             S((92,500,76),(190,402,88),(288,500,90),(196,586,78),cyc=True))
def aiold(s,dx):
    """return stroke rises from the terminal to the letter's left wall at half height (பாலையா, சென்னை)"""
    return U(tw(),S((92,56,96),(262,98,80),(430,176,82),(dx+76,262,86)),T(s,dx))
add('la_aisign-tamil.old',aiold(LA,476),20,28,src='curl after அ, diagonal; ல; topology of பாலையா')
add('lla_aisign-tamil.old',aiold(LLA,476),20,8,src='curl after அ, diagonal; ள')
add('nna_aisign-tamil.old',aiold(NNA,476),20,41,src='curl after அ, diagonal; ண')
add('nnna_aisign-tamil.old',aiold(NNNA,476),20,41,src='curl after அ, diagonal; ன; topology of சென்னை')
