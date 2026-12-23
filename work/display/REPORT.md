# Sathiyam Display report

Phase 2 (complete character set) is at the end. After phase 1 the line 2 lettering became its own style (Poster); everything about line 2 below is history, and `check.py` / `make_ufo.py` belong to phase 1 only. **Do not run `make_ufo.py`: it would overwrite the finished UFO.**

All numbers are font units (UPM 1000, 600 = head line) unless marked px. "Line 1" = `இது சத்தியம்` (img 01),
"line 2" = `யாருக்காக அழுதான்?` (img 05 only).

## Method and scale
- Ink field: LDA colour projection, local ink/background normalisation. Edge blur measured from straight vertical edges:
  Gaussian sigma 2.17 px (img 01), 0.80 px (line 2), 0.87 px (line 1 as it appears in img 05).
  Img 01 is 2.29x the size of the same line in img 05 but about 2.5x as blurred, so it carries about the same real detail.
- Outlines: node structure chosen by eye (`spec.py`), then positions/handles solved by least squares so that outline * blur
  reproduces the ink field (`refine.py`). Corners are therefore de-blurred: they stand up to ~4 px (img 01) outside the
  50 % contour. That sharpness is inferred, not directly visible.
- Line 1: baseline y=150.0 px (bowl bottoms of ச/தி; the concave ய underside is about 2 px higher), head line y=61.2 px (left end of
  the heads of ச த் தி, stem tops of ய ம்). 1 px = 6.76 units. Heads slope up to the right, so there is no truly flat head top.
- Line 2: baseline y=313.0 px (img 05), = bowl bottoms of க; head y=283.2 px = flat middle of the head of க. 1 px = 20.1 units.
- Rebuild: `python refine.py && python make_ufo.py`, then `tools/build.py display`; `check.py`, `measure.py`, `measure_shared.py` score it.

## Are the two lines the same lettering style? Only partly
| | line 1 (hi-res) | line 2 (low-res) |
|---|---|---|
| Printed size (head height) | 38.8 px in img 05 | 29.8 px in img 05 |
| pulli | solid triangle | open ring |
| thick vertical | 134-149 | 79-113 (ய up to 131 left stem, 173 where the diagonal merges) |
| thin vertical | 49-66 | 66-97 |
| contrast | about 2.5:1 | about 1.2:1 |
| head slope | whole head rises 5-10 deg | flat, with only the right end flaring up |
| ய left stem | hairline (66), slit before the foot | full weight (107), open V join |
| த tail | long, 1136 wide overall, to y=-222 | short, 679 wide overall, to y=-180 |

Best-fit distance between the shared letters: த line 2 vs த in த்: median 21, p95 92; ய vs ய: median 14-23, p95 58.
For line 2 one source px is 20 units, so the medians are about 1 px but the p95 differences (3-4.5 px) are real drawing differences.

## Shared parts inside line 1
Not identical; hand drawn each time. த in த் vs தி: median 12, p95 46 (1.8 / 6.9 px); vs upper part of து: median 14, p95 43.
Triangles of த் and ம்: median 7, p95 19. Rings of க் and ன்: median 6, p95 17. Body of க் vs க: median 11, p95 27.
Each is therefore kept as its own trace.

## Style sheet
- Verticals, line 1: main stems 134-149 at mid height, flaring to about 220-255 at the top. Connector stem of த/ச 49-55. i-sign stem 57.
  ம right bowl 66-84. ச/த bowl left side 80-96. Line 2: stems 79-113, counters' left walls 95-129.
- Horizontals, line 1: ச mid bar 86-108; த crossbar 55-68; ய bottom bar about 80; ம bottom bar 64. Line 2: 72-108.
- Head-stroke thickness, line 1: 91-100 (134 where the stem joins). Line 2: 81-126, thickest at the flared right end.
- Diagonals: த tail 70-110 vertical thickness thinning at the turn (57-70) and opening to 99-120 at the end.
- Head overshoot: right end of the head reaches y=646 (து), 700 (ச), 719 (த்) in line 1; 654-662 in line 2.
- Head slope, line 1: about 5-11 deg. Head right end cut: near vertical, leaning a few degrees right.
- Stem ends: concave flares with sharp points, both ends (ய ம, foot tips to y=-45). Line 2 the same, smaller.
- Corner radius: below what the scans resolve (under ~16 units); drawn as points.
- Bowls: ச/த bowl bottoms y -6 to 0; box counter about 105 x 115.
- Triangular pulli: 352-376 wide, 277-284 high, base y=682-731 (base tilts 3-7 deg up to the right), apex y=959-969.
- Ring pulli (line 2): 270-278 x 266-275 outer, wall about 35-55, bottom y=652-657, top y=918-932.
- u-sign depth: து -162, ரு -206, ழு -378. தி i-sign top 804. இ top 850, bottom -50.
- aa-sign: 510 ink width, feet concave to y=-34. No consistent slant in the verticals (not fitted separately).
- Side bearings: typically 15-45; negative where heads or tails overhang (ச -23/-15, aa-sign right -38, த் left body edge -15). Word space 238.
  For த், தி, தா the bearing is measured from the body, not from the tail.

## Glyphs
| glyph | source | confidence |
|---|---|---|
| i, ta_usign, ca, ta_pulli, ta_isign, ya, ma_pulli | img 01 | high |
| ma, pulli (triangle) | subsets of ma_pulli | high |
| ya-tamil.alt | img 05 line 2 | low (small source) |
| ka (consensus of 2), aasign (consensus of 3) | img 05 line 2 | low |
| ta, ra_usign, ka_pulli, a, llla_usign, nnna_pulli, question | img 05 line 2 | low |
| nnna | subset of nnna_pulli | low |
| space | both lines | measured |
| **ra, llla, isign, usign** | **EMPTY STUBS** (`org.sathiyam.stub`, red mark, zero width) so that ரு ழு தி து shape. Must be drawn in phase 2; until then these characters print nothing alone. | none |

## Alternate: one, with its context
`ya-tamil.alt` = ய as drawn in line 2. Only context in the ad: ய directly before ா in `யாருக்காக`. Default ய is the line 1 form.
Effect on line 2 (full box): p95 1.03 -> 0.56 px, IoU 0.887 -> 0.925, max 4.16 -> 2.46 px. Requested rule (applied after
syllable ligatures): `sub ya-tamil' aasign-tamil by ya-tamil.alt;`. Trade-off: every யா then takes the heavier line 2 shape.
`ta-tamil.alt` and `pulli-tamil.alt` were removed: no text in the ad reaches them (shapes remain inside ta_pulli and ka_pulli).

## Metrics
| line | font | IoU | mean px | p95 px | max px | components, holes | result |
|---|---|---|---|---|---|---|---|
| 01 | shipped | 0.963 | 0.28 | 0.75 | 4.07 | 9/9, 16/16 | pass |
| 01 lettering as printed in img 05 (never fitted) | shipped | 0.955 | 0.15 | 0.35 | 1.60 | - | pass |
| 05-yaar, lines.json box | shipped | 0.888 | 0.29 | 1.03 | 10.43 | 18/17, 23/23 | fail |
| 05-yaar, box 175,254,652,333 + erase 175,254,560,265 | shipped | 0.887 | 0.28 | 1.03 | 4.16 | 16/16, 23/23 | fail (0.03 over) |
| same | test font with ya-tamil.alt | 0.925 | 0.19 | 0.56 | 2.46 | 16/16, 23/23 | pass |

The 10.43 px maximum is a speck of the line above at (288-292, 263), and that box also cuts the top off `?`: lines.json should use the box and erase above.
The remaining line 2 error is mostly hand variation: the three ா differ by up to 0.9 px vertically, the two க by 0.6 px; one shape cannot match all.

## Uncertain or unverified
- Corner sharpness everywhere (see Method); the 4.07 px maximum on line 1 comes from those corners.
- Thin joints in அ (loop to stem) and ழு (hook to stem) are 2-4 px in the scan; their nodes were pinned by hand to keep the ink joined.
- Small counters in இ, the slit in ய, the hook openings of து: end shapes are at the blur limit.
- `?` dot: drawn as a diamond with a small diamond hole. The hole is real in the scan; its shape is not resolved.
- Splits of each gap into left/right bearings are a least-squares choice; only the sums are measured. ya-tamil + aasign spacing is not measured with the default ய.
- Kerning holds two 1-unit pairs only (aasign+ka, aasign+nnna_pulli).
- Side bearing of standalone pulli (28/28) and position of mark for composition are not measured.


# Phase 2: complete character set in the line 1 model

231 of 231 glyphset glyphs plus two facsimile alternates.
- Traced, byte-identical to phase 1 (`draw/phase1.ufo`) and used by default: i, ta_usign, ca, ya, ma_pulli, ma, pulli, space.
- Traced, moved to alternates (`<outline>` byte-identical, traced widths): `ta_pulli-tamil.h1`, `ta_isign-tamil.h1`. `ss02` (`sources/features_display.fea`) selects them.
  Evidence for moving only these two: their tails run 393 and 253 units left of their origins, under the neighbour. The other traces stay within
  28 units of their own advance on each side, and their widths already are the title spacing, so `ss02` needs no `pos` rules.
- Default த் தி now use the short tail of த, with the traced triangle and traced i-sign arc. Everything else is drawn; nothing from line 2 remains.

Rebuild: `cd work/display/draw && python assemble.py && python hygiene.py && python weight.py`, then `python tools/build.py display`, then `python proofs.py`.

## Weight (`draw/weight.py`)
Skeleton x distance transform, all glyphs at 0.25 px/unit, junctions and stroke ends excluded. Thin = 40-95 units, thick = 115-190.
| set | thin median | thick median | share thin | percentiles 10/25/50/75/90 |
|---|---|---|---|---|
| 7 traced glyphs | 76 | 128 | 0.71 | 60 71 90 115 132 |
| drawn Tamil | 75 (-1 %) | 132 (+3 %) | 0.76 | 60 70 84 108 132 |
| Latin, digits, punctuation | 75 (-1 %) | 132 (+3 %) | 0.70 | 62 72 92 111 132 |
Per traced glyph the thick median runs from 120 (i) to 151 (ya), so the traces themselves vary more than the drawn set differs from them.

## Spacing
Bearings follow line 1 (round/stem side 26-32, head end 8, after the i-sign 46), measured on ink above y=30 so descenders may pass below the neighbour.
Kerning: 141 pairs, only where ink would come closer than 20 units; maximum 80, median 20. The 80s are ஙூ பூ யூ வூ (under-loop to the right) before ந ற tails.

| glyph | built from |
|---|---|
| ka-tamil | ca core (loop, box, stem, head) + bowl of ta closed to the baseline |
| ta-tamil | ca core + bowl of ta, tail shortened |
| na-tamil | head of ca, stems of ma, bowl and tail of ta |
| nga-tamil | head of ca, stems and bar of ya, bowl of ta |
| pa-tamil | left stem of ma, middle/right stems and bar of ya |
| tta-tamil | left stem and bar of ma/ya |
| ra-tamil | head of ca, thin leg of ta box, stem of ya, tail end of ta |
| la-tamil | ring of i, bowls of ta/ma |
| va-tamil | ring of i, bar and stem of ya |
| llla-tamil | ma traced + under-loop of thu |
| lla-tamil | ring of i, head of ca, stem of ma |
| rra-tamil | bowl of ma, stems of ya, tail of ta |
| nnna-tamil | ring of i, oval of ma bowl, head of ca, stem of ma |
| nna-tamil | as nnna with a second oval |
| nya-tamil | ring of i, head of ca, stem of ma, bowl of ta, left hook |
| ja-tamil | ring and spiral of i, bowls of ma, under-sweep of thu |
| sha-tamil | left bowl of ya, stems of ya, head of ca |
| ssa-tamil | ring of i, bar and stem of ya, i-sign loop |
| sa-tamil | ring of i, stem of ma, bowls of ta/ma |
| ha-tamil | va + arches of rra, tail of ta |
| ka_ssa-tamil | ca core joined to ssa |
| ka_pulli-tamil | ka + traced triangle |
| ka_isign-tamil | ka + traced i-sign arc of ti |
| ka_iisign-tamil | ka + i-sign arc closed into a ring |
| nga_pulli-tamil | nga + traced triangle |
| nga_isign-tamil | nga + traced i-sign arc of ti |
| nga_iisign-tamil | nga + i-sign arc closed into a ring |
| ca_pulli-tamil | ca + traced triangle |
| ca_isign-tamil | ca + traced i-sign arc of ti |
| ca_iisign-tamil | ca + i-sign arc closed into a ring |
| nya_pulli-tamil | nya + traced triangle |
| nya_isign-tamil | nya + traced i-sign arc of ti |
| nya_iisign-tamil | nya + i-sign arc closed into a ring |
| nna_pulli-tamil | nna + traced triangle |
| nna_isign-tamil | nna + traced i-sign arc of ti |
| nna_iisign-tamil | nna + i-sign arc closed into a ring |
| ta_iisign-tamil | ta + i-sign arc closed into a ring |
| na_pulli-tamil | na + traced triangle |
| na_isign-tamil | na + traced i-sign arc of ti |
| na_iisign-tamil | na + i-sign arc closed into a ring |
| pa_pulli-tamil | pa + traced triangle |
| pa_isign-tamil | pa + traced i-sign arc of ti |
| pa_iisign-tamil | pa + i-sign arc closed into a ring |
| ma_isign-tamil | ma + traced i-sign arc of ti |
| ma_iisign-tamil | ma + i-sign arc closed into a ring |
| ya_pulli-tamil | ya + traced triangle |
| ya_isign-tamil | ya + traced i-sign arc of ti |
| ya_iisign-tamil | ya + i-sign arc closed into a ring |
| ra_pulli-tamil | ra + traced triangle |
| ra_isign-tamil | ra + traced i-sign arc of ti |
| ra_iisign-tamil | ra + i-sign arc closed into a ring |
| la_pulli-tamil | la + traced triangle |
| la_isign-tamil | la + traced i-sign arc of ti |
| la_iisign-tamil | la + i-sign arc closed into a ring |
| va_pulli-tamil | va + traced triangle |
| va_isign-tamil | va + traced i-sign arc of ti |
| va_iisign-tamil | va + i-sign arc closed into a ring |
| llla_pulli-tamil | llla + traced triangle |
| llla_isign-tamil | llla + traced i-sign arc of ti |
| llla_iisign-tamil | llla + i-sign arc closed into a ring |
| lla_pulli-tamil | lla + traced triangle |
| lla_isign-tamil | lla + traced i-sign arc of ti |
| lla_iisign-tamil | lla + i-sign arc closed into a ring |
| rra_pulli-tamil | rra + traced triangle |
| rra_isign-tamil | rra + traced i-sign arc of ti |
| rra_iisign-tamil | rra + i-sign arc closed into a ring |
| nnna_pulli-tamil | nnna + traced triangle |
| nnna_isign-tamil | nnna + traced i-sign arc of ti |
| nnna_iisign-tamil | nnna + i-sign arc closed into a ring |
| ja_pulli-tamil | ja + traced triangle |
| ja_isign-tamil | ja + traced i-sign arc of ti |
| ja_iisign-tamil | ja + i-sign arc closed into a ring |
| sha_pulli-tamil | sha + traced triangle |
| sha_isign-tamil | sha + traced i-sign arc of ti |
| sha_iisign-tamil | sha + i-sign arc closed into a ring |
| ssa_pulli-tamil | ssa + traced triangle |
| ssa_isign-tamil | ssa + traced i-sign arc of ti |
| ssa_iisign-tamil | ssa + i-sign arc closed into a ring |
| sa_pulli-tamil | sa + traced triangle |
| sa_isign-tamil | sa + traced i-sign arc of ti |
| sa_iisign-tamil | sa + i-sign arc closed into a ring |
| ha_pulli-tamil | ha + traced triangle |
| ha_isign-tamil | ha + traced i-sign arc of ti |
| ha_iisign-tamil | ha + i-sign arc closed into a ring |
| ka_ssa_pulli-tamil | ka_ssa + traced triangle |
| ka_ssa_isign-tamil | ka_ssa + traced i-sign arc of ti |
| ka_ssa_iisign-tamil | ka_ssa + i-sign arc closed into a ring |
| tta_pulli-tamil | tta + triangle |
| tta_isign-tamil | tta + loop and diagonal |
| tta_iisign-tamil | tta + ringed curl |
| ka_usign-tamil | ca core + ta bowl + left hook |
| ka_uusign-tamil | ca core + curl and bar |
| nga_usign-tamil | nga + right stem carried below the line |
| nga_uusign-tamil | nga + under-curl |
| pa_usign-tamil | pa + right stem carried below the line |
| pa_uusign-tamil | pa + under-curl |
| ya_usign-tamil | ya + right stem carried below the line |
| ya_uusign-tamil | ya + under-curl |
| va_usign-tamil | va + right stem carried below the line |
| va_uusign-tamil | va + under-curl |
| ca_usign-tamil | ca traced + short stem |
| ca_uusign-tamil | ca + second stem and bowl + left hook |
| ta_pulli-tamil | short-tailed ta + traced triangle |
| ta_isign-tamil | short-tailed ta + traced arc |
| ta_uusign-tamil | ca core + under-loop of thu + aa-sign |
| na_usign-tamil | na + under-loop and stem of thu |
| na_uusign-tamil | na + under-loop + aa-sign |
| nya_usign-tamil | nya + under-loop and stem of thu |
| nya_uusign-tamil | nya + under-loop + aa-sign |
| la_usign-tamil | la + under-loop and stem of thu |
| la_uusign-tamil | la + under-loop + aa-sign |
| rra_usign-tamil | rra + under-loop and stem of thu |
| rra_uusign-tamil | rra + under-loop + aa-sign |
| nnna_usign-tamil | nnna + under-loop and stem of thu |
| nnna_uusign-tamil | nnna + under-loop + aa-sign |
| nna_usign-tamil | nna + under-loop and stem of thu |
| nna_uusign-tamil | nna + under-loop + aa-sign |
| ma_usign-tamil | ma traced + left hook |
| ma_uusign-tamil | ma traced + ringed left hook |
| ra_usign-tamil | ra + ta bowl + left hook |
| ra_uusign-tamil | ra + ta bowl + ringed left hook |
| llla_usign-tamil | llla + left hook |
| llla_uusign-tamil | llla + ringed left hook |
| lla_usign-tamil | lla + ta bowl + left hook |
| lla_uusign-tamil | lla + ta bowl + ringed left hook |
| tta_usign-tamil | stem of ya + enclosing curve (top arc of i) |
| tta_uusign-tamil | as tu, ending in a ring |
| ja_usign-tamil | ja + hooked u-sign |
| ja_uusign-tamil | ja + hooked uu-sign |
| sha_usign-tamil | sha + hooked u-sign |
| sha_uusign-tamil | sha + hooked uu-sign |
| ssa_usign-tamil | ssa + hooked u-sign |
| ssa_uusign-tamil | ssa + hooked uu-sign |
| sa_usign-tamil | sa + hooked u-sign |
| sa_uusign-tamil | sa + hooked uu-sign |
| ha_usign-tamil | ha + hooked u-sign |
| ha_uusign-tamil | ha + hooked uu-sign |
| ka_ssa_usign-tamil | ka_ssa + hooked u-sign |
| ka_ssa_uusign-tamil | ka_ssa + hooked uu-sign |
| a-tamil | spiral of i, bowl of ca, stem of ya |
| aa-tamil | a + curled foot |
| ii-tamil | head of ca, stems of ma, two dots |
| u-tamil | ring of i, bar of ya |
| uu-tamil | u + lla on the bar |
| e-tamil | ring of i, head of ca, stem of ma |
| ee-tamil | e with the tail of ra |
| ai-tamil | spirals of i, bowls of ma |
| o-tamil | spirals of i, foot of thu |
| oo-tamil | o with a ringed foot |
| au-tamil | o + lla |
| aytham-tamil | three ring bowls of i |
| aasign-tamil | head of ca, thin leg, stem of ma |
| isign-tamil | traced arc of ti |
| iisign-tamil | arc of ti closed into a ring |
| usign-tamil | hooked u-sign |
| uusign-tamil | hooked uu-sign |
| esign-tamil | bowls and top arc of i, stem of ma |
| eesign-tamil | bowls and top arc of i |
| aisign-tamil | as nnna, open right bowl |
| aulengthmark-tamil | lla |
| anusvara-tamil | small ring at pulli height |
| nna_aasign-tamil.old | nna + hooked under-sweep |
| nnna_aasign-tamil.old | nnna + hooked under-sweep |
| rra_aasign-tamil.old | rra + hooked under-sweep |
| nna_aisign-tamil.old | double-loop trunk (spirals of i) + nna |
| la_aisign-tamil.old | double-loop trunk (spirals of i) + la |
| lla_aisign-tamil.old | double-loop trunk (spirals of i) + lla |
| nnna_aisign-tamil.old | double-loop trunk (spirals of i) + nnna |
| shri-tamil | bar of pa, arches of rra, ra, ii-sign |
| zero-tamil | bowls of ma/ca |
| one-tamil | ka |
| two-tamil | bar and bowl of u |
| three-tamil | nga with an open bar |
| four-tamil | ca core + short stem of ya |
| five-tamil | ra + enclosing arc of i |
| six-tamil | ca core, bar, two short legs |
| seven-tamil | e |
| eight-tamil | a |
| nine-tamil | ka + curl |
| ten-tamil | left bowl and stem of ya, top arc of i |
| hundred-tamil | arch of rra, head, legs |
| thousand-tamil | ca core, second stem, tail of ta |
| day-tamil | va without its stem |
| month-tamil | ma + raised curl |
| year-tamil | va in the enclosing arc of i, ending as la |
| debit-tamil | pa + under-loop and stem of thu |
| credit-tamil | e + curl and bar of kuu |
| asabove-tamil | large arc of i joined to ssa |
| rupee-tamil | ru + raised curl |
| number-tamil | na + raised curl |
| om-tamil | o with a small m inside a wide foot |
| osign-tamil | e-sign + aa-sign |
| oosign-tamil | ee-sign + aa-sign |
| ausign-tamil | e-sign + lla |
| zero | bowl of ma |
| one | stem of ya |
| two | bar of ya, bowl of ma |
| three | bowls of ma |
| four | stem of ya, head cut of ta |
| five | head of ta, bowl of ma |
| six | bowl of ma |
| seven | head of ta, tapered stem |
| eight | bowls of ma |
| nine | six turned |
| period | diamond nib mark |
| comma | diamond nib mark + tail |
| colon | diamond nib marks |
| semicolon | diamond nib marks |
| exclam | tapered stem + diamond |
| question | bowl of ma + diamond |
| quotesingle | tapered stem |
| quotedbl | tapered stem |
| parenleft | bowl of ma |
| parenright | bowl of ma |
| hyphen | head stroke of ta |
| slash | diagonal |
| uni0964 | stem of ya |
| uni0965 | stems of ya |
| uni20B9 | head and bar of ca, bowl of ma |
| uni25CC | diamond nib marks |
| .notdef | box |
