#!/usr/bin/env python3
"""Generate sources/glyphset.json: the canonical ordered glyph list of CONTRACT.md."""
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VOWELS = "a aa i ii u uu e ee ai o oo au".split()
CONSONANTS = ("ka nga ca nya tta nna ta na pa ma ya ra la va llla lla rra nnna "
              "ja sha ssa sa ha").split()

CHARS = {  # glyph stem -> code point
    "anusvara": 0x0B82, "aytham": 0x0B83,
    **dict(zip(VOWELS, [0x0B85, 0x0B86, 0x0B87, 0x0B88, 0x0B89, 0x0B8A,
                        0x0B8E, 0x0B8F, 0x0B90, 0x0B92, 0x0B93, 0x0B94])),
    "ka": 0x0B95, "nga": 0x0B99, "ca": 0x0B9A, "ja": 0x0B9C, "nya": 0x0B9E,
    "tta": 0x0B9F, "nna": 0x0BA3, "ta": 0x0BA4, "na": 0x0BA8, "nnna": 0x0BA9,
    "pa": 0x0BAA, "ma": 0x0BAE, "ya": 0x0BAF, "ra": 0x0BB0, "rra": 0x0BB1,
    "la": 0x0BB2, "lla": 0x0BB3, "llla": 0x0BB4, "va": 0x0BB5, "sha": 0x0BB6,
    "ssa": 0x0BB7, "sa": 0x0BB8, "ha": 0x0BB9,
    # osign/oosign/ausign are not named in the contract (shapers decompose them);
    # they are listed so that the whole block is covered.
    "aasign": 0x0BBE, "isign": 0x0BBF, "iisign": 0x0BC0, "usign": 0x0BC1,
    "uusign": 0x0BC2, "esign": 0x0BC6, "eesign": 0x0BC7, "aisign": 0x0BC8,
    "osign": 0x0BCA, "oosign": 0x0BCB, "ausign": 0x0BCC, "pulli": 0x0BCD,
    "om": 0x0BD0, "aulengthmark": 0x0BD7,
    **{n: 0x0BE6 + i for i, n in enumerate(
        "zero one two three four five six seven eight nine ten hundred thousand "
        "day month year debit credit asabove rupee number".split())},
}

SUFFIXES = ["pulli", "isign", "iisign", "usign", "uusign"]
OLD_AA = ["nna", "rra", "nnna"]
OLD_AI = ["nna", "la", "lla", "nnna"]

COMMON = [
    (".notdef", None), ("space", 0x20), ("exclam", 0x21), ("quotedbl", 0x22),
    ("quotesingle", 0x27), ("parenleft", 0x28), ("parenright", 0x29),
    ("comma", 0x2C), ("hyphen", 0x2D), ("period", 0x2E), ("slash", 0x2F),
    *[(n, 0x30 + i) for i, n in enumerate(
        "zero one two three four five six seven eight nine".split())],
    ("colon", 0x3A), ("semicolon", 0x3B), ("question", 0x3F),
    ("uni0964", 0x0964), ("uni0965", 0x0965), ("uni200C", 0x200C),
    ("uni200D", 0x200D), ("uni20B9", 0x20B9), ("uni25CC", 0x25CC),
]


def ch(stem):
    return chr(CHARS[stem])


def glyphset():
    out = []

    def add(name, cp, category, desc):
        out.append({"name": name, "unicode": None if cp is None else f"{cp:04X}",
                    "category": category, "description": desc})

    for name, cp in COMMON:
        add(name, cp, "base", "" if cp is None else chr(cp))
    for stem, cp in sorted(CHARS.items(), key=lambda kv: kv[1]):
        cat = "mark" if unicodedata.category(chr(cp)).startswith("M") else "base"
        add(f"{stem}-tamil", cp, cat, chr(cp))
    for c in CONSONANTS:
        for s in SUFFIXES:
            add(f"{c}_{s}-tamil", None, "ligature", ch(c) + ch(s))
    kssa = ch("ka") + ch("pulli") + ch("ssa")
    add("ka_ssa-tamil", None, "ligature", kssa)
    for s in SUFFIXES:
        add(f"ka_ssa_{s}-tamil", None, "ligature", kssa + ch(s))
    add("shri-tamil", None, "ligature",
        ch("sa") + ch("pulli") + ch("ra") + ch("iisign"))
    for c in OLD_AA:
        add(f"{c}_aasign-tamil.old", None, "ligature", ch(c) + ch("aasign"))
    for c in OLD_AI:
        add(f"{c}_aisign-tamil.old", None, "ligature", ch(c) + ch("aisign"))

    assigned = {cp for cp in range(0x0B80, 0x0C00) if unicodedata.name(chr(cp), "")}
    covered = set(CHARS.values())
    assert assigned == covered, (sorted(map(hex, assigned ^ covered)))
    assert len({g["name"] for g in out}) == len(out)
    return out


if __name__ == "__main__":
    gs = glyphset()
    path = ROOT / "sources" / "glyphset.json"
    lines = ",\n".join("  " + json.dumps(g, ensure_ascii=False) for g in gs)
    path.write_text("[\n" + lines + "\n]\n", encoding="utf-8")
    print(f"wrote {path} ({len(gs)} glyphs)")
