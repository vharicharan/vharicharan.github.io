"""Shaping tests against the dummy font, for tml2 and old-spec taml."""
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "work/infra_test"
sys.path[:0] = [str(ROOT / "tools"), str(HERE)]
import build, shape, make_test_ufo  # noqa: E402

KERN = {("ka-tamil", "ma-tamil"): -55, ("ka_pulli-tamil", "ka-tamil"): -35,
        ("nna_aasign-tamil.old", "comma"): -25, ("comma", "period"): -15}

TRANSCRIPTIONS = [
    "இது சத்தியம்", "சரவணா பிக்சர்ஸ்", "சிவாஜி கணேசன், சாவித்திரி,",
    "எஸ்.வி. சுப்பையா, டி.எஸ். பாலையா,", "அசோகன், ஜாவர் சீதாராமன்,",
    "நாகேஷ், மனோரமா", "கதை: ஜெயகாந்தன்", "திரைக்கதை,வசனம்: டைரக்ஷன்:", "ஸ்ரீதர்",
    "ரசிகப் பெருமக்களுக்கு", "எங்கள் காணிக்கைகள்!", "சரவணா பிலிம்ஸ்",
    "யாருக்காக அழுதான்?", "கதை: ரா.கி.ரங்கராஜன். டைரக்ஷன்: கே.சங்கர்", "சென்னை-18"]

def t(s):  # expand short names
    return [n if n in PLAIN or "." in n else n + "-tamil" for n in s.split()]
PLAIN = {"space", "comma", "period", "colon", "exclam", "question", "hyphen", "one", "eight"}

DEFAULT = {
    "க்ஷ": "ka_ssa", "க்ஷி": "ka_ssa_isign", "க்ஷு": "ka_ssa_usign",
    "க்ஷூ": "ka_ssa_uusign", "க்ஷீ": "ka_ssa_iisign", "க்ஷ்": "ka_ssa_pulli",
    "க்ஷா": "ka_ssa aasign", "க்ஷை": "aisign ka_ssa", "க்ஷொ": "esign ka_ssa aasign",
    "ஸ்ரீ": "shri", "ஶ்ரீ": "shri",
    "கு": "ka_usign", "கூ": "ka_uusign", "கி": "ka_isign", "கீ": "ka_iisign", "க்": "ka_pulli",
    "க்க": "ka_pulli ka", "க்கை": "ka_pulli aisign ka", "ப்ரா": "pa_pulli ra aasign",
    "ணா": "nna_aasign-tamil.old", "றா": "rra_aasign-tamil.old", "னா": "nnna_aasign-tamil.old",
    "ணை": "nna_aisign-tamil.old", "லை": "la_aisign-tamil.old",
    "ளை": "lla_aisign-tamil.old", "னை": "nnna_aisign-tamil.old",
    "ணொ": "esign nna_aasign-tamil.old", "ணோ": "eesign nna_aasign-tamil.old",
    "றொ": "esign rra_aasign-tamil.old", "றோ": "eesign rra_aasign-tamil.old",
    "னொ": "esign nnna_aasign-tamil.old", "னோ": "eesign nnna_aasign-tamil.old",
    "னௌ": "esign nnna aulengthmark",
    "கொ": "esign ka aasign", "கோ": "eesign ka aasign", "கௌ": "esign ka aulengthmark",
    "கை": "aisign ka", "கெ": "esign ka", "கே": "eesign ka",
    "ண்": "nna_pulli", "னி": "nnna_isign", "லு": "la_usign",
}
MODERN = dict(DEFAULT, **{
    "ணா": "nna aasign", "றா": "rra aasign", "னா": "nnna aasign",
    "ணை": "aisign nna", "லை": "aisign la", "ளை": "aisign lla", "னை": "aisign nnna",
    "ணொ": "esign nna aasign", "ணோ": "eesign nna aasign",
    "றொ": "esign rra aasign", "றோ": "eesign rra aasign",
    "னொ": "esign nnna aasign", "னோ": "eesign nnna aasign"})
# every consonant x every precomposed sign
from make_glyphset import CONSONANTS, SUFFIXES, CHARS  # noqa: E402
for c in CONSONANTS:
    for s in SUFFIXES:
        DEFAULT[chr(CHARS[c]) + chr(CHARS[s])] = f"{c}_{s}"
        MODERN[chr(CHARS[c]) + chr(CHARS[s])] = f"{c}_{s}"

@pytest.fixture(scope="module", params=[("DFLT", "taml", "tml2"), ("DFLT", "taml"),
                                        ("DFLT", "tml2")], ids=["all", "taml", "tml2"])
def font(request):
    make_test_ufo.make(HERE / "Test.ufo", KERN)
    out = HERE / f"Test-{'-'.join(request.param)}.ttf"
    build.build(HERE / "Test.ufo", out, "Text", woff2=False,
                languagesystems=request.param, style_fea=None)
    return shape.Font(out)

def names(font, s, f=None):
    return [g["name"] for g in font.shape(s, f)]

@pytest.mark.parametrize("feats,table", [(None, DEFAULT), ("ss01", MODERN)],
                         ids=["old", "ss01"])
def test_table(font, feats, table):
    bad = {s: names(font, s, feats) for s, e in table.items()
           if names(font, s, feats) != t(e)}
    assert not bad

@pytest.mark.parametrize("feats", [None, "ss01"])
def test_transcriptions(font, feats):
    for s in TRANSCRIPTIONS:
        n = names(font, s, feats)
        assert ".notdef" not in n and "uni25CC" not in n, (s, n)
        assert "pulli-tamil" not in n and not any("usign-tamil" == x for x in n), (s, n)

def test_kern(font):
    for s, (l, r), v in [("கம", ("ka-tamil", "ma-tamil"), -55),
                         ("க்க", ("ka_pulli-tamil", "ka-tamil"), -35),
                         ("ணா,", ("nna_aasign-tamil.old", "comma"), -25),
                         (",.", ("comma", "period"), -15)]:
        a, b = font.shape(s), font.shape(s, "kern=0,dist=0")
        assert [g["name"] for g in a] == [l, r]
        assert a[0]["advance"] - b[0]["advance"] == v, (s, a, b)

def test_prune():
    """A UFO with glyphs missing must still build and fall back."""
    import ufoLib2
    make_test_ufo.make(HERE / "Partial.ufo")
    u = ufoLib2.Font.open(HERE / "Partial.ufo", lazy=False)
    for n in ["ka_ssa-tamil", "shri-tamil", "ka_usign-tamil", "nna_aasign-tamil.old"]:
        del u[n]
    u.save(HERE / "Partial.ufo", overwrite=True)
    cov = build.build(HERE / "Partial.ufo", HERE / "Partial.ttf", "Text", woff2=False,
                      style_fea=None)
    assert len(cov["missing"]) == 4
    f = shape.Font(HERE / "Partial.ttf")
    assert names(f, "கு") == ["ka-tamil", "usign-tamil"]
    assert names(f, "ணா") == ["nna-tamil", "aasign-tamil"]
    assert names(f, "க்ஷ") == ["ka_pulli-tamil", "ssa-tamil"]
    assert names(f, "ஸ்ரீ") == ["sa_pulli-tamil", "ra_iisign-tamil"]
