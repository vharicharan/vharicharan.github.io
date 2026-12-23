"""compare.py end to end: render with the dummy font, degrade, recover."""
import sys, json
from pathlib import Path
import numpy as np, cv2, pytest
ROOT = Path('/home/user/vharicharan.github.io'); HERE = ROOT/'work/infra_test'
sys.path[:0] = [str(ROOT/'tools'), str(HERE)]
import build, shape, compare, make_test_ufo

@pytest.fixture(scope="module")
def fontpath():
    make_test_ufo.make(HERE/'Test.ufo')
    build.build(HERE/'Test.ufo', HERE/'Test.ttf', 'Text', woff2=False, style_fea=None)
    return HERE/'Test.ttf'

def scene(font, text, px_per_unit, origin, angle, size, seed=1, noise=7, blur=0.6):
    f = shape.load(font)
    a = f.render(f.shape(text), px_per_unit, origin, size, angle, supersample=8)
    a = cv2.GaussianBlur(a, (0, 0), blur)[..., None]
    bg, ink = np.float32([48, 56, 64]), np.float32([120, 160, 196])  # BGR
    img = bg*(1-a) + ink*a + np.random.default_rng(seed).normal(0, noise, (*size, 1))
    ok, enc = cv2.imencode('.jpg', np.clip(img, 0, 255).astype(np.uint8), [1, 85])
    return cv2.imdecode(enc, 1)

@pytest.mark.parametrize("text,s,origin,angle", [
    ("இது சத்தியம்", 0.100, (31.3, 92.6), 0.0),
    ("சரவணா பிக்சர்ஸ்", 0.063, (22.7, 61.2), 0.6),
    ("எங்கள் காணிக்கைகள்!", 0.045, (18.25, 49.75), -0.8)])
def test_recover(fontpath, text, s, origin, angle):
    f = shape.load(fontpath); g = f.shape(text); b = f.bounds(g)
    size = (int((b[3]-b[1])*s)+60, int((b[2]-b[0])*s)+60)
    origin = (origin[0], 30 + b[3]*s)
    img = scene(fontpath, text, s, origin, angle, size)
    png = HERE/'synth.png'; cv2.imwrite(str(png), img)
    r = compare.compare(fontpath, text, png, (0, 0, size[1], size[0]), out_prefix=HERE/'synth')
    t = r["transform"]
    print(text, r["iou"], r["boundary_mean_px"], r["boundary_p95_px"], r["boundary_max_px"],
          t, (s, origin, angle), r["colours_rgb"], r["components"], r["holes"])
    assert abs(t["scale_px_per_unit"]/s - 1) < 0.004
    assert abs(t["origin_x"]-origin[0]) < 0.35 and abs(t["origin_y"]-origin[1]) < 0.35
    assert abs(t["angle_deg_clockwise"]-angle) < 0.2
    assert r["boundary_mean_px"] < 0.3 and r["boundary_p95_px"] < 0.6 and r["iou"] > 0.95
    assert not r["components"]["source_unmatched"] and not r["components"]["font_unmatched"]
    assert r["holes"]["source"] == r["holes"]["font"]
    assert cv2.imread(str(HERE/'synth_repro.png')).shape == img.shape

def test_detects_errors(fontpath):
    text = "கமல"
    img = scene(fontpath, text, 0.1, (30, 90), 0, (130, 240))
    png = HERE/'synth.png'; cv2.imwrite(str(png), img)
    r = compare.compare(fontpath, "கமழ", png, (0, 0, 240, 130))
    assert not r["pass"] and r["boundary_p95_px"] > 1
