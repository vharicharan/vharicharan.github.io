"""Throwaway UFO: distinct dummy shapes for every glyph in glyphset.json."""
import json, random, sys, zlib
from pathlib import Path
import ufoLib2

ROOT = Path(__file__).resolve().parents[2]

def poly(glyph, pts):
    pen = glyph.getPen()
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()

def make(path, kerning=None):
    ufo = ufoLib2.Font()
    ufo.info.unitsPerEm = 1000
    for e in json.loads((ROOT / "sources/glyphset.json").read_text()):
        name = e["name"]
        g = ufo.newGlyph(name)
        if e["unicode"]:
            g.unicodes = [int(e["unicode"], 16)]
        if name in ("uni200C", "uni200D"):
            g.width = 0
            continue
        if name == "space":
            g.width = 300
            continue
        r = random.Random(zlib.crc32(name.encode()))
        w = r.randrange(380, 700, 10)
        g.width = w + 80
        # random quadrilateral outline, a top spur and a counter
        a, b, c, d = (r.randrange(0, 140, 10) for _ in range(4))
        poly(g, [(40 + a, 0), (40 + w, b), (40 + w - c, 600), (40 + w // 2, 600),
                 (40 + w // 2 - 30, 600 + 40 + d), (40, 600 - d)])
        hx, hy = 40 + r.randrange(140, max(150, w - 180), 10), r.randrange(150, 350, 10)
        poly(g, [(hx, hy), (hx, hy + 130), (hx + 100, hy + 130), (hx + 100, hy)])
    ufo.kerning.update(kerning or {})
    ufo.save(path, overwrite=True)

if __name__ == "__main__":
    make(sys.argv[1] if len(sys.argv) > 1 else ROOT / "work/infra_test/Test.ufo")
