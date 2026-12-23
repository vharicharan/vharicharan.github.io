# Sathiyam Text report

Phase 2 (clean master) first; the phase 1 trace report follows as an appendix. Where they disagree, phase 2 is current.

Rebuild from work/text: `python3 build_ufo.py` (traces, about 10 min) -> `python3 assemble.py` (UFO, spacing, sources/features_text.fea) -> `python tools/build.py text --strict-coverage` -> `python3 draw/proofs.py`. Drawing models: `draw/letters.py` (cast letters), `draw/all.py` (everything else), `draw/kit.py` (stroke engine), `draw/master.py` (spacing and kerning).

## 1. Default design

Every default glyph is now drawn, not traced: a centre line through a few points (Hobby splines), expanded with the measured stroke (vertical 100, horizontal 105 units, v/h 0.95), round terminals, and softened by a 15 unit blur so joins fillet like brush ink. Shared parts are shared code: one bowl (`spiral`), one head stroke with the measured 3% rise, one pulli ring, one i-sign and one ii-sign per attachment type. Weight is reduced 5-14% only in dense letters (a, aa, i, ja, u, uu, ai, o, oo, au, om, pulli ring) and 20-44% in the miniature parts of uu, om, month, rupee, number.

Distance of the clean glyph from each cast-line scan instance (mean boundary distance in font units after translation; 16.3 u = 1 px), against how much the instances differ from each other:

```
aasign         clean->instances [9, 11, 8, 10, 7, 10, 9, 10, 9, 6, 15] mean 9.6u | inst-inst 12.5u
pa             clean->instances [17, 14] mean 15.7u | inst-inst 29.9u
ma             clean->instances [11, 9, 13] mean 11.3u | inst-inst 14.6u
ya             clean->instances [12, 10] mean 10.5u | inst-inst 12.3u
ra             clean->instances [14, 12] mean 12.8u | inst-inst 15.6u
na             clean->instances [13] mean 13.4u | inst-inst nanu
ca             clean->instances [14, 17, 13] mean 14.7u | inst-inst 14.8u
ka             clean->instances [13, 15, 10] mean 12.4u | inst-inst 14.7u
ta             clean->instances [11] mean 10.7u | inst-inst nanu
va             clean->instances [11, 20] mean 15.7u | inst-inst 21.5u
e              clean->instances [20, 15] mean 17.8u | inst-inst 16.1u
la_isign       clean->instances [35] mean 34.8u | inst-inst nanu
nnna_pulli     clean->instances [24, 20, 17] mean 20.2u | inst-inst 21.3u
nna            clean->instances [18] mean 17.7u | inst-inst nanu
sa_pulli       clean->instances [14, 15] mean 14.3u | inst-inst 15.8u
ssa_pulli      clean->instances [25] mean 24.7u | inst-inst nanu
ja             clean->instances [20] mean 19.8u | inst-inst nanu
aisign         clean->instances [17] mean 16.7u | inst-inst nanu
esign          clean->instances [48] mean 47.9u | inst-inst nanu
eesign         clean->instances [10, 8, 11, 19] mean 11.9u | inst-inst 16.6u
a              clean->instances [15] mean 15.4u | inst-inst nanu
ca_isign       clean->instances [18] mean 17.5u | inst-inst nanu
ca_iisign      clean->instances [11] mean 11.1u | inst-inst nanu
ta_isign       clean->instances [20] mean 19.7u | inst-inst nanu
ra_isign       clean->instances [21] mean 20.7u | inst-inst nanu
va_isign       clean->instances [25, 16] mean 20.5u | inst-inst 26.2u
pa_isign       clean->instances [43] mean 42.7u | inst-inst nanu
ja_isign       clean->instances [27] mean 27.5u | inst-inst nanu
ta_pulli       clean->instances [19] mean 18.7u | inst-inst nanu
pa_pulli       clean->instances [18] mean 18.3u | inst-inst nanu
ra_pulli       clean->instances [24] mean 23.7u | inst-inst nanu
```

13 of these have two or more cast instances. In 12 of them the clean glyph is closer to the instances than they are to each other; `e` is the exception (17.8 against 16.1), and `ca` is a near tie (14.7 against 14.8). Letters with one instance have no variation band to test against. esign, la_isign and pa_isign are deliberately far from their only source, because that source (05-films-b, 05-chennai) is wider than the cast lines and was narrowed to cast proportions.

Limits of this test: instances were aligned by translation only, and I placed the centre lines by reading the same averaged traces.

## 2. Coverage

231 of 231 glyphs, none empty except space, ZWNJ and ZWJ. `coverage_test.py text`: 744/744. No overlaps left after build; the compiled outlines match the UFO (`ttfcheck.py`).

- Old forms: naa uses the NOTCHED construction (hook curl on the right, sweep under), because the only cast-line specimen of this family, naa in Manorama (nnna_aasign.old), is notched. The un-notched naa of 05-films-b is kept as `nna_aasign-tamil.old.alt1`. raa is derived from the same hook; nnai, llai and nnnai from the head of lai.
- ka_ssa is a true conjunct in the master (no source for it; structure from the reference). In ss02 the lettered line uses the as-lettered k + ssa drawing, and any other ka_ssa decomposes to ka_pulli + ssa.
- `.small` (ss04), `.bold` (ss05) and `.pictures` (ss06) are PARTIAL cuts: only the glyphs lettered in the ad exist (20, 3 and 10 glyphs). Everything else falls back to the master, so mixed text shows two weights (proof g). Small: aasign-tamil.small, aisign-tamil.small, ca-tamil.small, colon.small, comma.small, esign-tamil.small, ja-tamil.small, ka-tamil.small, ka_pulli-tamil.small, ka_ssa-tamil.small, ma_pulli-tamil.small, na_pulli-tamil.small, nnna-tamil.small, nnna_pulli-tamil.small, ra-tamil.small, ta-tamil.small, ta_isign-tamil.small, tta-tamil.small, va-tamil.small, ya-tamil.small. Bold: ra_pulli-tamil.bold, shri-tamil.bold, ta-tamil.bold. Pictures: ca-tamil.pictures, ka_pulli-tamil.pictures, la_isign-tamil.pictures, ma_pulli-tamil.pictures, nna_aasign-tamil.old.pictures, pa_isign-tamil.pictures, ra-tamil.pictures, ra_pulli-tamil.pictures, sa_pulli-tamil.pictures, va-tamil.pictures.

## 3. Spacing

```
median in-word band gap (units) {'a': 65.3, 's': 69.7, 'p': 56.7, 'b': 61.6}
word spaces (units) {'a': [259, 585, 95, 300, 100, 235, 99, 305, 442, 44, 86, 116], 's': [438, 329], 'p': [281, 208]} space 247
rhythm: 46 cast pairs, mean body gap 49.3, S0 53.5 k 0.60 (raw k 0.61), residual sd 32.9
lettered word gaps [165.0, 199.0, 204.0, 296.0, 306.0, 366.0, 394.0, 608.0] median 301
kerning classes 187 x 180 class pairs 12077 >80: 515
  largest [(260, 'number', 'tta_pulli'), (260, 'number', 'parenright'), (257, 'va_uusign', 'ta_pulli'), (257, 'va_uusign', 'ta_isign'), (257, 'va_uusign', 'ta_iisign'), (257, 'va_uusign', 'ta'), (256, 'nga_uusign', 'ta_pulli'), (256, 'nga_uusign', 'ta_isign'), (256, 'nga_uusign', 'ta_iisign'), (256, 'nga_uusign', 'ta'), (255, 'parenleft', 'ta_pulli'), (255, 'parenleft', 'ta_isign')]
  >80 by right class [('ta_pulli', 32), ('ta_isign', 32), ('ta_iisign', 32), ('ta', 32), ('ra_pulli', 32), ('ra_isign', 32), ('ra_iisign', 32), ('ra', 32), ('rra_pulli', 30), ('rra_isign', 30), ('rra_iisign', 30), ('rra', 30), ('parenright', 11), ('tta_pulli', 6), ('i', 5), ('debit', 5), ('na_usign', 5), ('rra_usign', 5), ('ta_usign', 5), ('nnna_usign', 4)]
extremes -500 992 asc/desc 1067 -575
self-touching outlines resolved: ['ta_isign-tamil.alt1', 'ta-tamil.small.alt1', 'sa_pulli-tamil.pictures.alt2']
410 glyphs
```

Side bearing = 53.5 - 0.6 x (mean open white on that side), fitted to 46 cast-line letter pairs. The residual (33 u, 2 px) is the lettering's own unevenness. Word space from the median lettered word gap; eight gaps ranging 165-608 u, so it is only a central value.

Kerning is class based. ta, ra, rra (plain, pulli, i, ii: 12 glyphs) have `.short` forms with a shorter left tail (draw/all.py `TAIL`), selected by `calt` (lookup text_short_tails, written by assemble.py) after a glyph whose descender would otherwise force a kern over 80 u. Glyph pairs over 80 u fell from 614 (max 260) to 219 (max 260); with ta/ra/rra on the right, from 408 to 12, all after the number sign (௺), whose mark overhangs its advance above the body. The other 207: 100 more after the number sign, and 107 where nga/pa/ya/va-uu or parenleft (plus a few ii forms) meet under-loop u forms, parenright and similar (max about 150 excluding the number sign). Also fixed: Latin and Tamil digits shared kern group names, and om was left out of kerning; both let ta/ra/rra touch five and om. Under ss01 the short tail can also appear after a decomposed old ligature, where it is not needed. Check: `python3 check_short_tails.py`; proof h_short_tails.png. The hand spacing of the ad lines lives only in ss02 `pos` rules.

## 4. Line scores

Feature strings: 02 and 05-films-a `ss02,ss06`; 03-5 and 03-6 `ss02,ss04`; 03-7 `ss02,ss05`; all others `ss02`.

```
id              IoU   mean    p95    max  comp s/f  unm s/f  holes s/f  lost/bc/uns  result | no ss02:  IoU    p95  result lost/bc/uns
02            0.963   0.24   0.56   1.82     12/12      0/0      18/18        0/0/0  PASS   |        0.905   1.75    fail       0/0/0
03-1          0.947   0.20   0.50   2.14     17/17      0/0      34/34        0/0/0  PASS   |        0.486   5.26    fail      14/6/4
03-2          0.951   0.19   0.50   4.61     23/24      0/0      26/27        0/1/0  PASS   |        0.510   4.61    fail      11/4/3
03-3          0.948   0.20   0.50   6.19     20/20      0/0      34/35        0/1/0  PASS   |        0.546   4.60    fail      11/4/4
03-4          0.948   0.20   0.50   3.50     12/13      0/0      20/20        0/0/0  PASS   |        0.564   3.89    fail       4/2/0
03-5          0.953   0.20   0.50   2.66     13/13      0/0      19/21        0/2/0  PASS   |        0.555   5.13    fail       2/3/2
03-6          0.953   0.19   0.50   2.25     25/25      0/0      39/40        0/1/0  PASS   |        0.641   4.07    fail       6/6/1
03-7          0.954   0.24   0.56   1.25       4/4      0/0        5/5        0/0/0  PASS   |        0.948   0.75    PASS       0/0/0
05-films-a    0.909   0.15   0.35   1.25     11/10      0/0      17/17        0/0/0  PASS   |        0.461   2.14    fail       4/1/1
05-story      0.906   0.15   0.35   2.50     29/32      0/0      39/51       0/12/0  PASS   |        0.402   2.66    fail    18/19/12
05-films-b    0.943   0.11   0.25   1.52     10/10      0/0      14/14        0/0/0  PASS   |        0.412   3.69    fail       3/1/2
05-chennai    0.897   0.15   0.35   1.03       7/7      0/0      13/15        0/2/0  PASS   |        0.361   4.10    fail       7/0/0
```

All 12 lines pass in facsimile mode. This remains a reproduction check: the `.altN` outlines come from the scans they are scored against. The default columns are low mainly because one even spacing cannot follow hand spacing, and errors accumulate along a line; section 1 is the measure of default shape.

Facsimile fixes made for the judge's list: six counters I had forced open where the scan is solid were closed (ja loop x2 and ta pulli in 03-1, pa pulli in 03-2, ra pulli in 03-3, ka in 03-5). Five counters that leaked open were sealed (va-i in 03-1, ta in 03-3, naa and pa-i in films-a, nnna in story); one link in films-a naa was reopened. A fitting bug that cut off part of a curve (a in 03-3, ee-sign in 03-4) was fixed, and two cosmetic fills that added ink the scan does not have were removed.

The 12 excused counters in 05-story are marked in `overlays/05-story_excused_counters.png`. All 12 have a measured dip (lowest 0.47-0.63 against 0.82-1.00 around it). By eye nine are visible as darker spots; the ones in ki, the first ng and ksha's ssa are too faint for me to confirm.

## 5. Least certain

- No lettered source in this style, structure from the reference and drawn in the idiom: i, ii, u, uu, ai, o, oo, au, aytham, nya, rra, llla, lla, sha, ha, the true ka_ssa, all u/uu forms except cu, all Tamil digits and symbols, om, most Latin.
- Weakest drawings: om, year, rupee, number, month (tiny marks fill at small sizes); ja and a (counters near the limit at this weight); lai-type heads, where the ring closes up.
- la and sa have a closed right loop, following the ad (Palaiya, S.); many modern readers expect an open top on la.
- u/uu for ja, sha, ssa, sa, ha, ka_ssa use the hook sign; the 1960s lettering might have done this differently.
- I am not a native reader; a Tamil reader should proof the uyirmei table (proof b).

## 6. Proofs (work/text/proofs)

a1, a2 all glyphs; b1, b2 uyirmei table; c1, c2 paragraph at two sizes in the ad's colours; d1, d2 against the reference; e master over scan instances; f old orthography default and ss01; g partial cuts with fallback.

## 7. What each glyph is built from

| glyph | source parts |
|---|---|
| .notdef | box |
| exclam | period + stem |
| quotedbl | stem x2 |
| quotesingle | stem |
| parenleft | drawn |
| parenright | drawn |
| comma | traced: comma x7 |
| hyphen | traced: 05-chennai |
| period | traced: period x4 |
| slash | drawn |
| zero | drawn |
| one | traced stem (05-chennai) + flag |
| two | drawn |
| three | drawn |
| four | drawn |
| five | drawn |
| six | drawn |
| seven | drawn |
| eight | 05-chennai, narrowed |
| nine | drawn |
| colon | traced: colon.small positions, period dots |
| semicolon | comma + period |
| question | period + drawn hook |
| uni0964 | stem |
| uni0965 | stem x2 |
| uni20B9 | drawn |
| uni25CC | dots |
| anusvara-tamil | pulli ring |
| aytham-tamil | pulli ring x3 |
| a-tamil | traced: a |
| aa-tamil | a + drawn hook |
| i-tamil | bowl of a; structure from reference |
| ii-tamil | aa-sign widened + period dots |
| u-tamil | bowl of ja / la-ai sweep |
| uu-tamil | u + small lla |
| e-tamil | traced: e x2 |
| ee-tamil | e + ra tail |
| ai-tamil | ja bowls; structure from reference |
| o-tamil | e bowl; structure from reference |
| oo-tamil | o + closed foot loop |
| au-tamil | o + lla |
| ka-tamil | traced: ka x3 |
| nga-tamil | nga_pulli (05-story, low-res) + na bowl, pa stem |
| ca-tamil | traced: ca x3 |
| ja-tamil | traced: ja, ja_isign |
| nya-tamil | e bowl + na bowl; enclosing sweep from ka-u rule |
| tta-tamil | traced: tta_isign (stem, foot), tta.small |
| nna-tamil | traced: nna |
| ta-tamil | traced: ta, ta_isign, ta_pulli |
| na-tamil | traced: na |
| nnna-tamil | traced: nnna_pulli x3 |
| pa-tamil | traced: pa x2, pa_pulli |
| ma-tamil | traced: ma x3 |
| ya-tamil | traced: ya x2 |
| ra-tamil | traced: ra x2, ra_isign, ra_pulli |
| rra-tamil | sa arches + ta tail |
| la-tamil | traced: la_aisign.old, la_isign |
| lla-tamil | e/la bowl + aa-sign |
| llla-tamil | ma + drawn foot |
| va-tamil | traced: va x2, va_isign |
| sha-tamil | pa/ya stems and foot curve |
| ssa-tamil | traced: ssa_pulli |
| sa-tamil | traced: sa_pulli x2 |
| ha-tamil | va + sa arches + ta tail |
| aasign-tamil | traced: aa-sign x11 |
| isign-tamil | i-sign of ci/ti/ri/vi |
| iisign-tamil | ii-sign of cii |
| usign-tamil | drawn: ring hook |
| uusign-tamil | drawn: ring hook + sweep |
| esign-tamil | traced: esign (05-chennai), esign.small |
| eesign-tamil | traced: eesign x4 |
| aisign-tamil | traced: aisign |
| osign-tamil | e-sign + dotted circle + aa-sign |
| oosign-tamil | ee-sign + dotted circle + aa-sign |
| ausign-tamil | e-sign + dotted circle + lla |
| pulli-tamil | traced: cast pulli rings |
| om-tamil | o + small ma + dot |
| aulengthmark-tamil | lla |
| zero-tamil | drawn |
| one-tamil | ka |
| two-tamil | u without eye |
| three-tamil | nga |
| four-tamil | ca |
| five-tamil | na body + enclosing sweep |
| six-tamil | ca_usign |
| seven-tamil | e |
| eight-tamil | a |
| nine-tamil | ka_uusign |
| ten-tamil | ya + i-sign arch |
| hundred-tamil | rra arch + aa-sign |
| thousand-tamil | ca_uusign + ta tail |
| day-tamil | va |
| month-tamil | ma + drawn mark |
| year-tamil | va + na + enclosing sweep + la end |
| debit-tamil | pa + under-loop |
| credit-tamil | e + ka_uusign |
| asabove-tamil | va + ssa |
| rupee-tamil | five + drawn mark |
| number-tamil | na + drawn mark |
| ka_pulli-tamil | ka + pulli |
| ka_isign-tamil | ka + i-sign (bar) |
| ka_iisign-tamil | ka + ii-sign (bar) |
| ka_usign-tamil | ka + enclosing sweep |
| ka_uusign-tamil | ka + drawn uu |
| nga_pulli-tamil | nga + pulli |
| nga_isign-tamil | nga + i-sign (stem) |
| nga_iisign-tamil | nga + ii-sign (stem) |
| nga_usign-tamil | nga + lengthened stem |
| nga_uusign-tamil | nga + lengthened stem and hook |
| ca_pulli-tamil | ca + pulli |
| ca_isign-tamil | ca + i-sign (bar) |
| ca_iisign-tamil | ca + ii-sign (bar) |
| ca_usign-tamil | traced: ca_usign |
| ca_uusign-tamil | ca_usign + enclosing sweep |
| nya_pulli-tamil | nya + pulli |
| nya_isign-tamil | nya + i-sign (bar) |
| nya_iisign-tamil | nya + ii-sign (bar) |
| nya_usign-tamil | nya + under-loop and pa stem |
| nya_uusign-tamil | nya + under-loop and aa-sign |
| tta_pulli-tamil | tta + pulli |
| tta_isign-tamil | traced: tta_isign |
| tta_iisign-tamil | tta + curl of ii-sign |
| tta_usign-tamil | na bowl + enclosing sweep + i-sign |
| tta_uusign-tamil | na bowl + enclosing sweep + ii-sign curl |
| nna_pulli-tamil | nna + pulli |
| nna_isign-tamil | nna + i-sign (bar) |
| nna_iisign-tamil | nna + ii-sign (bar) |
| nna_usign-tamil | nna + under-loop and pa stem |
| nna_uusign-tamil | nna + under-loop and aa-sign |
| ta_pulli-tamil | ta + pulli |
| ta_isign-tamil | ta + i-sign (bar) |
| ta_iisign-tamil | ta + ii-sign (bar) |
| ta_usign-tamil | ta + under-loop and pa stem |
| ta_uusign-tamil | ta + under-loop and aa-sign |
| na_pulli-tamil | na + pulli |
| na_isign-tamil | na + i-sign (bar) |
| na_iisign-tamil | na + ii-sign (bar) |
| na_usign-tamil | na + under-loop and pa stem |
| na_uusign-tamil | na + under-loop and aa-sign |
| pa_pulli-tamil | pa + pulli |
| pa_isign-tamil | pa + i-sign (stem) |
| pa_iisign-tamil | pa + ii-sign (stem) |
| pa_usign-tamil | pa + lengthened stem |
| pa_uusign-tamil | pa + lengthened stem and hook |
| ma_pulli-tamil | ma + pulli |
| ma_isign-tamil | ma + i-sign (bar) |
| ma_iisign-tamil | ma + ii-sign (bar) |
| ma_usign-tamil | ma + enclosing sweep |
| ma_uusign-tamil | ma + enclosing sweep with ring |
| ya_pulli-tamil | ya + pulli |
| ya_isign-tamil | ya + i-sign (stem) |
| ya_iisign-tamil | ya + ii-sign (stem) |
| ya_usign-tamil | ya + lengthened stem |
| ya_uusign-tamil | ya + lengthened stem and hook |
| ra_pulli-tamil | ra + pulli |
| ra_isign-tamil | ra + i-sign (bar) |
| ra_iisign-tamil | ra + ii-sign (bar) |
| ra_usign-tamil | na body + enclosing sweep |
| ra_uusign-tamil | na body + enclosing sweep with ring |
| la_pulli-tamil | la + pulli |
| la_isign-tamil | la + i-sign (loop) |
| la_iisign-tamil | la + ii-sign (loop) |
| la_usign-tamil | la + under-loop and pa stem |
| la_uusign-tamil | la + under-loop and aa-sign |
| va_pulli-tamil | va + pulli |
| va_isign-tamil | va + i-sign (stem) |
| va_iisign-tamil | va + ii-sign (stem) |
| va_usign-tamil | va + lengthened stem |
| va_uusign-tamil | va + lengthened stem and hook |
| llla_pulli-tamil | llla + pulli |
| llla_isign-tamil | llla + i-sign (bar) |
| llla_iisign-tamil | llla + ii-sign (bar) |
| llla_usign-tamil | llla + enclosing sweep |
| llla_uusign-tamil | llla + enclosing sweep with ring |
| lla_pulli-tamil | lla + pulli |
| lla_isign-tamil | lla + i-sign (bar) |
| lla_iisign-tamil | lla + ii-sign (bar) |
| lla_usign-tamil | lla + enclosing sweep |
| lla_uusign-tamil | lla + enclosing sweep with ring |
| rra_pulli-tamil | rra + pulli |
| rra_isign-tamil | rra + i-sign (bar) |
| rra_iisign-tamil | rra + ii-sign (bar) |
| rra_usign-tamil | rra + under-loop and pa stem |
| rra_uusign-tamil | rra + under-loop and aa-sign |
| nnna_pulli-tamil | nnna + pulli |
| nnna_isign-tamil | nnna + i-sign (bar) |
| nnna_iisign-tamil | nnna + ii-sign (bar) |
| nnna_usign-tamil | nnna + under-loop and pa stem |
| nnna_uusign-tamil | nnna + under-loop and aa-sign |
| ja_pulli-tamil | ja + pulli |
| ja_isign-tamil | ja + i-sign (bar) |
| ja_iisign-tamil | ja + ii-sign (bar) |
| ja_usign-tamil | ja + u-sign |
| ja_uusign-tamil | ja + uu-sign |
| sha_pulli-tamil | sha + pulli |
| sha_isign-tamil | sha + i-sign (bar) |
| sha_iisign-tamil | sha + ii-sign (bar) |
| sha_usign-tamil | sha + u-sign |
| sha_uusign-tamil | sha + uu-sign |
| ssa_pulli-tamil | ssa + pulli |
| ssa_isign-tamil | ssa + i-sign (bar) |
| ssa_iisign-tamil | ssa + ii-sign (bar) |
| ssa_usign-tamil | ssa + u-sign |
| ssa_uusign-tamil | ssa + uu-sign |
| sa_pulli-tamil | sa + pulli |
| sa_isign-tamil | sa + i-sign (loop) |
| sa_iisign-tamil | sa + ii-sign (loop) |
| sa_usign-tamil | sa + u-sign |
| sa_uusign-tamil | sa + uu-sign |
| ha_pulli-tamil | ha + pulli |
| ha_isign-tamil | ha + i-sign (bar) |
| ha_iisign-tamil | ha + ii-sign (bar) |
| ha_usign-tamil | ha + u-sign |
| ha_uusign-tamil | ha + uu-sign |
| ka_ssa-tamil | ca + ssa bowls joined through the cross bar |
| ka_ssa_pulli-tamil | ka_ssa + pulli |
| ka_ssa_isign-tamil | ka_ssa + i-sign (bar) |
| ka_ssa_iisign-tamil | ka_ssa + ii-sign (bar) |
| ka_ssa_usign-tamil | ka_ssa + u-sign |
| ka_ssa_uusign-tamil | ka_ssa + uu-sign |
| shri-tamil | shri.bold structure; pa, sa arch, na bowl, ii-sign of cii |
| nna_aasign-tamil.old | nna + hook of nnna_aasign.old (notched form) |
| rra_aasign-tamil.old | rra + hook of nnna_aasign.old |
| nnna_aasign-tamil.old | traced: nnna_aasign.old (03-4) |
| nna_aisign-tamil.old | la_aisign.old head (traced) + nna |
| la_aisign-tamil.old | la_aisign.old head (traced) + la |
| lla_aisign-tamil.old | la_aisign.old head (traced) + lla |
| nnna_aisign-tamil.old | la_aisign.old head (traced) + nnna |

---

# Appendix: phase 1 trace report

# Sathiyam Text - phase 1 report

Pipeline (run in work/text): `build_ufo.py` (trace) -> `assemble.py` (UFO, spacing, sources/features_text.fea) -> `check.py -v` (official build + compare). `typeface.txt`, `instance_variation.txt`, `overlays/metrics.json` hold the raw numbers.

## 1. One typeface?

No. The source is hand lettering, not metal type: same-letter instances inside the four cast lines differ pairwise by mean 0.7-1.8 px, p95 1.9-3.4 px after sub-pixel registration, while scan noise on an edge is roughly 0.15 px (estimated from background noise and edge slope; not independently verified).

Sizes normalised so pa height = 600 units. V/H = vertical / horizontal stroke. IoU = overlap with cast-line instances of the same letters (cast against itself: 0.72).

| sample | px of 600 u | stroke | V/H | IoU with cast | verdict |
|---|---|---|---|---|---|
| (a) cast 03-1..4 | 36.7 | 100 u (0.167) | 0.95 | 0.72 (self) | master |
| 03-6 | 33.2 | 113 u (0.189) | 0.99 | 0.65 | close relative; solid-dot pulli, wider va/ai -> `.small` |
| 03-5 | 26.3 | 160 u (0.267) | 1.15 | 0.48 | heavier and wider; IoU with 03-6 only 0.54 -> `.small`, not averaged with 03-6 |
| (c) 03-7 | 46.5 | thin about 107, thick 138 u | 1.30 | 0.42 | high-contrast, flared serifs; ra+pulli drawn like aa-sign + dome -> `.bold` |
| (d) 02 | 54.6 | thin about 117, thick 130 u | 1.11 | 0.48 | contrasted, flared, solid dot -> `.pictures` |
| 05-films-a | 17.1 | V 130, H 93 u | 1.39 | 0.54 | same design as 02 (IoU 0.62) -> `.pictures` |
| 05-films-b | 16.5 | 116 u | 0.97 | 0.44 | monoline but clearly wider than cast; solid dots; base alternates + new base glyphs |
| 05-story | 11.9 | 126 u | 0.93 | 0.59 | cast-like, ring pulli; base alternates |
| 05-chennai | 13.7 | 101 u | - | 0.51 | cast weight, wider; base alternates |

The V/H and thick/thin figures are median run lengths over a few letters; for 02 and 03-7 the 1.1-1.3 ratio understates the visible contrast because serifs and joins are included.
Line scale in the cast (repeated letters, height relative to mean): 03-1 0.983+-0.011, 03-2 1.067+-0.015 (only 4 instances), 03-3 0.979+-0.012, 03-4 1.018+-0.014. So one nominal size (used for all four) with a few percent of hand variation, not mechanically identical. Baseline skew: 0.08, 0.44, 0.25, 0.40 deg clockwise.

## 2. Style sheet for extrapolation (cast master, units)

- Stroke: monoline pen, vertical stems 92-124 (median 100), horizontals 100-105, diagonals/curves about 100. Contrast none (V/H 0.95). Stems often swell 5-12 u at the foot.
- Head stroke: about 100 thick, rises 10-25 u to the right, overhangs the last stem by about 120-150, round-ended. aa-sign: ink width 500, stems 116/104 wide, left stem to right stem pitch about 215, height 12..606.
- pa: ink 472 wide, foot bar 100 thick, no head stroke (two open stems), round tops.
- Bowls (ka): lower loop 700 wide overall; left counter about 230x140, right about 110x150, top counter 85-95 round. ca upper counter about 80 round, lower bowl counter about 200x150.
- Terminals round to slightly squared; resolved corner radius 30-45 u (2-3 px). That is at the scan's blur limit, so the drawn corners may have been sharper.
- Pulli: small RING, separate or touching the letter; about 235-255 wide, 280-290 high, y 630..930 (03-1 is cut by the image edge), eye 40-85. `.small`, `.pictures`, films-b: solid dot. Stroke of ring about 90.
- i-sign: rises from the right end of the head stroke, arches to y 757-800, falls on the right to about y 170-330, stroke 100, apex about 200 u right of the attachment. ii-sign: same arch closing in a small loop, y max 855 (one instance).
- Descenders: ra tail to -140..-185, ta tail sweeps left to -222..-350 (x about -180..-305), na -170 approx, ssa/tti -215; old naa under-sweep -214.
- Overshoot of round bottoms 5-30 u.
- Side bearings: 30-40 u typical; mean in-word ink gap in the body band 65 u (`.small` 70, `.pictures` 55, `.bold` 60). Word space 247 (median of eight cast gaps that range 94-585).
- Metrics: ascender 1177, descender -467.

## 3. What is drawn in particular places

- maNOOramaa: ee-sign, then ONE joined form: nnna without its right stem, whose second arch runs into a 3-shaped curl that sweeps back under the letter to the left (`nnna_aasign-tamil.old`). Matches the transcription.
- naa in 05-films-b is a different joined construction (large closed right ring) from the 02/films-a form (hooked curl).
- k+ssa in 03-6 and 05-story is NOT a conjunct: it is ka+pulli followed by a separate ssa. `ka_ssa-tamil` (story) and `.small` reproduce that. A true conjunct is not visible in this style's sources.
- 05-story: after kathai the mark is a raised DOT, not a colon, and there is no real word space after it. Kept as `colon.alt*` in facsimile only.
- 02 `naa` etc. as transcribed.

## 4. Scoring string per line id

02: `ss02,ss06` | 03-1, 03-2, 03-3, 03-4: `ss02` | 03-5, 03-6: `ss02,ss04` | 03-7: `ss02,ss05` | 05-films-a: `ss02,ss06` | 05-films-b, 05-story, 05-chennai: `ss02`

`ss06` (Pictures title cut) is my addition: image 02 and films-a are neither the small nor the bold cut. tools/features.py drops featureNames from the style file, so names for ss04/ss05/ss06 must be added in FEATURE_NAMES.

## 5. Metrics (official build.py + compare.py)

| line | features | IoU | mean px | p95 px | max px | components src/font | holes src/font |
|---|---|---|---|---|---|---|---|
| 02 **facsimile** | ss02,ss06 | 0.961 | 0.26 | 0.56 | 2.0 | 12/12 | 18/18 |
| 02 default | ss06 | 0.915 | 0.57 | 1.58 | 3.5 | 12/12 | 18/18 |
| 03-1 **facsimile** | ss02 | 0.944 | 0.23 | 0.50 | 8.5 | 17/17 | 34/36 |
| 03-1 default | (none) | 0.553 | 1.64 | 4.26 | 16.1 | 17/17 | 34/36 |
| 03-2 **facsimile** | ss02 | 0.949 | 0.21 | 0.50 | 8.3 | 23/24 | 26/28 |
| 03-2 default | (none) | 0.633 | 1.28 | 3.81 | 11.0 | 23/24 | 26/27 |
| 03-3 **facsimile** | ss02 | 0.944 | 0.22 | 0.50 | 8.1 | 20/20 | 34/35 |
| 03-3 default | (none) | 0.626 | 1.40 | 3.82 | 15.6 | 20/20 | 34/35 |
| 03-4 **facsimile** | ss02 | 0.941 | 0.22 | 0.50 | 7.8 | 12/13 | 20/20 |
| 03-4 default | (none) | 0.740 | 1.06 | 3.16 | 8.3 | 12/13 | 20/20 |
| 03-4 facsimile, corrected erase boxes | ss02 | 0.946 | 0.21 | 0.50 | 3.5 | 12/13 | 20/20 |
| 03-5 **facsimile** | ss02,ss04 | 0.948 | 0.30 | 0.56 | 15.4 | 15/13 | 19/22 |
| 03-5 default | ss04 | 0.556 | 2.06 | 5.25 | 12.7 | 15/14 | 19/22 |
| 03-5 facsimile, corrected erase boxes | ss02,ss04 | 0.952 | 0.24 | 0.50 | 9.1 | 13/13 | 19/22 |
| 03-6 **facsimile** | ss02,ss04 | 0.952 | 0.20 | 0.50 | 8.1 | 25/25 | 39/40 |
| 03-6 default | ss04 | 0.641 | 1.35 | 4.07 | 11.8 | 25/26 | 39/40 |
| 03-7 **facsimile** | ss02,ss05 | 0.952 | 0.25 | 0.71 | 1.8 | 4/4 | 5/5 |
| 03-7 default | ss05 | 0.946 | 0.28 | 0.75 | 1.9 | 4/4 | 5/5 |
| 05-films-a **facsimile** | ss02,ss06 | 0.902 | 0.16 | 0.35 | 2.3 | 11/10 | 17/16 |
| 05-films-a default | ss06 | 0.460 | 0.85 | 2.14 | 4.7 | 11/10 | 17/15 |
| 05-story **facsimile** | ss02 | 0.902 | 0.19 | 0.50 | 3.2 | 29/32 | 39/50 |
| 05-story default | (none) | 0.515 | 0.80 | 2.36 | 6.9 | 29/36 | 39/53 |
| 05-films-b **facsimile** | ss02 | 0.941 | 0.12 | 0.25 | 1.0 | 10/10 | 14/14 |
| 05-films-b default | (none) | 0.492 | 1.29 | 4.25 | 18.3 | 10/9 | 14/17 |
| 05-chennai **facsimile** | ss02 | 0.894 | 0.16 | 0.41 | 1.0 | 7/7 | 13/15 |
| 05-chennai default | (none) | 0.467 | 0.99 | 3.72 | 11.8 | 7/7 | 13/15 |

These facsimile numbers are a reproduction check, not independent evidence: the outlines were traced from the same scans they are scored on. Facsimile p95 is at most 0.71 px on every line. The strict PASS flag still fails on several lines because hole or component counts differ: where the 50% mask shows a closed counter I kept a small eye supported by a dip in the coverage map (ring pullis, ja loops, ka/ta counters), and the low-res story line has many such cases. Max values near 8 px are those eyes.
Default mode misses mainly because of spacing: even side bearings cannot follow gaps that vary by hand, and glyph shapes are averages. With per-pair mean spacing (an earlier trial) default p95 was 1.5-2.2 px on 03-1..4; that residue is the lettering's own shape variation.

## 6. Harness boxes to fix

- 03-5: erase `[378,285,440,297]` cuts the top of the pulli of na_pulli; replace it and `[440,285,478,293]` with `[378,285,421,298]`, `[421,285,437,293]`, `[437,285,478,298]`; change `[180,340,202,344]` to `[180,338,202,344]`. Result: both unmatched components disappear, components 13/13.
- 03-4: add erase `[421,294,437,300]` (that pulli intrudes).
- 05-story: box starts at y=725 and cuts ring pullis; start at y=721 (not tested).
- 03-1: the pullis of nnna and ta touch the image's top edge; the ring top is truncated in the source.

## 7. Glyphs

"averaged" = instances in the default outline. Repeated glyphs also carry one `.altN` per instance (listed count) used only by ss02.

| glyph | seen in | instances | averaged | confidence | alts |
|---|---|---|---|---|---|
| a-tamil | 03-3 | 1 | 1 | medium (small counters near-closed) | 0 |
| aasign-tamil | 03-1, 03-2, 03-3, 03-4, 05-story | 13 | 11 | high | 13 |
| aasign-tamil.small | 03-5 | 1 | 1 | medium-high | 0 |
| aisign-tamil | 03-2, 05-story | 3 | 1 | high | 3 |
| aisign-tamil.small | 03-5, 03-6 | 4 | 3 | medium-high | 4 |
| ca-tamil | 03-1, 03-3, 05-films-b, 05-story, 05-chennai | 6 | 3 | high | 6 |
| ca-tamil.pictures | 02, 05-films-a | 3 | 2 | high | 3 |
| ca-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| ca_iisign-tamil | 03-3 | 1 | 1 | high | 0 |
| ca_isign-tamil | 03-1 | 1 | 1 | high | 0 |
| ca_usign-tamil | 03-2 | 1 | 1 | high | 0 |
| colon | 05-story | 2 | 2 | medium: rebuilt as clean bar/dots on measured box | 2 |
| colon.small | 03-5, 03-6 | 3 | 2 | medium-high | 3 |
| comma | 03-1, 03-2, 03-3, 03-4 | 7 | 7 | high | 7 |
| comma.small | 03-6 | 1 | 1 | medium-high | 0 |
| e-tamil | 03-2 | 2 | 2 | high | 2 |
| eesign-tamil | 03-1, 03-3, 03-4, 05-story | 5 | 4 | high | 5 |
| eight | 05-chennai | 1 | 1 | medium | 0 |
| esign-tamil | 05-chennai | 1 | 1 | medium | 0 |
| esign-tamil.small | 03-5 | 1 | 1 | medium-high | 0 |
| hyphen | 05-chennai | 1 | 1 | medium: rebuilt as clean bar/dots on measured box | 0 |
| ja-tamil | 03-3, 05-story | 2 | 1 | medium (small counters near-closed) | 2 |
| ja-tamil.small | 03-5 | 1 | 1 | medium-high | 0 |
| ja_isign-tamil | 03-1 | 1 | 1 | medium (small counters near-closed) | 0 |
| ka-tamil | 03-1, 03-3, 03-4, 05-story | 7 | 3 | high | 7 |
| ka-tamil.small | 03-5, 03-6 | 3 | 1 | medium-high | 3 |
| ka_isign-tamil | 05-story | 1 | 1 | LOW | 0 |
| ka_pulli-tamil.pictures | 02 | 1 | 1 | high | 0 |
| ka_pulli-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| ka_ssa-tamil | 05-story | 1 | 1 | LOW | 0 |
| ka_ssa-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| la_aisign-tamil.old | 03-2 | 1 | 1 | high | 0 |
| la_isign-tamil | 05-films-b | 1 | 1 | medium | 0 |
| la_isign-tamil.pictures | 05-films-a | 1 | 1 | LOW | 0 |
| ma-tamil | 03-3, 03-4 | 3 | 3 | high | 3 |
| ma_pulli-tamil | 05-films-b | 1 | 1 | medium | 0 |
| ma_pulli-tamil.pictures | 05-films-a | 1 | 1 | LOW | 0 |
| ma_pulli-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| na-tamil | 03-4 | 1 | 1 | high | 0 |
| na_pulli-tamil.small | 03-5 | 1 | 1 | medium (touches neighbour; cut by hand) | 0 |
| nga_pulli-tamil | 05-story | 2 | exemplar (story) | LOW | 2 |
| nna-tamil | 03-1 | 1 | 1 | high | 0 |
| nna_aasign-tamil.old | 05-films-b | 1 | 1 | medium | 0 |
| nna_aasign-tamil.old.pictures | 02, 05-films-a | 2 | 1 | high | 2 |
| nnna-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| nnna_aasign-tamil.old | 03-4 | 1 | 1 | high | 0 |
| nnna_aisign-tamil.old | 05-chennai | 1 | 1 | medium | 0 |
| nnna_pulli-tamil | 03-1, 03-3, 05-story, 05-chennai | 6 | 3 | high | 6 |
| nnna_pulli-tamil.small | 03-5, 03-6 | 2 | 1 | medium-high | 2 |
| one | 05-chennai | 1 | 1 | medium: rebuilt as clean bar/dots on measured box | 0 |
| pa-tamil | 03-2 | 2 | 2 | high | 2 |
| pa_isign-tamil | 05-films-b | 1 | 1 | medium | 0 |
| pa_isign-tamil.pictures | 02, 05-films-a | 2 | 1 | high | 2 |
| pa_pulli-tamil | 03-2 | 1 | 1 | high | 0 |
| period | 03-2, 05-story | 8 | 4 | high | 8 |
| ra-tamil | 03-3, 03-4, 05-films-b, 05-story | 7 | 2 | high | 7 |
| ra-tamil.pictures | 02, 05-films-a | 2 | 1 | high | 2 |
| ra-tamil.small | 03-6 | 2 | 2 | medium-high | 2 |
| ra_isign-tamil | 03-1 | 1 | 1 | high | 0 |
| ra_pulli-tamil | 03-3, 05-story | 2 | 1 | high | 2 |
| ra_pulli-tamil.bold | 03-7 | 1 | 1 | high | 0 |
| ra_pulli-tamil.pictures | 02 | 1 | 1 | high | 0 |
| sa_pulli-tamil | 03-2, 05-films-b | 3 | 2 | high | 3 |
| sa_pulli-tamil.pictures | 02, 05-films-a | 2 | 1 | high | 2 |
| shri-tamil.bold | 03-7 | 1 | 1 | high | 0 |
| ssa_pulli-tamil | 03-4 | 1 | 1 | high | 0 |
| ta-tamil | 03-3, 05-story | 2 | 1 | high | 2 |
| ta-tamil.bold | 03-7 | 1 | 1 | high | 0 |
| ta-tamil.small | 03-5, 03-6 | 3 | 1 | medium-high | 3 |
| ta_isign-tamil | 03-1 | 1 | 1 | high | 0 |
| ta_isign-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| ta_pulli-tamil | 03-1 | 1 | 1 | high | 0 |
| tta-tamil | 05-story | 1 | 1 | LOW | 0 |
| tta-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| tta_isign-tamil | 03-2 | 1 | 1 | high | 0 |
| va-tamil | 03-1, 03-3, 05-films-b | 3 | 2 | high | 3 |
| va-tamil.pictures | 02, 05-films-a | 2 | 1 | high | 2 |
| va-tamil.small | 03-6 | 1 | 1 | medium-high | 0 |
| va_isign-tamil | 03-1, 03-2 | 2 | exemplar (03-2) | high | 2 |
| ya-tamil | 03-2 | 2 | 2 | high | 2 |
| ya-tamil.small | 03-5 | 1 | 1 | medium-high | 0 |

EMPTY placeholders (no outline; present only so shaping can reach traced ligatures; must be drawn in phase 2): iisign-tamil, isign-tamil, ka_pulli-tamil, la-tamil, na_pulli-tamil, nga-tamil, nnna-tamil, pulli-tamil, sa-tamil, shri-tamil, ssa-tamil, usign-tamil. Also `.notdef` and `space`.

## 8. Uncertain or unverified

- Low confidence, about 12 px letters: ka_isign, nga_pulli, ka_ssa, tta (base). Redraw from cast ka, i-sign and `.small` tta in phase 2. Base la_isign, ma_pulli, pa_isign, nna_aasign.old come from films-b, which is about 15% heavier and wider than the cast.
- Eyes forced open by hand where the scan is almost solid (dip only 15-30%): ja_isign loop (2), pullis of ta, pa, ra, and ka of 03-5. Size of those eyes is a guess.
- a-tamil, ja: inner spiral counters are at the resolution limit; topology is my best reading.
- Hand cuts where letters touch: 03-4/03-5 (joined naa / ra tail / na pulli), aisign|ta in 03-5, ca|nnna in 03-6, aisign|tta|ra and ca|nga|ka in 05-story. Hidden edges are interpolated.
- Small counters in some default outlines are slightly lumpy; curves are G1 but follow a noisy scan. The `.altN` outlines are rougher than the defaults by design and should not be used as models for new letters.
- Kerning.plist has 159 pairs, all generated collision repair, not measured spacing.
- ss02 contextual rules are unique within the ad lines; in other text they may fire on the same sequences.
