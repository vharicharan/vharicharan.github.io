"""compare.py counters: blur-closed versus unsupported versus lost."""
import sys
from pathlib import Path
import cv2
import numpy as np
import pytest
import ufoLib2

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "work/infra_test"
sys.path[:0] = [str(ROOT / "tools"), str(HERE)]
import build, shape, compare  # noqa: E402

SCALE, ORIGIN, SIZE = 0.1, (20.0, 80.0), (100, 180)
HOLE = (270, 270, 330, 330)  # a 6 x 6 px counter in font units


def rect(pen, x0, y0, x1, y1, hole=False):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if hole:
        pts.reverse()
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def make(name, hollow):
    u = ufoLib2.Font()
    u.info.unitsPerEm = 1000
    ka = u.newGlyph("ka-tamil")
    ka.unicodes, ka.width = [0x0B95], 700
    rect(ka.getPen(), 0, 0, 600, 600)
    if hollow:
        rect(ka.getPen(), *HOLE, hole=True)
    ma = u.newGlyph("ma-tamil")
    ma.unicodes, ma.width = [0x0BAE], 700
    rect(ma.getPen(), 0, 0, 120, 600)
    rect(ma.getPen(), 120, 0, 600, 120)
    u.save(HERE / f"{name}.ufo", overwrite=True)
    build.build(HERE / f"{name}.ufo", HERE / f"{name}.ttf", "Dummy", woff2=False,
                style_fea=None)
    return HERE / f"{name}.ttf"


@pytest.fixture(scope="module")
def fonts():
    return make("Hollow", True), make("Solid", False)


def scan(font, hole_level=None):
    """Image of the text; optionally paint the counter at a given ink level."""
    f = shape.load(font)
    a = f.render(f.shape("கம"), SCALE, ORIGIN, SIZE, supersample=8)
    if hole_level is not None:
        x0, y0, x1, y1 = HOLE
        a[int(ORIGIN[1] - y1 * SCALE):int(ORIGIN[1] - y0 * SCALE),
          int(ORIGIN[0] + x0 * SCALE):int(ORIGIN[0] + x1 * SCALE)] = hole_level
    a = cv2.GaussianBlur(a, (0, 0), 0.5)[..., None]
    img = np.float32([48, 56, 64]) * (1 - a) + np.float32([120, 160, 196]) * a
    img += np.random.default_rng(3).normal(0, 3, (*SIZE, 1))
    png = HERE / "hole.png"
    cv2.imwrite(str(png), np.clip(img, 0, 255).astype(np.uint8))
    return png


def run(font, png):
    return compare.compare(font, "கம", png, (0, 0, SIZE[1], SIZE[0]))


def test_clear_counter_matches(fonts):
    r = run(fonts[0], scan(fonts[0]))
    h = r["holes"]
    assert (h["source"], h["font"], h["blur_closed"], h["unsupported"]) == (1, 1, 0, 0)
    assert r["pass"], r


def test_blur_closed_counter(fonts):
    r = run(fonts[0], scan(fonts[0], hole_level=0.65))
    h = r["holes"]
    assert (h["source"], h["font"], h["blur_closed"], h["unsupported"]) == (0, 1, 1, 0), h
    assert r["pass"] and r["boundary_p95_px"] < 0.6 and r["boundary_max_px"] < 2, r


def test_unsupported_hole(fonts):
    r = run(fonts[0], scan(fonts[0], hole_level=1.0))
    h = r["holes"]
    assert (h["source"], h["blur_closed"], h["unsupported"]) == (0, 0, 1), h
    assert not r["pass"]
    assert r["boundary_max_px"] > 1  # its outline is still measured


def test_lost_counter(fonts):
    r = run(fonts[1], scan(fonts[0]))
    assert len(r["holes"]["source_unmatched_at"]) == 1 and not r["pass"]


def _soft_pinch(wall):
    import numpy as np
    soft = np.ones((40, 60), np.float32)
    soft[10:30, 10:28] = 0
    soft[10:30, 32:50] = 0
    soft[18:22, 28:32] = wall
    return soft


def test_split_counter_only_for_faint_pinch():
    import compare
    font = compare.holes(~(_soft_pinch(0) < .5), (0, 0, 15, 10))
    for wall, expected in ((0.54, True), (0.9, False)):  # pinch versus real wall
        soft = _soft_pinch(wall)
        src = compare.holes(soft > .5, (0, 0, 15, 10))
        assert len(font) == 1 and len(src) == 2
        assert compare.split_counter(src[0], src, font, soft) is expected
