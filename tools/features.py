#!/usr/bin/env python3
"""Feature-file generator shared by all Sathiyam styles.

make_fea(available) returns feature code containing only rules whose glyphs all
exist. Running this file writes the full (unpruned) version to
sources/features.fea; tools/build.py generates the pruned per-style version.

Ordering matters. HarfBuzz applies `akhn` in its own early stage, and psts and
ss01 together in the final stage in LOOKUP INDEX order, so the ss01 lookup that
undoes the old-orthography ligatures must be defined after the lookup that
forms them. By then pre-base signs (ai, e, ee) have been reordered, so the ai
ligatures match "aisign consonant".
"""
import logging
from io import StringIO
from pathlib import Path

from fontTools.feaLib import ast
from fontTools.feaLib.parser import Parser

from make_glyphset import CONSONANTS, OLD_AA, OLD_AI, SUFFIXES

ROOT = Path(__file__).resolve().parent.parent


def g(stem):
    return f"{stem}-tamil"


# ---------------------------------------------------------------- per-style fea

def _names(x):
    return (x,) if isinstance(x, str) else tuple(x.glyphSet())


def prune_fea(text, available=None):
    """Return the per-style feature code with every rule that needs a missing
    glyph removed (classes are expanded in place). The class @TAMIL (all Tamil
    glyphs of this font, alternates included) is predefined."""
    lines = [l for l in text.splitlines()
             if not l.lstrip().startswith("languagesystem")]
    tamil = sorted(n for n in (available or ()) if "-tamil" in n)
    if available is None:
        tamil = sorted({r for rs in rules()[1:3] for i, o in rs for r in i + o})
    src = f"@TAMIL = [{' '.join(tamil)}];\n" + "\n".join(lines) + "\n"
    # without a glyph set the parser warns about every hyphenated name
    log = logging.getLogger("fontTools.feaLib.parser")
    level = log.level
    log.setLevel(logging.ERROR)
    try:
        doc = Parser(StringIO(src), glyphNames=()).parse()
    finally:
        log.setLevel(level)
    has = (lambda n: True) if available is None else available.__contains__
    live = {}  # id(LookupBlock) -> has rules

    def elem(x):  # filtered glyph / class, or None if nothing is left
        names = [n for n in _names(x) if has(n)]
        if not names:
            return None
        if isinstance(x, (str, ast.GlyphName)):
            return ast.GlyphName(names[0])
        return ast.GlyphClass(names)

    def seq(xs):
        out = [elem(x) for x in xs]
        return None if any(o is None for o in out) else out

    def context(st):
        for attr in ("prefix", "suffix"):
            v = seq(getattr(st, attr, []))
            if v is None:
                return False
            setattr(st, attr, v)
        return True

    def rule(st):
        """Prune one statement in place; return False to drop it."""
        if isinstance(st, (ast.IgnoreSubstStatement, ast.IgnorePosStatement)):
            chains = [tuple(seq(part) for part in c) for c in st.chainContexts]
            st.chainContexts = [c for c in chains if None not in c]
            return bool(st.chainContexts)
        if isinstance(st, (ast.ChainContextSubstStatement,
                           ast.ChainContextPosStatement)):
            st.glyphs = seq(st.glyphs)
            if st.glyphs is None or not context(st):
                return False
            chained = []
            for ls in st.lookups:
                ls = ls if isinstance(ls, list) else [ls] if ls else []
                chained.append([l for l in ls if live.get(id(l), True)] or None)
            st.lookups = chained
            return any(chained)
        if isinstance(st, ast.SingleSubstStatement):
            a, b = _names(st.glyphs[0]), _names(st.replacements[0])
            if len(b) == 1:
                b = b * len(a)
            pairs = [(x, y) for x, y in zip(a, b) if has(x) and has(y)]
            if not pairs or not context(st):
                return False
            for attr, col in (("glyphs", 0), ("replacements", 1)):
                names = [p[col] for p in pairs]
                setattr(st, attr, [ast.GlyphName(names[0]) if len(names) == 1
                                   else ast.GlyphClass(names)])
            return True
        if isinstance(st, ast.LigatureSubstStatement):
            st.glyphs = seq(st.glyphs)
            return (st.glyphs is not None and has(_names(st.replacement)[0])
                    and context(st))
        if isinstance(st, ast.MultipleSubstStatement):
            st.glyph, rep = elem(st.glyph), seq(st.replacement)
            if st.glyph is None or rep is None:
                return False
            st.replacement = rep
            return context(st)
        if isinstance(st, ast.AlternateSubstStatement):
            st.glyph, st.replacement = elem(st.glyph), elem(st.replacement)
            return (st.glyph is not None and st.replacement is not None
                    and context(st))
        if isinstance(st, ast.SinglePosStatement):
            st.pos = [(elem(g), v) for g, v in st.pos]
            return all(g is not None for g, _ in st.pos) and context(st)
        if isinstance(st, ast.PairPosStatement):
            st.glyphs1, st.glyphs2 = elem(st.glyphs1), elem(st.glyphs2)
            return st.glyphs1 is not None and st.glyphs2 is not None
        return True

    flags = (ast.Comment, ast.LookupFlagStatement, ast.ScriptStatement,
             ast.LanguageStatement, ast.SubtableStatement,
             ast.IgnoreSubstStatement, ast.IgnorePosStatement)

    def block(statements):
        kept = []
        for st in statements:
            if isinstance(st, ast.GlyphClassDefinition):
                continue  # expanded at the point of use
            if isinstance(st, ast.NestedBlock):
                continue  # featureNames: names are family-wide, set here
            if isinstance(st, ast.LookupBlock):
                st.statements = block(st.statements)
                live[id(st)] = any(not isinstance(s, flags) for s in st.statements)
                if not live[id(st)]:
                    continue
            elif isinstance(st, ast.FeatureBlock):
                st.statements = block(st.statements)
                if not any(not isinstance(s, flags) for s in st.statements):
                    continue
            elif isinstance(st, ast.LookupReferenceStatement):
                if not live.get(id(st.lookup), True):
                    continue
            elif not rule(st):
                continue
            kept.append(st)
        return kept

    doc.statements = block(doc.statements)
    marked, named = set(), set()
    for st in doc.statements:
        if not isinstance(st, ast.FeatureBlock):
            continue
        if st.name in ("kern", "dist") and st.name not in marked:
            # without this ufo2ft would drop kerning.plist for this feature
            st.statements.insert(0, ast.Comment("# Automatic Code"))
            marked.add(st.name)
        if st.name in FEATURE_NAMES and st.name not in named:
            names = ast.NestedBlock(st.name, "featureNames")
            names.statements = [ast.FeatureNameStatement(
                st.name, 3, 1, 0x409, FEATURE_NAMES[st.name])]
            st.statements.insert(0, names)
            named.add(st.name)
    return doc.asFea()


def rules():
    """Return (akhn, syllables, old_ligatures, modern) as lists of (in, out)."""
    akhn = [([g("ka"), g("pulli"), g("ssa")], ["ka_ssa-tamil"]),
            ([g("sa"), g("pulli"), g("ra"), g("iisign")], ["shri-tamil"]),
            ([g("sha"), g("pulli"), g("ra"), g("iisign")], ["shri-tamil"])]
    syll = [([g(c), g(s)], [f"{c}_{s}-tamil"])
            for c in CONSONANTS + ["ka_ssa"] for s in SUFFIXES]
    old, modern = [], []
    for c in OLD_AA:
        lig = f"{c}_aasign-tamil.old"
        old.append(([g(c), g("aasign")], [lig]))
        modern.append(([lig], [g(c), g("aasign")]))
    for c in OLD_AI:
        lig = f"{c}_aisign-tamil.old"
        old.append(([g("aisign"), g(c)], [lig]))
        modern.append(([lig], [g("aisign"), g(c)]))
    return akhn, syll, old, modern


FEATURE_NAMES = {"ss01": "Modern orthography", "ss02": "Facsimile",
                 "ss03": "No enlarged initials", "ss04": "Small credits cut",
                 "ss05": "Bold names cut", "ss06": "Pictures title cut"}


def _names_block(tag):
    return ["    featureNames {", f'        name "{FEATURE_NAMES[tag]}";', "    };"]


def make_fea(available=None, languagesystems=("DFLT", "taml", "tml2"),
             style_fea=None):
    """Shared features, then the optional per-style code `style_fea` (text of
    sources/features_<style>.fea), then ss01 and ss03. All rules that need a
    glyph not in `available` are removed. Lookup order is definition order, so
    ss01/ss03 (the "undo" features) must stay last."""
    def keep(rs):
        if available is None:
            return rs
        return [r for r in rs if all(n in available for n in r[0] + r[1])]

    akhn, syll, old, modern = rules()
    # ss01 also undoes suffixed alternates of the old ligatures
    for alt in sorted(available or ()):
        for lig, parts in list(modern):
            if alt.startswith(lig[0] + "."):
                modern.append(([alt], parts))
    akhn, syll, old = map(keep, (akhn, syll, old))
    modern = keep(modern)
    initials = [([n], [n.split(".init")[0]]) for n in sorted(available or ())
                if ".init" in n]
    initials = keep(initials)

    header = [f"languagesystem {s} dflt;" for s in languagesystems]
    out = []

    def lookup(name, rs):
        if not rs:
            return False
        out.append(f"\nlookup {name} {{")
        out.extend(f"    sub {' '.join(i)} by {' '.join(o)};" for i, o in rs)
        out.append(f"}} {name};")
        return True

    def feature(tag, names, head=()):
        if not names:
            return
        out.append(f"\nfeature {tag} {{")
        out.extend(head)
        out.extend(f"    lookup {n};" for n in names)
        out.append(f"}} {tag};")

    has_akhn = lookup("tamil_akhand", akhn)
    has_syll = lookup("tamil_syllables", syll)
    has_old = lookup("tamil_old_orthography", old)
    feature("akhn", ["tamil_akhand"] if has_akhn else [])
    feature("psts", [n for n, ok in (("tamil_syllables", has_syll),
                                     ("tamil_old_orthography", has_old)) if ok])

    if style_fea:
        out.append("\n# ---- per-style features ----")
        out.append(prune_fea(style_fea, available))
        out.append("# ---- end of per-style features ----")

    has_modern = lookup("tamil_modern_orthography", modern)
    feature("ss01", ["tamil_modern_orthography"] if has_modern else [],
            _names_block("ss01"))
    has_initials = lookup("tamil_no_initials", initials)
    # the style file may already have opened ss03 and named it
    named = any(line.startswith("feature ss03 ") for chunk in out
                for line in chunk.splitlines())
    feature("ss03", ["tamil_no_initials"] if has_initials else [],
            () if named else _names_block("ss03"))
    return "\n".join(["# GENERATED by tools/features.py -- do not edit by hand.",
                      "", *header, *out]) + "\n"


if __name__ == "__main__":
    path = ROOT / "sources" / "features.fea"
    path.write_text(make_fea(), encoding="utf-8")
    print(f"wrote {path}")
