#!/usr/bin/env python3
"""Full-coverage shaping test of built fonts.

usage: python tools/coverage_test.py [display|poster|text|line|all]
       python tools/coverage_test.py --font F.ttf [--name NAME] [--out DIR]

Fails on .notdef, dotted circle, or a shaped glyph with an empty outline
(space excepted), in default and ss01 modes, and on any empty suffixed
alternate in the font (x.init, x.small, x.alt2, ...). Exit status 1 on any failure.
"""
import argparse
import json
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen

import shape
from build import STYLES, base_name, load_glyphset
from make_glyphset import CHARS, CONSONANTS, VOWELS

ROOT = Path(__file__).resolve().parent.parent
SIGNS = ("aasign isign iisign usign uusign esign eesign aisign "
         "osign oosign ausign").split()
PUNCT = ".,:;!?-'\"()/"


def cases():
    """(group, string) pairs."""
    ch = lambda stem: chr(CHARS[stem])
    pulli = ch("pulli")
    bases = [ch(c) for c in CONSONANTS] + [ch("ka") + pulli + ch("ssa")]
    for base in bases:
        yield "consonant", base
        yield "pulli", base + pulli
        for sign in SIGNS:
            yield sign, base + ch(sign)
    for v in VOWELS:
        yield "vowel", ch(v)
    yield "aytham", ch("aytham")
    for first in ("sa", "sha"):
        yield "shri", ch(first) + pulli + ch("ra") + ch("iisign")
    for cp in [0x0BD0, *range(0x0BE6, 0x0BFB)]:
        yield "tamil_digits_symbols", chr(cp)
    for c in "0123456789":
        yield "ascii_digits", c
    for c in PUNCT + " ":
        yield "punctuation", c


def empty_outlines(font):
    glyphset = font.tt.getGlyphSet()
    empty = set()
    for name in font.order:
        pen = BoundsPen(glyphset)
        glyphset[name].draw(pen)
        if pen.bounds is None and name != "space":
            empty.add(name)
    return empty


def run(font_path):
    font = shape.load(font_path)
    empty = empty_outlines(font)
    failures, groups, total = [], {}, 0
    for mode, features in (("default", None), ("ss01", "ss01")):
        for group, text in cases():
            names = [g["name"] for g in font.shape(text, features)]
            problems = []
            if ".notdef" in names:
                problems.append("notdef")
            if "uni25CC" in names:
                problems.append("dotted_circle")
            bad = sorted({n for n in names if n in empty and n != ".notdef"})
            if bad:
                problems.append("empty:" + ",".join(bad))
            if not names:
                problems.append("no_glyphs")
            total += 1
            tally = groups.setdefault(group, [0, 0])
            tally[1] += 1
            if problems:
                tally[0] += 1
                failures.append({
                    "mode": mode, "group": group, "text": text,
                    "codepoints": " ".join(f"{ord(c):04X}" for c in text),
                    "glyphs": names, "problems": problems})
    canon = {g["name"] for g in load_glyphset()}
    alternates = [n for n in font.order if n not in canon and base_name(n, canon)]
    empty_alternates = sorted(set(alternates) & empty)
    return {"font": str(font_path), "pass": not failures and not empty_alternates,
            "cases": total, "alternates": len(alternates),
            "empty_alternates": empty_alternates,
            "failed": len(failures),
            "failed_by_group": {g: f"{f}/{n}" for g, (f, n) in groups.items() if f},
            "failing_empty_glyphs": sorted(
                {n for r in failures for p in r["problems"]
                 if p.startswith("empty:") for n in p[6:].split(",")}),
            "failures": failures}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("style", nargs="?", default="all", choices=[*STYLES, "all"])
    ap.add_argument("--font", help="test this file instead of fonts/*.ttf")
    ap.add_argument("--name", help="name for the report of --font (default: file stem)")
    ap.add_argument("--out", default=str(ROOT / "work" / "compare"))
    args = ap.parse_args()
    if args.font:
        targets = [(args.name or Path(args.font).stem, Path(args.font))]
    else:
        keys = STYLES if args.style == "all" else [args.style]
        targets = [(k, ROOT / "fonts" / f"Sathiyam-{STYLES[k]}.ttf") for k in keys]
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    ok = True
    for name, path in targets:
        out = outdir / f"coverage_{name}.json"
        if not path.exists():
            print(f"{name}: FAIL (font not built: {path.name})")
            out.write_text(json.dumps({"font": str(path), "pass": False,
                                       "error": "font not built"}), "utf-8")
            ok = False
            continue
        res = run(path)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
        summary = " ".join(f"{g}={v}" for g, v in res["failed_by_group"].items())
        print(f"{name}: {'PASS' if res['pass'] else 'FAIL'} "
              f"{res['cases'] - res['failed']}/{res['cases']}" +
              (f"  failing: {summary}" if summary else "") +
              (f"  empty alternates: {len(res['empty_alternates'])}"
               if res["empty_alternates"] else ""))
        ok &= res["pass"]
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
