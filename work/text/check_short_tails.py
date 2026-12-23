"""Verify the short-tail calt rule: shape every (left glyph, ta/ra/rra form) pair with HarfBuzz,
report effective kerning with and without calt, and rasterise each pair to check that nothing touches."""
import json, collections, numpy as np, cv2, uharfbuzz as hb
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
R = Path(__file__).resolve().parents[2]
import sys
F = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'fonts/Sathiyam-Text.ttf'
font = TTFont(F); gs = font.getGlyphSet(); order = font.getGlyphOrder()
face = hb.Face(hb.Blob.from_file_path(str(F))); hbf = hb.Font(face)
U = {e['name']: chr(int(e['unicode'], 16)) for e in json.load(open(R / 'sources/glyphset.json')) if e['unicode']}

def text(n):
    if n in U: return U[n]
    if n == 'shri-tamil': return '\u0bb8\u0bcd\u0bb0\u0bc0'
    stem = n.split('-')[0]
    ssa = stem.startswith('ka_ssa')
    cons, _, sign = ('ka_ssa', '', stem[7:]) if ssa else stem.partition('_')
    base = '\u0b95\u0bcd\u0bb7' if ssa else U.get(cons + '-tamil')
    if base is None: return None
    if n.endswith('.old'):
        s = U[sign + '-tamil']; return base + s
    if '.' in n: return None
    if not sign: return base
    return base + U[sign + '-tamil']

def shape(s, calt=True):
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hbf, b, {'calt': calt})
    return [order[i.codepoint] for i in b.glyph_infos], [p.x_advance for p in b.glyph_positions]

G = 4; X0, Y0, W, H = -800, -800, 1100, 500
def mask(n):
    pen = DecomposingRecordingPen(gs); gs[n].draw(pen); polys = []; cur = []
    last = None
    def q(p0, p1, p2):
        t = np.linspace(0, 1, 9)[1:, None]
        return (1-t)**2*np.array(p0) + 2*t*(1-t)*np.array(p1) + t*t*np.array(p2)
    for op, a in pen.value:
        if op == 'moveTo': cur = [np.array(a[0], float)]
        elif op == 'lineTo': cur.append(np.array(a[0], float))
        elif op == 'qCurveTo':
            off, end = list(a[:-1]), a[-1]
            if end is None: off.append(off[0]); end = (np.array(off[-1]) + off[0]) / 2; cur = [np.array(end)]; off = list(a[:-1])
            for i, c in enumerate(off):
                e = np.array(end, float) if i == len(off)-1 else (np.array(c, float) + off[i+1]) / 2
                cur += list(q(cur[-1], c, e))
        elif op == 'curveTo': raise ValueError('cubic')
        elif op in ('closePath', 'endPath') and cur: polys.append(np.array(cur)); cur = []
    if not polys: return None
    P = np.vstack(polys); mn = np.floor(P.min(0)/G).astype(int) - 1; mx = np.ceil(P.max(0)/G).astype(int) + 2
    m = np.zeros((mx[1]-mn[1], mx[0]-mn[0]), np.uint8)
    cv2.fillPoly(m, [np.round((p/G - mn)*16).astype(np.int32) for p in polys], 1, cv2.LINE_8, 4)
    return m, mn
M = {}
def get(n):
    if n not in M: M[n] = mask(n)
    return M[n]
def gap(a, b, dx):
    """smallest distance in units between glyph a and glyph b placed dx to its right (0 = touching)"""
    (ma, oa), (mb, ob) = get(a), get(b)
    pa = np.argwhere(ma)[:, ::-1] + oa; pb = np.argwhere(mb)[:, ::-1] + ob + [round(dx/G), 0]
    lo = np.minimum(pa.min(0), pb.min(0)) - 2; hi = np.maximum(pa.max(0), pb.max(0)) + 3
    c = np.ones((hi[1]-lo[1], hi[0]-lo[0]), np.uint8); c[pa[:, 1]-lo[1], pa[:, 0]-lo[0]] = 0
    d = cv2.distanceTransform(c, cv2.DIST_L2, 5)
    return float(d[pb[:, 1]-lo[1], pb[:, 0]-lo[0]].min()) * G

TAILS = [f'{c}{k}-tamil' for c in ('ta', 'ra', 'rra') for k in ('', '_pulli', '_isign', '_iisign')]
LEFT = [n for n in order if '.' not in n.replace('.old', '') and text(n) and n not in ('space', 'uni200C', 'uni200D')
        and not n.endswith('sign-tamil') or n.endswith(('_isign-tamil', '_iisign-tamil', '_usign-tamil', '_uusign-tamil'))]
LEFT = [n for n in LEFT if '.' not in n.replace('.old', '') and n != 'pulli-tamil']
rows = []; skipped = []
for L in LEFT:
    for T in TAILS:
        s = text(L) + text(T)
        g1, a1 = shape(s); g0, a0 = shape(s, False)
        if len(g1) != 2 or g1[0] != L or g1[1].split('.')[0] != T: skipped.append((L, T)); continue
        k1 = a1[0] - font['hmtx'][L][0]; k0 = a0[0] - font['hmtx'][L][0]
        rows.append((L, T, g1[1].endswith('.short'), k0, k1, gap(L, g0[1], a0[0]), gap(L, g1[1], a1[0])))
print('left glyphs', len(LEFT), 'pairs shaped', len(rows), 'skipped (do not shape to that glyph pair)', len(skipped))
fired = [r for r in rows if r[2]]
print('calt fired on', len(fired), 'pairs')
for name, i, j in (('without calt (before)', 3, 5), ('with calt (after)', 4, 6)):
    big = [r for r in rows if r[i] > 80]
    print(f'{name}: tail pairs with kern > 80: {len(big)}, max kern {max(r[i] for r in rows)}, min ink gap {min(r[j] for r in rows):.0f}, touching (<8u): {sum(r[j] < 8 for r in rows)}')
for r in rows:
    if r[4] > 80: print('  left >80:', r[0], r[1], r[4])
    if r[6] < 8: print('  touching:', r[0], r[1], 'short' if r[2] else 'long', r[6])
print('smallest gaps where calt fired', sorted((round(r[6]), r[0], r[1]) for r in fired)[:6])
# all default class pairs still over 80 (non-tail causes)
import ufoLib2
u = ufoLib2.Font.open(R / 'sources/Sathiyam-Text.ufo')
tails = set(TAILS) | {t + '.short' for t in TAILS}
rest = collections.Counter(); n = 0; ex = {}
for (a, b), v in u.kerning.items():
    A = [x for x in u.groups[a] if not x.endswith('.short')]; B = [x for x in u.groups[b] if x not in tails]
    if v > 80 and A and B:
        n += 1
        ex.setdefault((a[13:], b[13:]), v)
print('class pairs > 80 not involving ta/ra/rra on the right:', n)
for i, t in ((0, 'by left class'), (1, 'by right class')):
    print(t, collections.Counter(k[i] for k in ex).most_common())
print('  max', max(ex.values()))
