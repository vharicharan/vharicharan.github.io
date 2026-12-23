"""Build + score + pretty overlays + hygiene. Test font 'altya' = ya-tamil swapped for ya-tamil.alt (lo-res line form)."""
import sys,json,cv2,numpy as np
sys.path.insert(0,'tools')
import ufoLib2,build,compare
from pathlib import Path
W=Path('work/display');U='sources/Sathiyam-Display.ufo'
build.build(U,W/'test-default.ttf','Display',woff2=False)
u=ufoLib2.Font.open(U,lazy=False)
a=u['ya-tamil.alt'];g=u['ya-tamil'];g.clearContours();g.width=a.width
for c in a:g.appendContour(c)
u.save(W/'test-altya.ufo',overwrite=True);build.build(W/'test-altya.ufo',W/'test-altya.ttf','Display',woff2=False)
L={l['id']:l for l in compare.load_lines()}
R=[]
for font,i in(('test-default','01'),('test-default','05-yaar'),('test-altya','05-yaar')):
    l=L[i];o=W/'overlays'/f'{i}_{font}'
    r=compare.compare(W/(font+'.ttf'),l['text'],l['image'],l['box'],erase=l.get('erase',()),out_prefix=o);R.append(dict(r,id=i+('+altya' if 'alt' in font else '')))
    ov=cv2.imread(f'{o}_overlay.png')
    if i!='01':cv2.imwrite(f'{o}_overlay.png',cv2.resize(ov,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
    print(i,font,r['transform'],r['holes'],r['missing_characters'],r['components'])
compare.table(R);json.dump(R,open(W/'metrics.json','w'),ensure_ascii=False,indent=1)
import pathops
for g in u:
    p=pathops.Path();g.draw(p.getPen(glyphSet=u))
    a0=abs(p.area);n0=len(list(p.contours));
    q=pathops.Path();g.draw(q.getPen(glyphSet=u));q.simplify(fix_winding=True)
    n1=len(list(q.contours))
    s=sum(c.area if hasattr(c,'area') else 0 for c in p.contours)
    if n0!=n1 or abs(q.area-abs(p.area))>30:print('HYGIENE',g.name,n0,n1,p.area,q.area)
    mis=[]
