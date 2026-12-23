"""Open the small ஜ counter the scan shows in line 03-3 (facsimile
alternates only). Run once after regenerating the UFO. usage: <dir with line json files>..."""
import sys, json, math
from pathlib import Path
import cv2, numpy as np, ufoLib2
from ufoLib2.objects import Contour, Point
sys.path.insert(0, 'tools')
import compare, shape
from inset import _area
SLIM = 8  # the build widens counters by this much per side
ufo = ufoLib2.Font.open('sources/Sathiyam-Text.ufo'); lines = {l['id']: l for l in compare.load_lines()}
for f in sys.argv[1:]:
    r = json.load(open(f)); L = lines[r['id']]; t = r['transform']
    src = compare.analyse_source(compare.ROOT / L['image'], L['box'], L.get('erase', ()))
    font = shape.load(r['font']); gl = font.shape(r['text'], r['features'])
    for h in compare.holes(compare.drop_specks(src['mask'])[0], src['box']):
        if h['at'] not in r['holes']['source_unmatched_at']: continue
        a = math.radians(t['angle_deg_clockwise']); s = t['scale_px_per_unit']
        def unit(x, y):
            dx, dy = x - t['origin_x'], y - t['origin_y']
            return (dx*math.cos(a)+dy*math.sin(a))/s, -(-dx*math.sin(a)+dy*math.cos(a))/s
        cx, cy = unit(*h['at']); (_, _), (w, hh), ang = cv2.fitEllipse(max(cv2.findContours(h['mask'].astype(np.uint8),0,1)[0], key=len))
        rad = [max(v/2/compare.UP/s - SLIM, 7) for v in (w, hh)]
        th = -math.radians(ang)
        # glyph under the point: last one whose ink box contains it
        hit = None
        for g in gl:
            b = font.bounds([g])
            if b and b[0] <= cx <= b[2] and b[1] <= cy <= b[3] and g['name'].startswith('ja'): hit = g
        if hit is None: continue
        gx, gy = hit['x'], hit['y']; k = .5523
        P = [(1,0,1),(1,k,0),(k,1,0),(0,1,1),(-k,1,0),(-1,k,0),(-1,0,1),(-1,-k,0),(-k,-1,0),(0,-1,1),(k,-1,0),(1,-k,0)]
        glyph = ufo[hit['name']]
        big = max((_area([(p.x,p.y) for p in c]) for c in glyph.contours), key=abs)
        if big > 0: P = [P[0]] + P[:0:-1]
        pts = []
        for x, y, on in P:
            X, Y = x*rad[0], y*rad[1]
            pts.append(Point(round(cx-gx+X*math.cos(th)-Y*math.sin(th)), round(cy-gy+X*math.sin(th)+Y*math.cos(th)), 'curve' if on else None))
        glyph.contours.append(Contour(pts)); print(r['id'], hit['name'], 'radii', [round(v+SLIM) for v in rad], 'at', round(cx-gx), round(cy-gy))
ufo.save()
