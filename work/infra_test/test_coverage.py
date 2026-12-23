"""coverage_test.py and --strict-coverage against the dummy font."""
import sys
from pathlib import Path
import ufoLib2

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "work/infra_test"
sys.path[:0] = [str(ROOT / "tools"), str(HERE)]
import build, coverage_test, make_test_ufo  # noqa: E402


def test_full_and_broken():
    make_test_ufo.make(HERE / "Cov.ufo")
    cov = build.build(HERE / "Cov.ufo", HERE / "Cov.ttf", "Text", woff2=False, style_fea=None)
    assert cov["empty"] == [] and cov["missing"] == []
    res = coverage_test.run(HERE / "Cov.ttf")
    assert res["pass"], res["failures"][:5]

    u = ufoLib2.Font.open(HERE / "Cov.ufo", lazy=False)
    u["ka_usign-tamil"].clearContours()          # empty stub
    del u["zero-tamil"]                          # missing -> .notdef
    u.save(HERE / "Cov.ufo", overwrite=True)
    cov = build.build(HERE / "Cov.ufo", HERE / "Cov.ttf", "Text", woff2=False, style_fea=None)
    assert cov["empty"] == ["ka_usign-tamil"]
    res = coverage_test.run(HERE / "Cov.ttf")
    assert not res["pass"] and res["failed"] == 4
    assert res["failing_empty_glyphs"] == ["ka_usign-tamil"]
