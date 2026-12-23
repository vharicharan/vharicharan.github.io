# Sathiyam — Tamil font family: build contract

Family **Sathiyam**, four styles traced from a 1960s Tamil film advertisement:

| Style key | Font name          | Source lettering |
|-----------|--------------------|------------------|
| `display` | Sathiyam Display   | heavy high-contrast title `இது சத்தியம்` (img 01; also in img 05): sloping heads, wedge terminals, solid TRIANGLE pulli |
| `poster`  | Sathiyam Poster    | title `யாருக்காக அழுதான்?` (img 05 only, low-res): low contrast, flat flared heads, open RING pulli. Judge ruling after Phase 1: this is a different lettering design from Display and gets its own style. |
| `text`    | Sathiyam Text      | credits block (img 03), `சரவணா பிக்சர்ஸ்` (img 02), and in img 05: `சரவணா பிலிம்ஸ்`, `கதை: ரா.கி.ரங்கராஜன். டைரக்ஷன்: கே.சங்கர்`, `சென்னை-18` |
| `line`    | Sathiyam Line      | thin monoline header (img 04): `ரசிகப் பெருமக்களுக்கு` / `எங்கள் காணிக்கைகள்!` |

Source images: `sources/img/01..05`. Image 05 is the whole ad at low resolution; 01–04 are
higher-resolution crops of parts of it.

## Exact transcriptions (Unicode, modern encoding of pre-reform shapes)

- 01: `இது சத்தியம்`
- 02: `சரவணா பிக்சர்ஸ்`
- 03 line 1: `சிவாஜி கணேசன், சாவித்திரி,`
- 03 line 2: `எஸ்.வி. சுப்பையா, டி.எஸ். பாலையா,`
- 03 line 3: `அசோகன், ஜாவர் சீதாராமன்,`
- 03 line 4: `நாகேஷ், மனோரமா`
- 03 line 5: `கதை: ஜெயகாந்தன்`
- 03 line 6: `திரைக்கதை,வசனம்: டைரக்ஷன்:`
- 03 line 7: `ஸ்ரீதர்`
- 04 line 1: `ரசிகப் பெருமக்களுக்கு`
- 04 line 2: `எங்கள் காணிக்கைகள்!`
- 05 extra: `சரவணா பிலிம்ஸ்`, `யாருக்காக அழுதான்?`, `கதை: ரா.கி.ரங்கராஜன். டைரக்ஷன்: கே.சங்கர்`, `சென்னை-18`

The ad uses PRE-REFORM orthography: joined old forms of ணா றா னா, and of ணை லை ளை னை
(and therefore ணொ ணோ றொ றோ னொ னோ). These old forms are the DEFAULT in this font;
modern forms are selected by OpenType feature `ss01`.

## Family-wide feature convention

- `ss01` = Modern orthography.
- `ss02` = Facsimile: as-lettered per-instance alternates and hand spacing that reproduce the ad
  lines exactly. OFF by default. Ad lines are scored with `ss02` on (the default score is also shown).
- `ss04` / `ss05` / `ss06` = Text-style cuts: Small credits, Bold names, Pictures title.
- `ss03` = disable enlarged word-initial letters. In the Line style the enlarged `.init` forms are
  ON by default via `calt`.
- Style-specific rules go in `sources/features_<style>.fea` (owned by that style's agent), appended
  after the shared lookups; see `tools/README.md`.

## Coordinates and metrics

- UPM 1000, TrueType-flavoured output is built from UFO sources (cubic curves in UFO are fine;
  the build converts).
- Baseline y=0 is the bottom of the body of ப / க. The top of the head-stroke of ப is at
  **y=600** in every style (this fixes the scale per style). Everything else (ascender of the
  pulli, descender depth of கு/ழ, i-sign height, etc.) is measured, not assumed.
- hhea/OS2 ascender/descender are set per style from the measured extremes plus ~5% margin.

## Files

- `sources/Sathiyam-Display.ufo`, `sources/Sathiyam-Poster.ufo`, `sources/Sathiyam-Text.ufo`, `sources/Sathiyam-Line.ufo`
- `sources/features.fea` — shared by all four styles (owned by the infra agent; style agents do
  not edit it, they request changes in their report).
- `sources/glyphset.json` — the canonical list of glyph names (owned by the infra agent).
- `tools/` — shared scripts. `tools/build.py` builds `fonts/*.ttf`. `tools/compare.py` renders
  text with a built font and scores it against a region of a source image.
- `work/<style>/` — per-style scratch (crops, masks, overlays, notes). Each style agent writes
  only inside `work/<style>/`, its own UFO, and `work/<style>/REPORT.md`.

## Glyph naming (exact)

Base letters, suffix `-tamil`:

- Vowels: `a aa i ii u uu e ee ai o oo au` → e.g. `a-tamil`, `aa-tamil`.
- Consonants: `ka nga ca nya tta nna ta na pa ma ya ra la va llla lla rra nnna`
  and Grantha `ja sha ssa sa ha` → e.g. `ka-tamil`.
  (`nna`=ண, `na`=ந, `nnna`=ன, `la`=ல, `lla`=ள, `llla`=ழ, `ra`=ர, `rra`=ற, `sha`=ஶ, `ssa`=ஷ, `sa`=ஸ.)
- Signs: `aasign-tamil` (ா), `isign-tamil`, `iisign-tamil`, `usign-tamil`, `uusign-tamil`,
  `esign-tamil` (ெ), `eesign-tamil` (ே), `aisign-tamil` (ை), `aulengthmark-tamil` (ௗ),
  `pulli-tamil` (்), `anusvara-tamil`, `aytham-tamil` (ஃ).
- Digits `zero-tamil`…`nine-tamil`, plus `ten-tamil hundred-tamil thousand-tamil`, and the
  Tamil symbols as `day-tamil month-tamil year-tamil debit-tamil credit-tamil asabove-tamil
  rupee-tamil number-tamil om-tamil`.

Precomposed syllable glyphs (every style draws these as single glyphs so each can be exact):

- `<cons>_pulli-tamil` for every consonant (e.g. `ka_pulli-tamil`).
- `<cons>_isign-tamil`, `<cons>_iisign-tamil`, `<cons>_usign-tamil`, `<cons>_uusign-tamil`
  for every consonant.
- Old-orthography ligatures: `nna_aasign-tamil.old`, `rra_aasign-tamil.old`,
  `nnna_aasign-tamil.old`, `nna_aisign-tamil.old`, `la_aisign-tamil.old`,
  `lla_aisign-tamil.old`, `nnna_aisign-tamil.old`.
- Conjuncts: `ka_ssa-tamil` (க்ஷ) with its own `_pulli/_isign/_iisign/_usign/_uusign` forms,
  `shri-tamil` (ஸ்ரீ / ஶ்ரீ).
- Latin/common: `space`, basic ASCII punctuation and digits named by AGL
  (`period comma colon semicolon exclam question hyphen quotesingle quotedbl parenleft
  parenright slash zero…nine`), plus `.notdef`, `uni200C`, `uni200D`, `uni25CC`, `uni0964`,
  `uni0965`, `uni20B9`.

Spacing: each glyph's advance width and side bearings are set from the measured inter-glyph
gaps in the source lines; pair corrections that cannot be expressed as side bearings go into a
per-style kerning table (`kerning.plist` in the UFO), which the build compiles into GPOS `kern`.

## Accuracy standard (the judge's rubric)

For every source line, `tools/compare.py` renders the same text in the style's font on the
image's own background colour with the image's own ink colour, fits one similarity transform
(uniform scale + translation, optionally ≤1° rotation) for the WHOLE line, and reports per line:
IoU of ink masks, mean and 95th-percentile distance between ink boundaries in source pixels, and
an overlay image (source ink red, font ink green, overlap neutral). Target: 95th-percentile
boundary distance ≤ 1.0 source px for images 01–04 lines, with no missing/extra counters,
strokes or terminals. The whole-line fit means spacing errors count as errors.
