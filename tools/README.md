# Sathiyam tools

Run from the repository root. See CONTRACT.md for naming and the accuracy rubric.

## Build
    python tools/build.py [display|poster|text|line|all] [--no-list] [--strict-coverage]
Writes fonts/Sathiyam-<Style>.ttf and .woff2 and prints glyphset coverage.
A missing UFO is skipped; rules that need missing glyphs are pruned. UFOs are
only read. A features.fea inside a UFO is ignored. `all` builds four styles.
`--strict-coverage` lists present-but-empty glyphs (except space, ZWNJ, ZWJ) and
exits 1 if there are any.

## Features and glyph list (generated)
    python tools/make_glyphset.py   # sources/glyphset.json
    python tools/features.py        # sources/features.fea
Edit the Python, not the outputs: build.py generates features from features.py.
`akhn`: ka_ssa, shri. `psts`: syllable glyphs, old-orthography ligatures (on by
default). `ss01` "Modern orthography": splits the old ligatures again.
Kerning comes from the UFO's kerning.plist.

## Family-wide features
| tag | meaning | default |
|---|---|---|
| `ss01` | Modern orthography (splits the joined old forms) | off |
| `ss02` | Facsimile: as-lettered per-instance alternates and hand spacing that reproduce the ad lines | off |
| `ss03` | No enlarged word-initial letters | off |

In the Line style the enlarged `.init` letters are on by default (`calt`).

## Per-style features: sources/features_<style>.fea
Optional, owned by that style's agent, compiled after the shared lookups.
- Use `calt`, `ss02`, `ss03`, `kern`, `dist` blocks. ss02/ss03 featureNames are
  added by the build (yours are replaced). No `languagesystem` or `include`.
- Rules needing a glyph the UFO lacks are removed, classes are expanded.
- `@TAMIL` is predefined: every Tamil glyph in the font, alternates included.
- `kern`/`dist` blocks add to kerning.plist; hand spacing for the ad lines
  belongs in `ss02` as `pos` rules, not in kerning.plist.
- `ss03` reverts every `X.init*` glyph to `X` automatically; nothing to write.
- `ss01` runs after your rules and also splits `<old ligature>.<suffix>` forms.
- Alternates are named `<glyphset name>.<suffix>` (.init, .hN, .small, .bold,
  .altN, .old ...).

## Shape
    python tools/shape.py FONT.ttf "தமிழ்" [--features ss01] [--positions] [--png out.png]

## Compare
    python tools/compare.py --all [--features ss01]
    python tools/compare.py --ids '03-*'          # or --line 03-2 for full JSON
    python tools/compare.py --font F.ttf --text T --image IMG --box x0,y0,x1,y1 \
        [--erase x0,y0,x1,y1] [--out prefix]
Outputs work/compare/<id>_overlay.png (4x; red = source only, green = font only,
grey = both), <id>_repro.png (crop size, estimated background and ink colours),
<id>.json and summary.json. `--font` overrides the font for every selected line.

tools/lines.json: `features` (ss02) is applied when scoring a line; `--all` and
`--line` also score without ss02 (second column, "default" in the JSON). `box` is in image pixels (x1, y1 exclusive); `erase` holds
rectangles of neighbouring lines that intrude into the box.

Reading the report
- All distances are in source pixels, between 4x masks.
- `pass` = p95 <= 1.0, no unmatched component either way, equal hole counts and
  no missing characters. It is a screen, not a substitute for looking at the
  overlay: a stroke fused to the wrong neighbour can still pass.
- A component is unmatched when under 30% of its area is covered by the other
  mask. Specks under 1 px^2 and holes under 0.5 px^2 are ignored.
- The source mask is an estimate (blur and JPEG noise), so hole and component
  counts from the scan can be wrong on small lettering, especially image 05.

## Full-coverage shaping test
    python tools/coverage_test.py [display|poster|text|line|all] [--font F.ttf]
Shapes every consonant (and க்ஷ) bare, with pulli and with each vowel sign,
plus vowels, ஃ, ஸ்ரீ, Tamil and ASCII digits and punctuation, in default and
ss01 modes, on fonts/*.ttf. Fails on .notdef, dotted circle or a glyph with no
outline (space excepted). Writes work/compare/coverage_<style>.json. It does not
judge whether the outlines are right.

## Tests
    python -m pytest -q work/infra_test
