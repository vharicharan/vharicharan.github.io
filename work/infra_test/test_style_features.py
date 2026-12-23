"""Per-style feature files: every block type must apply under the Tamil shaper."""
import sys
from pathlib import Path
import pytest
import ufoLib2
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "work/infra_test"
sys.path[:0] = [str(ROOT / "tools"), str(HERE)]
import build, shape, make_test_ufo  # noqa: E402

FEA = """
languagesystem DFLT dflt;          # tolerated: stripped by the build
@INIT = [ra-tamil ka-tamil missing-tamil];
lookup initials {
    ignore sub @TAMIL ra-tamil';
    sub ra-tamil' by ra-tamil.init;
    ignore sub @TAMIL ka-tamil';
    sub ka-tamil' by ka-tamil.init;
} initials;
lookup gone { sub ma-tamil by ma-tamil.notthere; } gone;
lookup alt { sub ma-tamil by ma-tamil.h1; } alt;
feature calt { lookup initials; lookup gone; } calt;
feature ss02 {
    featureNames { name "something else"; };
    sub ra-tamil.init ma-tamil' lookup alt;
    sub space pa-tamil' lookup gone;
    sub [ta-tamil missing-tamil] by [ta-tamil.small missing-tamil.small];
    sub nna_aasign-tamil.old by nna_aasign-tamil.old.pictures;
    sub ya-tamil missing-tamil by shri-tamil;
    pos ya-tamil <0 0 111 0>;
    pos va-tamil' 40 missing-tamil;
} ss02;
feature kern { pos la-tamil ma-tamil -70; pos comma period -9; } kern;
feature dist { pos va-tamil la-tamil 33; } dist;
"""
ALTS = ["ra-tamil.init", "ka-tamil.init", "ma-tamil.h1", "ta-tamil.small",
        "nna_aasign-tamil.old.pictures"]
PLIST = {("ka-tamil", "ma-tamil"): -55, ("comma", "comma"): -12}


@pytest.fixture(scope="module", params=["both", "taml", "tml2"])
def font(request):
    make_test_ufo.make(HERE / "Style.ufo", PLIST)
    u = ufoLib2.Font.open(HERE / "Style.ufo", lazy=False)
    for name in ALTS:
        g = u.newGlyph(name)
        g.copyDataFromGlyph(u[name.rsplit(".", 1)[0]])
        g.unicodes = []
    u.save(HERE / "Style.ufo", overwrite=True)
    (HERE / "style.fea").write_text(FEA)
    out = HERE / "Style.ttf"
    cov = build.build(HERE / "Style.ufo", out, "Text", woff2=False,
                      style_fea=HERE / "style.fea")
    assert sorted(cov["alternates"]) == sorted(ALTS) and not cov["extra"]
    if request.param != "both":  # force HarfBuzz onto one of the two script tags
        drop = {"taml": "tml2", "tml2": "taml"}[request.param]
        tt = TTFont(out)
        for tag in ("GSUB", "GPOS"):
            sl = tt[tag].table.ScriptList
            sl.ScriptRecord = [r for r in sl.ScriptRecord if r.ScriptTag != drop]
            sl.ScriptCount = len(sl.ScriptRecord)
        out = HERE / "Style-one.ttf"
        tt.save(out)
    return shape.Font(out)


def names(font, s, f=None):
    return " ".join(g["name"].replace("-tamil", "") for g in font.shape(s, f))


def adv(font, s, f=None):
    return [g["advance"] for g in font.shape(s, f)]


def delta(font, s, f=None):
    """advance change relative to all positioning features off"""
    off = dict(shape.parse_features(f), kern=0, dist=0)
    return [a - b for a, b in zip(adv(font, s, f), adv(font, s, off))]


def test_calt_initials_and_ss03(font):
    assert names(font, "ரர கக") == "ra.init ra space ka.init ka"
    assert names(font, "ரர கக", "ss03") == "ra ra space ka ka"
    assert names(font, "ரம", "ss02,ss03") == "ra ma.h1"   # undone after ss02


def test_ss02_gsub(font):
    assert names(font, "ரம") == "ra.init ma"
    assert names(font, "ரம", "ss02") == "ra.init ma.h1"
    assert names(font, "பத", "ss02") == "pa ta.small"
    assert names(font, "அணா", "ss02") == "a nna_aasign.old.pictures"
    assert names(font, "அணா", "ss01") == "a nna aasign"
    assert names(font, "அணா", "ss01,ss02") == "a nna aasign"


def test_ss02_gpos(font):
    assert adv(font, "ய", "ss02")[0] - adv(font, "ய")[0] == 111


def test_style_kern_dist_add_to_plist(font):
    assert delta(font, "லம")[0] == -70      # style kern block
    assert delta(font, "வல")[0] == 33       # style dist block
    assert delta(font, "அகம")[1] == -55     # kerning.plist, Tamil
    assert delta(font, ",.")[0] == -9       # style kern block, common glyphs
    assert delta(font, ",,")[0] == -12      # kerning.plist, common glyphs


def test_feature_names(font):
    table = font.tt["GSUB"].table.FeatureList.FeatureRecord
    named = {r.FeatureTag: font.tt["name"].getDebugName(r.Feature.FeatureParams.UINameID)
             for r in table if r.Feature.FeatureParams}
    assert named == {"ss01": "Modern orthography", "ss02": "Facsimile",
                     "ss03": "No enlarged initials"}
