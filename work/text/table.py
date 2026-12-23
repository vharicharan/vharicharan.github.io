"""Instance table: line -> ordered [(glyph, [component labels], clip polygon|None)]; None = word space."""
T='-tamil'
SP=('space',None,None)
P70a=[(365,240),(441,240),(441,284),(431,290.2),(428,291.8),(419,293.8),(419,299),(365,299)]
P70b=[(441,240),(480,240),(480,290),(438,297.8),(435,297.3),(432.2,296.7),(430.9,295),(431.4,293.2),(434,291.4),(441,285)]
P70c=[(405,301),(415,298),(421.5,297.5),(422.5,295.2),(425,293.4),(429,292.8),(433,293.7),(435.6,296),(436.6,299),(455,299),(455,345),(405,345)]
P81a=[(115,295),(115,304),(117.6,309),(119.3,314),(119.9,318.5),(119.2,322.5),(117.2,326),(113,329.5),(108,332),(60,335),(60,295)]
P81b=[(121,295),(121,315),(119.2,317),(118.2,319.5),(118.2,322.5),(119.2,325.3),(121,327.8),(118,330.3),(105,330.3),(105,342),(160,342),(160,295)]
P98a=[(400,335),(444.6,335),(444.6,412),(400,412)]
P98b=[(444.6,335),(510,335),(510,412),(444.6,412)]
def g(n,*l,poly=None): return (n,list(l),poly)
LINES={
'c1':('c','sci', 'சிவாஜி கணேசன், சாவித்திரி,',[g('ca_isign',3),g('va',9),g('aasign',14),g('ja_isign',4),SP,g('ka',10),g('eesign',8),g('nna',13),g('ca',15),g('nnna_pulli',1),g('comma',16),SP,g('ca',11),g('aasign',12),g('va_isign',7),g('ta_pulli',2),g('ta_isign',5),g('ra_isign',6),g('comma',17)]),
'c2':('c','', 'எஸ்.வி. சுப்பையா, டி.எஸ். பாலையா,',[g('e',22),g('sa_pulli',18),g('period',36),g('va_isign',21),g('period',37),SP,g('ca_usign',24),g('pa_pulli',26,20),g('aisign',27),g('pa',30),g('ya',28),g('aasign',25),g('comma',39),SP,g('tta_isign',31),g('period',38),g('e',29),g('sa_pulli',19),g('period',40),SP,g('pa',34),g('aasign',33),g('la_aisign.old',23),g('ya',35),g('aasign',32),g('comma',41)]),
'c3':('c','', 'அசோகன், ஜாவர் சீதாராமன்,',[g('a',46),g('eesign',47),g('ca',49),g('aasign',50),g('ka',48),g('nnna_pulli',43),g('comma',60),SP,g('ja',51),g('aasign',55),g('va',53),g('ra_pulli',57,42),SP,g('ca_iisign',45),g('ta',56),g('aasign',58),g('ra',59),g('aasign',52),g('ma',54),g('nnna_pulli',44),g('comma',61)]),
'c4':('c','', 'நாகேஷ், மனோரமா',[g('na',68),g('aasign',65),g('eesign',64),g('ka',66),g('ssa_pulli',71,62),g('comma',73),SP,g('ma',69),g('eesign',63),g('nnna_aasign.old',70,poly=P70a),g('ra',70,poly=P70b),g('ma',72),g('aasign',67)]),
's5':('c','.small','கதை: ஜெயகாந்தன்',[g('ka',76),g('aisign',81,poly=P81a),g('ta',81,poly=P81b),g('colon',84,85),SP,g('esign',75),g('ja',80),g('ya',82),g('ka',79),g('aasign',78),g('na_pulli',70,poly=P70c),g('ta',77),g('nnna_pulli',83,74)]),
's6':('c','.small','திரைக்கதை,வசனம்: டைரக்ஷன்:',[g('ta_isign',90),g('aisign',92),g('ra',96),g('ka_pulli',91,86),g('ka',99),g('aisign',97),g('ta',101),g('comma',109),g('va',100),g('ca',98,poly=P98a),g('nnna',98,poly=P98b),g('ma_pulli',104,89),g('colon',105,108),SP,g('aisign',94),g('tta',107),g('ra',102),g('ka_ssa',95,87,93),g('nnna_pulli',103,88),g('colon',106,110)]),
'b7':('c','.bold','ஸ்ரீதர்',[g('shri',112),g('ta',115),g('ra_pulli',114,111)]),
'p1':('p','.pictures','சரவணா பிக்சர்ஸ்',[g('ca',7),g('ra',8),g('va',10),g('nna_aasign.old',6),SP,g('pa_isign',4),g('ka_pulli',5,1),g('ca',11),g('ra_pulli',9,2),g('sa_pulli',12,3)]),
}
def off(P,o): return [(x-o[0],y-o[1]) for x,y in P]
OF=(200,226);OB=(272,892);OS=(194,722);OC=(326,929)
A17=off([(420,755),(420,720),(449.4,720),(449.4,755)],OS); T17=off([(449.4,720),(457.2,720),(457.2,742.3),(455,742.6),(449.4,752)],OS); R17=off([(457.2,720),(475,720),(475,755),(450,755),(455,742.6),(457.2,742.3)],OS)
C4=off([(550,720),(574.3,720),(574.3,755),(550,755)],OS);N4=off([(574.3,720),(591.5,720),(591.5,755),(574.3,755)],OS);K4=off([(591.5,720),(612,720),(612,755),(591.5,755)],OS)
LINES.update({
'fa':('fa','.pictures','சரவணா பிலிம்ஸ்',[g('ca',6),g('ra',7),g('va',10),g('nna_aasign.old',5,11),SP,g('pa_isign',3),g('la_isign',4),g('ma_pulli',8,1),g('sa_pulli',9,2)]),
'fb':('fb','','சரவணா பிலிம்ஸ்',[g('ca',11),g('ra',13),g('va',10),g('nna_aasign.old',9),SP,g('pa_isign',7),g('la_isign',6),g('ma_pulli',12,4),g('sa_pulli',8,5)]),
'st':('st','','கதை: ரா.கி.ரங்கராஜன். டைரக்ஷன்: கே.சங்கர்',[g('ka',16),g('aisign',18),g('ta',19),g('colon',25),SP,g('ra',20),g('aasign',22),g('period',28),g('ka_isign',9),g('period',26),g('ra',15),g('nga_pulli',3),g('ka',11),g('ra',12),g('aasign',10),g('ja',8),g('nnna_pulli',2),g('period',24),SP,g('aisign',17,poly=A17),g('tta',17,poly=T17),g('ra',17,poly=R17),g('ka_ssa',6,21),g('nnna_pulli',5),g('colon',23,29),SP,g('eesign',7),g('ka',14),g('period',27),g('ca',4,poly=C4),g('nga_pulli',4,poly=N4),g('ka',4,poly=K4),g('ra_pulli',13,1)]),
'ch':('ch','','சென்னை-18',[g('esign',4),g('ca',6),g('nnna_pulli',2),g('nnna_aisign.old',3),g('hyphen',8),g('one',7),g('eight',5)]),
})
LINES['c1']=('c','')+LINES['c1'][2:]
PUNCT={'comma','period','colon','hyphen','one','eight'}
LOW={'fa','fb','st','ch'}
def full(n,style):
    if n in PUNCT: return n+style
    if n.endswith('.old'): return n[:-4]+T+'.old'+style
    return n+T+style

# judge ruling: no counters forced open where the scan is solid (EYES emptied); FILLS close hairline gaps that are closed at the
# scan's 50% level; CUTS open a link that is open there. image px (low-res: offset by ROI origin): x,y,radius
EYES={'c':[],'p':[]}
def _o(L,o): return [(x-o[0],y-o[1],r) for x,y,r in L]
FILLS={'c':[(699.4,45,1.9),(118.2,45,1.6),(663.6,46.8,1.5),(548.6,207.4,1.4)],'p':[],
 'fa':_o([(350.3,240.4,.9),(300.7,258.3,1.2)],OF),'fb':[],'st':_o([(511.4,739.8,.9)],OS),'ch':[]}
CUTS={'fa':_o([(306.9,245.6,.9)],OF)}
