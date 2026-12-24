#!/usr/bin/env python3
"""Build fonts/Sathiyam-<Style>.ttf/.woff2 from sources/Sathiyam-<Style>.ufo.

usage: python tools/build.py [display|poster|text|line|all] [--strict-coverage]
UFOs are only read, never written. --strict-coverage lists glyphs that are
present but empty (stubs) and exits non-zero if there are any.
"""
import argparse
import json
import sys
import traceback
from pathlib import Path

import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from ufo2ft import compileTTF

from features import make_fea
from inset import inset_glyph

ROOT = Path(__file__).resolve().parent.parent
STYLES = {"display": "Display", "poster": "Poster", "text": "Text", "line": "Line"}
VERSION = (1, 0)
COPYRIGHT = ("Copyright 2026 The Sathiyam Project Authors "
             "(https://github.com/vharicharan/FunWithFonts)")
LICENSE = ("This Font Software is licensed under the SIL Open Font License, "
           "Version 1.1. This license is available with a FAQ at: "
           "https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"
# Units moved off every edge at build time. The Text and Line outlines were traced
# against an ink level that was estimated too low, which made them too heavy;
# tools/photometric.py measures the correction from the scans' grey levels.
INSET = json.loads((ROOT / "sources" / "weight.json").read_text("utf-8"))
MAY_BE_EMPTY = {"space", "uni200C", "uni200D"}


def load_glyphset():
    return json.loads((ROOT / "sources" / "glyphset.json").read_text("utf-8"))


def _extremes(ufo):
    lo, hi = 0, 600
    for glyph in ufo:
        b = glyph.getBounds(ufo)
        if b:
            lo, hi = min(lo, b.yMin), max(hi, b.yMax)
    return lo, hi


def empty_glyphs(ufo):
    """Glyphs (other than space/ZWNJ/ZWJ) that draw no contours at all,
    including composites whose components are empty or missing."""
    def draws(name, seen):
        if name not in ufo or name in seen:
            return False
        glyph = ufo[name]
        return (any(len(c) > 1 for c in glyph.contours)
                or any(draws(c.baseGlyph, seen | {name}) for c in glyph.components))

    return [n for n in ufo.keys() if n not in MAY_BE_EMPTY and not draws(n, set())]


def base_name(name, canon):
    """The glyphset glyph a suffixed alternate (x.init, x.small.alt1, x.old.h2)
    belongs to, or None."""
    while "." in name[1:]:
        name = name.rsplit(".", 1)[0]
        if name in canon:
            return name
    return None


def prepare(ufo, style_name, languagesystems=None, style_fea="auto"):
    """Adjust the in-memory UFO for compilation; return coverage info."""
    glyphset = load_glyphset()
    canon = [g["name"] for g in glyphset]
    present = set(ufo.keys())
    for entry in glyphset:
        if entry["name"] in present and entry["unicode"]:
            glyph = ufo[entry["name"]]
            cp = int(entry["unicode"], 16)
            if not glyph.unicodes:
                glyph.unicodes = [cp]
            elif cp not in glyph.unicodes:
                print(f"  warning: {glyph.name} lacks U+{cp:04X} "
                      f"(has {glyph.unicodes})")
    alternates = sorted(n for n in present - set(canon) if base_name(n, canon))
    extra = sorted(present - set(canon) - set(alternates))
    skip = set(ufo.lib.get("public.skipExportGlyphs", []))
    order = [n for n in canon if n in present] + alternates + extra
    empty = set(empty_glyphs(ufo))
    ufo.lib["public.glyphOrder"] = order

    kwargs = {"languagesystems": languagesystems} if languagesystems else {}
    if style_fea == "auto":
        style_fea = ROOT / "sources" / f"features_{style_name.lower()}.fea"
        style_fea = style_fea if style_fea.exists() else None
    code = Path(style_fea).read_text("utf-8") if style_fea else None
    ufo.features.text = make_fea(present - skip, style_fea=code, **kwargs)

    info = ufo.info
    info.familyName = "Sathiyam"
    info.styleName = style_name
    info.styleMapFamilyName = f"Sathiyam {style_name}"
    info.styleMapStyleName = "regular"
    info.postscriptFontName = f"Sathiyam-{style_name}"
    info.postscriptFullName = f"Sathiyam {style_name}"
    for attr in ("openTypeNamePreferredFamilyName",
                 "openTypeNamePreferredSubfamilyName",
                 "openTypeNameCompatibleFullName", "openTypeNameUniqueID"):
        setattr(info, attr, None)
    info.unitsPerEm = info.unitsPerEm or 1000
    info.versionMajor, info.versionMinor = VERSION
    info.openTypeNameVersion = None
    info.openTypeHeadCreated = info.openTypeHeadCreated or "2026/01/01 00:00:00"
    info.openTypeOS2Type = []  # installable embedding
    info.copyright = COPYRIGHT
    info.openTypeNameLicense = LICENSE
    info.openTypeNameLicenseURL = LICENSE_URL

    # Vertical metrics: the UFO's values win; otherwise extremes + 5%.
    lo, hi = _extremes(ufo)
    margin = 0.05 * (hi - lo)
    asc = info.openTypeHheaAscender
    if asc is None:
        asc = round(hi + margin)
    desc = info.openTypeHheaDescender
    if desc is None:
        desc = round(lo - margin)
    info.openTypeHheaAscender, info.openTypeHheaDescender = asc, desc
    for attr, value in (("openTypeHheaLineGap", 0),
                        ("openTypeOS2TypoAscender", asc),
                        ("openTypeOS2TypoDescender", desc),
                        ("openTypeOS2TypoLineGap", 0),
                        ("openTypeOS2WinAscent", max(asc, round(hi))),
                        ("openTypeOS2WinDescent", max(-desc, round(-lo))),
                        ("ascender", asc), ("descender", desc)):
        if getattr(info, attr) is None:
            setattr(info, attr, value)
    info.openTypeOS2Selection = sorted(set(info.openTypeOS2Selection or []) | {7})
    return {"present": [n for n in canon if n in present],
            "missing": [n for n in canon if n not in present],
            "empty": [n for n in order if n in empty],
            "alternates": alternates, "extra": extra, "total": len(canon),
            "style_fea": str(style_fea) if style_fea else None}


def build(ufo_path, out_path, style_name, woff2=True, languagesystems=None,
          style_fea="auto"):
    ufo = ufoLib2.Font.open(ufo_path, lazy=False)
    weights = INSET.get(style_name.lower(), {"": 0})
    for glyph in ufo:
        cut = next((c for c in weights if c and c in glyph.name), "")
        inset_glyph(glyph, weights[cut])
    coverage = prepare(ufo, style_name, languagesystems, style_fea)
    font = compileTTF(ufo, removeOverlaps=True, overlapsBackend="pathops",
                      cubicConversionError=0.0005, useProductionNames=False)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".tmp")
    font.save(tmp)
    tmp.replace(out_path)
    if woff2:
        w = TTFont(out_path)
        w.flavor = "woff2"
        w.save(out_path.with_suffix(".woff2"))
    return coverage


def report(cov, verbose=True, strict=False):
    print(f"  coverage: {len(cov['present'])} of {cov['total']} glyphset glyphs present")
    if strict:
        inked = len(set(cov["present"]) - set(cov["empty"]))
        print(f"  strict: {inked} glyphset glyphs drawn or blank by design"
              if not cov["empty"] else
              f"  strict: {inked} of {cov['total']} non-empty; EMPTY "
              f"({len(cov['empty'])}): {' '.join(cov['empty'])}")
    if cov["alternates"]:
        print(f"  alternates: {len(cov['alternates'])}")
    if cov["style_fea"]:
        print(f"  style features: {cov['style_fea']}")
    if cov["extra"]:
        print(f"  extra (not in glyphset): {' '.join(cov['extra'])}")
    if cov["missing"] and verbose:
        print(f"  missing ({len(cov['missing'])}): {' '.join(cov['missing'])}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("style", nargs="?", default="all", choices=[*STYLES, "all"])
    ap.add_argument("--no-list", action="store_true", help="omit the missing list")
    ap.add_argument("--strict-coverage", action="store_true",
                    help="flag present-but-empty glyphs; exit 1 if any")
    args = ap.parse_args()
    failed = False
    for key in STYLES if args.style == "all" else [args.style]:
        name = STYLES[key]
        src = ROOT / "sources" / f"Sathiyam-{name}.ufo"
        if not src.exists():
            print(f"{key}: {src.relative_to(ROOT)} does not exist yet, skipped")
            continue
        print(f"{key}: building")
        try:
            cov = build(src, ROOT / "fonts" / f"Sathiyam-{name}.ttf", name)
        except Exception:
            traceback.print_exc()
            print(f"{key}: BUILD FAILED")
            failed = True
            continue
        print(f"  wrote fonts/Sathiyam-{name}.ttf and .woff2")
        report(cov, not args.no_list, args.strict_coverage)
        if args.strict_coverage and cov["empty"]:
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
