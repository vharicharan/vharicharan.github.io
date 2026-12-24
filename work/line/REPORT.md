# Sathiyam Line: trace report, construction sheet and full glyph set

Source: `sources/img/04_header.png`. All font units (u) at UPM 1000. **1 source px = 18.15 u.**
ப ink is 600 u = 33.06 px high. Everything below is measured unless marked (chosen) or (derived).

## 1. Method
`spec.py` (centre-line topology of each of the 26 glyph instances) -> `fit.py` (least-squares fit of
strokes, corner radii, width and ink level, rendered through a blur model, directly to the luma of the scan;
no thresholding) -> `glyphs.py` / `build_ufo.py` (average, snap, stroke, union, space, write UFO) ->
`check.py` (compile with `line_features.fea`, score with `tools/compare.py`). `width.py` is the direct width test.
Fit residual is 4-9 % rms of the ink level per glyph (mostly JPEG/halftone texture), so the parametric
"centre line + constant width" description matches the scan within noise except where section 6 says otherwise.
Blur: Gaussian sigma about 1.75 px plus mild sharpening halo. Corner rounding below ~2 px cannot be seen.

## 2. The lettering is hand-drawn, not typeset
- 8 drawings of the க body: coordinate sd **0.73 px (13 u)**, max 2.5 px, after removing position. Bowl width 32.2-36.7 px.
- Baseline bounce per letter: about +/-1.2 px. Two ப bodies differ by 2.3 px in height on the line.
- Hand spacing: the same pair க+ள் has a gap of 184 u in எங்கள் and 77 u in கைகள்.
- Both lines are the same size: fitted scale 0.05507 and 0.05509 px/u; க bowl 34.0 vs 34.8 px (within noise). Line tilt < 0.1 deg.
- **Every word starts with an enlarged letter** (ர, பெ's ெ, எ, கா's க): about 1.6x tall and heavier.

## 3. Stroke
| | deconvolved (blur-model) | at local bg/ink midpoint (thr 0.5) | thr 0.4 / 0.6 | used in UFO |
|---|---|---|---|---|
| regular letters | 4.25 px (77 u), sd 0.37 between glyphs | 5.2 px (94 u) | 5.85 / 4.6 px | **91 u** (default) |
| enlarged initials | 5.27 px (96 u) | 6.1 px (111 u) | 6.75 / 5.5 px | **107 u** |

Width is NOT threshold-stable: +/-0.6 px for thr 0.4-0.6, because strokes are only ~2.5 blur-sigmas wide. The
value used follows the contract's definition (midpoint between background and image ink colour); physical ink
may be up to ~15 % thinner. Vertical and horizontal strokes are equal within 0.1 px. ப is ~0.7 px heavier than
the other regular letters in both instances; reproduced only in the as-lettered glyphs.
- Caps: butt. Bar ends cut vertically, stem ends horizontally, slanted ends square to the stroke.
- Joins: mitre where straight strokes meet (ப feet, ர/க/ா top left); circular arcs elsewhere.
- **Vertical stems are vertical (mean 0.0-0.1 deg median). Horizontal bars rise to the right by 2.2 deg (mean of 63 segments,
  sd ~2, both lines).** Construction rule: slope 0.0384 (dy = 0.0384 dx).
- Segments are snapped to those two directions unless that moves an end more than 0.65 px; such segments stay as measured.

## 4. Corner radii (centre line; outer = r+w/2, inner = r-w/2, sharp when under 18 u)
- க bowl, mean of 8: TL 78, BL 78, BR 42, TR 58 u (sd 23 u). Use **~75 u** as the standard bowl radius, ~45 u for tight corners.
- u-sign lower corners: 90-160 u, typically ~100. i-sign top corners ~90-130 u. Initials: large corners ~110-130 u, small bowls ~75 u.

## 5. Modules (ink sizes)
| item | value |
|---|---|
| ப | 496 wide, 600 high, stem centres ~405 apart, counter ~314 |
| க | 715 wide; bowl centre-line box ~624 x ~292; head bar starts ~170 u from the left, left short stem and centre stem carry it; centre stem runs the full height |
| ம | 655 wide; left stem free, arch centre lines ~325 apart |
| enlarged initials | top of ink 955-963, same baseline |
| head bar overhang right of last stem | 200-275 u from stem centre (ா, ள, ரு); க 210-240 u |
| pulli | **solid rectangle 258 x 165 u** (14.2 x 9.1 px; mean of 7, sd ~0.5 px); drawn once and reused. Bottom at ~617-665, i.e. a ~50 u gap above the bar. Centred on the க centre stem; on ள் over stem 1; on ப் centred in the U; on ங் right of the middle stem |
| i-sign | rounded arch leaving the head bar, top at 770-790, right leg down to baseline; leg spacing ~365 u (சி ~355) |
| u-sign | ரு, ளு: a short bar from the last stem, down the right side, across at y centre about -100 to -150, up the left with a short hook ending mid-height. கு: the bowl's right side continues down and around, hook reaches near the head |
| descender | கு -144, ரு -176, ளு -201; ர leg -258 (slanted 15-16 deg) |
| ா | 578 wide; two stems ~270 apart, bar overhangs right |
| ெ (initial) | 765 wide, 6-shaped loop at left (bowl to ~490 high) + arch + free right stem |
| ை | 861 wide; closed rounded box, two inner stems, short loop bar at left; first inner stem narrows to a hairline at the top |
| free stem feet | overshoot the baseline by 15-38 u |
| side bearings | 45-97 u, typically 56/56; median ink gap ~110 u |
| word space | advance 571 u. Measured ink gaps 630 and 778 u, absorbed by kerning |

## 6. Real departures from monoline
ை first inner stem (tapered, heavy foot); ண middle stem doubled (~1.4x) with curved shoulders on stems 1 and 2;
ள் bar dips at the first stem; ம right leg cuts in diagonally with a small spur below the base; `!` tapers downward.
Left out of the default glyphs as probable ink blots of ~1 px (kept in .hN): bulge at foot of எ stem, swollen stem feet, small ticks at the tops of ப (in பெ), left foot of ம.

## 7. Phase 2: build and files
`build_all.py` writes `sources/Sathiyam-Line.ufo` (425 glyphs) and `sources/features_line.fea`. Order of use:
`fit.py use` -> `fit2.py` -> `build_all.py` -> `tools/build.py line` -> `proofs.py`.
`letters.py` holds every regular glyph as centre-lines; `full.py` adds the enlarged forms; `facs.py` makes the as-lettered outlines;
**`modules.json` lists, per glyph, which traced modules it reuses.**

Features: `calt` enlarges the first glyph of every Tamil word (on by default, `ss03` reverts); `ss02` = the 26 as-lettered glyphs plus their hand
spacing (`pos` rules). `kerning.plist` holds only automatic collision fixes (420 pairs, max 148 u). Default side bearings 59/59 u from the median measured gap.

## 8. As-lettered (.hN) glyphs: rounding decided by measurement
Each stroke of each of the 26 drawings has its own fitted width; visible ink blots are included (foot of எ, tops of ப, left foot of ம, feet of ா, left side of கா).
| outline | 04-1 IoU / p95 | 04-2 IoU / p95 |
|---|---|---|
| sharp corners | 0.819 / 1.25 | 0.842 / 1.06 |
| seen through the measured scan blur (rounded) | **0.916 / 0.71** | **0.921 / 0.71** |
Rounding by the blur-consistent radius improves both lines, so it is used. The outline comes from the fitted stroke model, not from scan pixels.
It reproduces the SCAN: part of the rounding is blur, so the original artwork was probably sharper. Default glyphs keep sharp corners.
The gap under the pulli of ங் was opened by 0.6 px by hand to keep it separate, as in the scan.

## 9. Default glyphs that differ on purpose from their trace (the trace survives as .hN)
ம: foot spur dropped. ண, ணி: doubled middle stem made single. ை: wedge stem made a normal stem.
All were seen in one drawing only. The dip in the head bar of ள் is in both drawings, so ள and ள் keep it by default.
ண now has its real last stem: in ணி the stem carrying the i-sign IS ண's right stem (phase 1 had this wrong).

## 10. Enlargement rule (.init), from the four traced initials
Measured: க width x1.56, height x1.6, bowl height x1.63; stroke 107 vs 91 (x1.18). ர எ ெ exist only enlarged.
- Width x1.56 and corner radii x1.5.
- Height above the baseline x1.645: head bar centre 547 -> 881, all four tops at 955-963. They sit on the same baseline and do not hang.
- Below the baseline x1.35 (chosen; the only evidence is ர's leg, whose regular size is itself derived).
- Above the head bar (pulli, i, ii) x1.1 (chosen, to limit line height).
- An overhanging head bar covers the next letter: next ink starts 185 u after the last stem (measured 178 and 201).
Applied to 168 glyphs: vowels, ஃ, consonants with pulli/i/ii/u/uu, ஸ்ரீ, old ligatures, ெ ே ை. Regular ர எ ெ = traced initials / 1.56.

## 11. Metrics (tools/compare.py)
| mode | line | IoU | mean | p95 | max | holes s/f | parts s/f | result |
|---|---|---|---|---|---|---|---|---|
| ss02 | 04-1 | 0.916 | 0.24 | 0.71 | 1.77 | 19/19 | 16/16 | PASS |
| ss02 | 04-2 | 0.921 | 0.25 | 0.71 | 1.50 | 26/26 | 18/18 | PASS |
| default | 04-1 | 0.728 | - | 2.00 | - | - | - | fail (expected: averaged letters, even spacing) |
| default | 04-2 | 0.577 | - | 3.47 | - | - | - | fail (expected) |
Coverage 231/231 non-empty; `coverage_test.py line` 744/744. No overlaps, non-integer points or points closer than 6 u.

## 12. Least certain
- Shape choices with no evidence in the ad: இ (crossing under-loops), ஐ, ஒ ஓ ஔ, ஜ, ஞ, ஷ, ஹ, க்ஷ, ஸ்ரீ, all uu forms.
- Tamil symbols ௳-௺ and ௐ are simplified, with inner parts at stroke 60. Structure checked only against Noto Sans Tamil.
- Old ligatures: ணா and னா follow the ad's notch-and-sweep; றா is by analogy; ணை லை ளை னை follow the ad's "2"-shaped trunk, squared.
- ீ height, ே, regular ெ at x-height, and all digits and punctuation except `!` are design decisions.
- True ink width (section 3); below-baseline and above-bar enlargement factors.
- Not reviewed by a Tamil reader or type designer.

## 13. Revision round
- ே is a squared C: one left stem with an inward curl at the bottom and its mirror image at the top, both ending short of the stem (`EEW,EEH,EEG` in letters.py); .init takes its height and tilt from the traced ெ.init. Curls closed onto the stem, as on ெ, read as B or 8; the earlier head-loop form read like ு.
- Old forms compared with `sources/Sathiyam-Text.ufo` (`proofs/e_oldforms.png`): the trunk of ணை லை ளை னை is now a separate "2" joined at its foot;
  லை's right arm curls back to close its loop. ணா keeps the notch seen in the larger title trace (`.old.pictures`); Text's other ணா trace has none.
  றா, ணை and ளை have no trace to compare with.
- Kerning above 80 u occurs only (a) before ர's leg, which otherwise tucks 110 u under the previous letter, when that letter descends, and
  (b) after ீ whose eye overhangs the next letter, when that is a tall டு/டூ or an old ை trunk.
