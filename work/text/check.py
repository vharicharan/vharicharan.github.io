"""Official build (tools/build.py) to a private path, scored with tools/compare.py in every relevant mode."""
import sys,json; from pathlib import Path; H=Path(__file__).resolve().parent; ROOT=H.parents[1]; sys.path.insert(0,str(ROOT/'tools'))
import build,compare
ft={'02':'ss02,ss06','03-1':'ss02','03-2':'ss02','03-3':'ss02','03-4':'ss02','03-5':'ss02,ss04','03-6':'ss02,ss04','03-7':'ss02,ss05','05-films-a':'ss02,ss06','05-story':'ss02','05-films-b':'ss02','05-chennai':'ss02'}
font=H/'crops/check.ttf'; cov=build.build(ROOT/'sources/Sathiyam-Text.ufo',font,'Text',woff2=False)
out=H/'overlays'; out.mkdir(exist_ok=True); rs=[]
FIX={'03-4':[[515,285,546,300],[29,299,370,300],[421,294,437,300]],'03-5':[[26,285,378,298],[378,285,421,298],[421,285,437,293],[437,285,478,298],[478,285,516,298],[546,285,572,298],[180,338,202,344],[506,341,528,344]]}
for l in compare.load_lines():
    if l['id'] not in ft: continue
    f=ft[l['id']]
    for tag,feat,er in [('facsimile',f,l.get('erase',())),('default',','.join(x for x in f.split(',') if x!='ss02'),l.get('erase',()))]+([('facsimile_fixedbox',f,FIX[l['id']])] if l['id'] in FIX else []):
        r=compare.compare(font,l['text'],ROOT/l['image'],l['box'],feat,er,out/f"{l['id']}_{tag}"); r['id']=l['id']+' '+{'facsimile':'fac','default':'def','facsimile_fixedbox':'fix'}[tag]; r['features_used']=feat; rs.append(r)
compare.table(rs)
if '-v' in sys.argv:
    for r in rs:
        if ' def' in r['id']: continue
        print(r['id'],r['transform']['scale_px_per_unit'],r['transform']['angle_deg_clockwise'],'src-holes',[tuple(map(float,h)) for h in r['holes']['source_unmatched_at']],'font-holes',[tuple(map(float,h)) for h in r['holes']['font_unmatched_at']],'comps',[([float(x) for x in c['bbox']],c['area_px']) for c in r['components']['source_unmatched']+r['components']['font_unmatched']])
json.dump(rs,open(out/'metrics.json','w'),ensure_ascii=False,indent=1)
