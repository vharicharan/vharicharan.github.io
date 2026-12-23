# Sathiyam Poster: report

Source: `யாருக்காக அழுதான்?`, img 05 only, 1 source px = 20.1 font units. Units below are font units.

## Pipeline
- `traced.ufo`: the glyphs traced in phase 1 (outline * blur fitted to the scan; see work/display/REPORT.md). Input, not generated here.
- `instances.py`: refits each of the three ா and two க alone, giving `aasign-tamil.alt1-3`, `ka-tamil.alt1-2` (used only by `ss02`, sources/features_poster.fea).
- `kit.py`: variable-width strokes, clipping of traced parts, union, curve refit (tolerance 1.6 units). `glyphs.py`, `symbols.py`: one recipe per glyph.
- `make.py` writes the UFO: `python work/poster/make.py && python tools/build.py poster`. Edit the recipes, not the UFO.
- Checks: `hygiene.py`, `weight.py`, `proofs.py`, `large.py`.

## Source line (tools/compare.py, id 05-yaar)
| | IoU | mean px | p95 px | max px | components | holes | result |
|---|---|---|---|---|---|---|---|
| default | 0.925 | 0.19 | 0.56 | 2.46 | 16/16 | 23/23 | pass |
| ss02 (own shape per occurrence) | 0.947 | 0.14 | 0.35 | 2.69 | 16/16 | 23/23 | pass |

The traced default glyphs were kept as fitted in phase 1; only the ய + ா pair now uses the ய of this line by default. The maximum is at the
thin loop/stem joint of அ. Moving its apex did not reduce the maximum. Corner sharpness is inferred (blur sigma 0.8 px).

## Construction kit (measured from the traced glyphs)
- Head: flat at y 600, 94 thick, right end flaring from y 655 to 492, left end cut leaning.
- Stems: waist 84-100, flaring to about 148 at the foot (hollow 14) and 110-190 at a free top.
- Bowls and curves: 84-116, thickest at the bottom; tense spline, so sides stay flat and extremes turn tight.
- Left spiral, second loop, head+stem: cut from ன. Loop+head+second stem: from த. Base bar+right stem: from ய. Twin stems+head: from ரு.
  Stems+bowl: from ழு. ா, ring pulli and diamond are used as traced.
- Depths: tail -180, cradle about -206 (ழு -378 is the traced extreme). ி and ீ arch top about 885. Pulli 652-932.
- A smooth +-5 unit displacement, different per glyph, keeps repeated parts from being identical, as in the hand lettering.
- Stroke thickness on the skeleton: traced  p10 66  median 94  p90 120; drawn   p10 72  median 92  p90 112 (family table at the end).
- Spacing: right bearings follow the traced ய, ா, க, ன, ரு. Kerning: the two measured 1-unit pairs, plus automatic pairs that open any two
  glyphs closer than 20 units. Pairs of the source line are excluded from the automatic step.

## Extrapolated, not evidenced in this lettering
Everything not marked "traced". Topology of old ணா னா லை னை and of ஸ்ரீ, ெ, ே follows the other lettering in the same ad (images 02, 03, 05).
றா ணை ளை follow by analogy. All other skeletons were checked against Noto Sans Tamil for structure only; no outline was taken from it.

## Revision round
- ப thinned (stems of ய eroded, outer size kept); ீ and the ள in ஊ made heavier; ந tail shortened, which removed all large kerns.
- Old forms compared with the Text traces and the scans (proofs/g_oldforms.png). The old ை was wrong: its closing stroke was a base-line bar.
  In the ad the arch runs down to a blunt lower-left terminal and a second stroke rises from there to the letter's left wall. Corrected in all four.
  ணா: the notch now touches the third loop, as in the trace. னா: unchanged, loop count, direction and open notch agree.
- Kerning: 769 pairs, largest 39 units.

## Least certain
- Tamil symbols ௵ ௶ ௸ ௹ ௺ ௴ and ௐ: rare signs, crowded at this weight; structure from one reference font only.
- இ, ஐ, ஜ, ஒ family: no example in this lettering; proportions are mine.
- றா ணை ளை (old forms): no example anywhere in the ad.
- Grantha ு/ூ side forms, and the hollow diamond for full stop and colon (idiom of `?` only).
- Isolated ் and ஂ have zero width and are placed to sit over ◌.

## Per-glyph sources
| glyph | text | built from |
|---|---|---|
| .notdef |  | drawn |
| space |  | traced, img05 line 2 |
| exclam | ! | ? stem weight and diamond |
| quotedbl | " | ? stem |
| quotesingle | ' | ? stem |
| parenleft | ( | ி outer arch |
| parenright | ) | ி outer arch |
| comma | , | ? diamond with tail |
| hyphen | - | base bar of ய |
| period | . | ? diamond |
| slash | / | diagonal of ய |
| zero | 0 | ழு bowl |
| one | 1 | ா stem |
| two | 2 | உ sweep and base bar |
| three | 3 | bowls of ரு |
| four | 4 | stem of அ, bar of ய |
| five | 5 | head of க, bowl of ரு |
| six | 6 | ன spiral |
| seven | 7 | head of ா, stem flare |
| eight | 8 | க loops |
| nine | 9 | ன spiral turned |
| colon | : | ? diamond |
| semicolon | ; | ? diamond |
| question | ? | traced, img05 line 2 |
| uni0964 | । | ா stem |
| uni0965 | ॥ | ா stem |
| uni200C | ‌ | blank by design |
| uni200D | ‍ | blank by design |
| uni20B9 | ₹ | head of ா, tail strokes |
| uni25CC | ◌ | ? diamonds |
| anusvara-tamil | ஂ | traced ring of ன் |
| aytham-tamil | ஃ | traced rings of க் and ன், thickened |
| a-tamil | அ | traced, img05 line 2 |
| aa-tamil | ஆ | அ + hook after ழு/ரு cradle |
| i-tamil | இ | curl after அ; outer arch after ி; lobes after ழு |
| ii-tamil | ஈ | ா stems/head; dots after ? diamond |
| u-tamil | உ | curl after அ; base bar of ய |
| uu-tamil | ஊ | உ + reduced ள |
| e-tamil | எ | ன spiral + ன head/stem |
| ee-tamil | ஏ | எ + diagonal foot of ர |
| ai-tamil | ஐ | curl after pulli ring; bowls after க |
| o-tamil | ஒ | ன spiral; hook after ழு |
| oo-tamil | ஓ | ஒ with closed lower curl |
| au-tamil | ஔ | ஒ + reduced ள |
| ka-tamil | க | traced, img05 line 2 |
| nga-tamil | ங | ய base bar/right stem; stems after ா; head after ா; bowl after ரு |
| ca-tamil | ச | த head/stem/loop; mid bar with flared end |
| ja-tamil | ஜ | curl after pulli ring, bowls after க/ழு |
| nya-tamil | ஞ | எ + ரு bowl/cradle |
| tta-tamil | ட | ய stem and base bar; flared end after ா head |
| nna-tamil | ண | ன spiral/loop, loop repeated, ன head/stem |
| ta-tamil | த | traced, img05 line 2 |
| na-tamil | ந | ரு head/stems + த tail |
| nnna-tamil | ன | traced, img05 line 2 |
| pa-tamil | ப | ய: second stem, base bar, right stem |
| ma-tamil | ம | ழு: stems, base bar, bowl |
| ya-tamil | ய | traced, img05 line 2 |
| ra-tamil | ர | ரு head/stems + foot after த tail |
| rra-tamil | ற | stems after ா; arch after ழு bowl; த tail |
| la-tamil | ல | ன spiral; bowl after ழு/க |
| lla-tamil | ள | ன spiral + ா |
| llla-tamil | ழ | ழு body + drawn foot (hook weight of ழு) |
| va-tamil | வ | ன spiral; ய base bar/right stem |
| sha-tamil | ஶ | bowls after க; stems/head after ா |
| ssa-tamil | ஷ | வ + drawn loop and slash |
| sa-tamil | ஸ | ன spiral; ா stem; ல bowl |
| ha-tamil | ஹ | வ + ற + த tail |
| aasign-tamil | ா | traced, img05 line 2 |
| isign-tamil | ி | ி arch, stem after ா |
| iisign-tamil | ீ | ீ arch and curl |
| usign-tamil | ு | head bar of ா, curl after அ |
| uusign-tamil | ூ | head bar of ா, curl, outer arch |
| esign-tamil | ெ | ன spiral + arch into ா foot (form of கதை: ஜெ in the ad) |
| eesign-tamil | ே | ன ring; upper curl after ீ |
| aisign-tamil | ை | ன spiral/loop + arch, stem foot |
| osign-tamil | ொ | ெ + ா |
| oosign-tamil | ோ | ே + ா |
| ausign-tamil | ௌ | ெ + ள |
| pulli-tamil | ் | traced ring of க் |
| om-tamil | ௐ | ஒ widened, small ம் |
| aulengthmark-tamil | ௗ | ள |
| zero-tamil | ௦ | ழு bowl |
| one-tamil | ௧ | க with open right bowl |
| two-tamil | ௨ | உ without the curl |
| three-tamil | ௩ | ந with base bar of ய |
| four-tamil | ௪ | ச, bar turned up into a stem |
| five-tamil | ௫ | ரு under a full outer bowl |
| six-tamil | ௬ | ச + two stems of ா |
| seven-tamil | ௭ | எ |
| eight-tamil | ௮ | அ without the curl |
| nine-tamil | ௯ | கூ, last stroke ending as a foot |
| ten-tamil | ௰ | ஶ bowls + ி arch |
| hundred-tamil | ௱ | ள without the curl |
| thousand-tamil | ௲ | சூ bowl + த tail |
| day-tamil | ௳ | வ, base bar only |
| month-tamil | ௴ | ம + raised day-mark |
| year-tamil | ௵ | வ inside a full outer bowl |
| debit-tamil | ௶ | ப + under-loop of து + drawn loop |
| credit-tamil | ௷ | எ + reduced day-mark |
| asabove-tamil | ௸ | ே outer arch, ன loop, ஷ slash |
| rupee-tamil | ௹ | ரூ + raised day-mark |
| number-tamil | ௺ | ந + raised day-mark |
| ka_pulli-tamil | க் | traced, img05 line 2 |
| ka_isign-tamil | கி | ka + ி |
| ka_iisign-tamil | கீ | ka + ீ |
| ka_usign-tamil | கு | ரு bowl and cradle |
| ka_uusign-tamil | கூ | ரு bowl and cradle |
| nga_pulli-tamil | ங் | nga + traced ring |
| nga_isign-tamil | ஙி | nga + ி |
| nga_iisign-tamil | ஙீ | nga + ீ |
| nga_usign-tamil | ஙு | right stem carried down; hook after ழு |
| nga_uusign-tamil | ஙூ | right stem carried down; hook after ழு |
| ca_pulli-tamil | ச் | ca + traced ring |
| ca_isign-tamil | சி | ca + ி |
| ca_iisign-tamil | சீ | ca + ீ |
| ca_usign-tamil | சு | ச bar + ா stem; ரு cradle |
| ca_uusign-tamil | சூ | ச bar + ா stem; ரு cradle |
| nya_pulli-tamil | ஞ் | nya + traced ring |
| nya_isign-tamil | ஞி | nya + ி |
| nya_iisign-tamil | ஞீ | nya + ீ |
| nya_usign-tamil | ஞு | த bowl swept under, bar, ய stem |
| nya_uusign-tamil | ஞூ | த bowl swept under, bar, ய stem |
| tta_pulli-tamil | ட் | ட + traced ring |
| tta_isign-tamil | டி | ட + drawn loop/slash |
| tta_iisign-tamil | டீ | ட + curl of ீ |
| tta_usign-tamil | டு | ா stem, ரு bowl, ி outer arch |
| tta_uusign-tamil | டூ | ா stem, ரு bowl, ீ curl |
| nna_pulli-tamil | ண் | nna + traced ring |
| nna_isign-tamil | ணி | nna + ி |
| nna_iisign-tamil | ணீ | nna + ீ |
| nna_usign-tamil | ணு | த bowl swept under, bar, ய stem |
| nna_uusign-tamil | ணூ | த bowl swept under, bar, ய stem |
| ta_pulli-tamil | த் | ta + traced ring |
| ta_isign-tamil | தி | ta + ி |
| ta_iisign-tamil | தீ | ta + ீ |
| ta_usign-tamil | து | த bowl swept under, bar, ய stem |
| ta_uusign-tamil | தூ | த bowl swept under, bar, ய stem |
| na_pulli-tamil | ந் | na + traced ring |
| na_isign-tamil | நி | na + ி |
| na_iisign-tamil | நீ | na + ீ |
| na_usign-tamil | நு | த bowl swept under, bar, ய stem |
| na_uusign-tamil | நூ | த bowl swept under, bar, ய stem |
| pa_pulli-tamil | ப் | pa + traced ring |
| pa_isign-tamil | பி | pa + ி |
| pa_iisign-tamil | பீ | pa + ீ |
| pa_usign-tamil | பு | right stem carried down; hook after ழு |
| pa_uusign-tamil | பூ | right stem carried down; hook after ழு |
| ma_pulli-tamil | ம் | ma + traced ring |
| ma_isign-tamil | மி | ma + ி |
| ma_iisign-tamil | மீ | ma + ீ |
| ma_usign-tamil | மு | ழு body and cradle |
| ma_uusign-tamil | மூ | ழு body and cradle |
| ya_pulli-tamil | ய் | ya + traced ring |
| ya_isign-tamil | யி | ya + ி |
| ya_iisign-tamil | யீ | ya + ீ |
| ya_usign-tamil | யு | right stem carried down; hook after ழு |
| ya_uusign-tamil | யூ | right stem carried down; hook after ழு |
| ra_pulli-tamil | ர் | ra + traced ring |
| ra_isign-tamil | ரி | ra + ி |
| ra_iisign-tamil | ரீ | ra + ீ |
| ra_usign-tamil | ரு | traced, img05 line 2 |
| ra_uusign-tamil | ரூ | ரு with closed hook |
| la_pulli-tamil | ல் | la + traced ring |
| la_isign-tamil | லி | la + ி |
| la_iisign-tamil | லீ | la + ீ |
| la_usign-tamil | லு | த bowl swept under, bar, ய stem |
| la_uusign-tamil | லூ | த bowl swept under, bar, ய stem |
| va_pulli-tamil | வ் | va + traced ring |
| va_isign-tamil | வி | va + ி |
| va_iisign-tamil | வீ | va + ீ |
| va_usign-tamil | வு | right stem carried down; hook after ழு |
| va_uusign-tamil | வூ | right stem carried down; hook after ழு |
| llla_pulli-tamil | ழ் | llla + traced ring |
| llla_isign-tamil | ழி | llla + ி |
| llla_iisign-tamil | ழீ | llla + ீ |
| llla_usign-tamil | ழு | traced, img05 line 2 |
| llla_uusign-tamil | ழூ | ழு with closed hook |
| lla_pulli-tamil | ள் | lla + traced ring |
| lla_isign-tamil | ளி | lla + ி |
| lla_iisign-tamil | ளீ | lla + ீ |
| lla_usign-tamil | ளு | ரு bowl and cradle |
| lla_uusign-tamil | ளூ | ரு bowl and cradle |
| rra_pulli-tamil | ற் | rra + traced ring |
| rra_isign-tamil | றி | rra + ி |
| rra_iisign-tamil | றீ | rra + ீ |
| rra_usign-tamil | று | த bowl swept under, bar, ய stem |
| rra_uusign-tamil | றூ | த bowl swept under, bar, ய stem |
| nnna_pulli-tamil | ன் | traced, img05 line 2 |
| nnna_isign-tamil | னி | nnna + ி |
| nnna_iisign-tamil | னீ | nnna + ீ |
| nnna_usign-tamil | னு | த bowl swept under, bar, ய stem |
| nnna_uusign-tamil | னூ | த bowl swept under, bar, ய stem |
| ja_pulli-tamil | ஜ் | ja + traced ring |
| ja_isign-tamil | ஜி | ja + ி |
| ja_iisign-tamil | ஜீ | ja + ீ |
| ja_usign-tamil | ஜு | ஜ + ு |
| ja_uusign-tamil | ஜூ | ஜ + ூ |
| sha_pulli-tamil | ஶ் | sha + traced ring |
| sha_isign-tamil | ஶி | sha + ி |
| sha_iisign-tamil | ஶீ | sha + ீ |
| sha_usign-tamil | ஶு | ஶ + ு |
| sha_uusign-tamil | ஶூ | ஶ + ூ |
| ssa_pulli-tamil | ஷ் | ssa + traced ring |
| ssa_isign-tamil | ஷி | ssa + ி |
| ssa_iisign-tamil | ஷீ | ssa + ீ |
| ssa_usign-tamil | ஷு | ஷ + ு |
| ssa_uusign-tamil | ஷூ | ஷ + ூ |
| sa_pulli-tamil | ஸ் | sa + traced ring |
| sa_isign-tamil | ஸி | sa + ி |
| sa_iisign-tamil | ஸீ | sa + ீ |
| sa_usign-tamil | ஸு | ஸ + ு |
| sa_uusign-tamil | ஸூ | ஸ + ூ |
| ha_pulli-tamil | ஹ் | ha + traced ring |
| ha_isign-tamil | ஹி | ha + ி |
| ha_iisign-tamil | ஹீ | ha + ீ |
| ha_usign-tamil | ஹு | ஹ + ு |
| ha_uusign-tamil | ஹூ | ஹ + ூ |
| ka_ssa-tamil | க்ஷ | க/ச + ஷ joined by the mid bar |
| ka_ssa_pulli-tamil | க்ஷ் | ka_ssa + traced ring |
| ka_ssa_isign-tamil | க்ஷி | ka_ssa + ி |
| ka_ssa_iisign-tamil | க்ஷீ | ka_ssa + ீ |
| ka_ssa_usign-tamil | க்ஷு | க்ஷ + ு |
| ka_ssa_uusign-tamil | க்ஷூ | க்ஷ + ூ |
| shri-tamil | ஸ்ரீ | ய/ா stems, ரு cradle, ீ; topology of the ad |
| nna_aasign-tamil.old | ணா | ண + ரு cradle; notch as in சரவணா |
| rra_aasign-tamil.old | றா | ற + ரு cradle, notch as in ணா |
| nnna_aasign-tamil.old | னா | ன + ரு cradle; notch as in மனோரமா |
| nna_aisign-tamil.old | ணை | curl after அ, diagonal; ண |
| la_aisign-tamil.old | லை | curl after அ, diagonal; ல; topology of பாலையா |
| lla_aisign-tamil.old | ளை | curl after அ, diagonal; ள |
| nnna_aisign-tamil.old | னை | curl after அ, diagonal; ன; topology of சென்னை |
| aasign-tamil.alt1 |  | traced, img05 line 2, occurrence 1 |
| aasign-tamil.alt2 |  | traced, img05 line 2, occurrence 2 |
| aasign-tamil.alt3 |  | traced, img05 line 2, occurrence 3 |
| ka-tamil.alt1 |  | traced, img05 line 2, occurrence 1 |
| ka-tamil.alt2 |  | traced, img05 line 2, occurrence 2 |

## Stroke medians per family
```
traced  p10 66  median 94  p90 120
drawn   p10 72  median 92  p90 112
lightest [('ca_usign-tamil', 86), ('ca-tamil', 86), ('month-tamil', 88), ('ca_isign-tamil', 88), ('four-tamil', 88), ('isign-tamil', 88), ('llla-tamil', 88), ('llla_isign-tamil', 88)]
heaviest [('zero-tamil', 97), ('va-tamil', 97), ('aa-tamil', 98), ('tta-tamil', 98), ('ya_isign-tamil', 106), ('ya_iisign-tamil', 108), ('ya_uusign-tamil', 108), ('ya_usign-tamil', 112)]
family medians (* = traced); band 86.5-101.5
aa           n=1 median  97.6  
ai           n=1 median  91.9  
aisign       n=1 median  91.9  
asabove      n=1 median  93.6  
au           n=1 median  92.0  
aulengthmark n=1 median  95.9  
ausign       n=1 median  93.9  
aytham       n=1 median  90.3  
ca           n=5 median  88.0  {'ca': 86, 'ca_usign': 86}
credit       n=1 median  89.6  
day          n=1 median  95.1  
debit        n=1 median  91.2  
e            n=1 median  95.9  
ee           n=1 median  92.7  
eesign       n=1 median  91.9  
eight        n=1 median  92.0  
esign        n=1 median  92.0  
five         n=1 median  95.9  
four         n=1 median  88.0  
ha           n=5 median  92.0  
hundred      n=1 median  91.1  
i            n=1 median  90.3  
ii           n=1 median  92.0  
iisign       n=1 median  90.3  
isign        n=1 median  88.0  
ja           n=5 median  90.3  
ka           n=5 median  92.0  
ka_ssa       n=5 median  91.1  
la           n=6 median  92.0  
lla          n=6 median  94.4  
llla         n=5 median  88.0  
ma           n=5 median  91.9  
month        n=1 median  87.9  
na           n=5 median  92.0  
nga          n=5 median  96.0  
nine         n=1 median  91.2  
nna          n=7 median  91.1  
nnna         n=7 median  92.0  
number       n=1 median  89.5  
nya          n=5 median  92.0  
o            n=1 median  92.0  
om           n=1 median  91.9  
one          n=1 median  90.3  
oo           n=1 median  92.0  
oosign       n=1 median  92.8  
osign        n=1 median  95.1  
pa           n=5 median  92.8  
ra           n=5 median  92.0  
rra          n=6 median  88.8  
rupee        n=1 median  88.8  
sa           n=5 median  92.0  
seven        n=1 median  95.2  
sha          n=5 median  94.4  
shri         n=1 median  94.4  
six          n=1 median  91.2  
ssa          n=5 median  91.9  
ta           n=5 median  89.5  
ten          n=1 median  96.0  
thousand     n=1 median  89.6  
three        n=1 median  96.0  
tta          n=5 median  92.0  
two          n=1 median  96.7  
u            n=1 median  92.7  
usign        n=1 median  91.9  
uu           n=1 median  93.5  
uusign       n=1 median  91.9  
va           n=5 median  95.9  
ya           n=5 median 108.0 OUT {'ya_iisign': 108, 'ya_isign': 106, 'ya_usign': 112, 'ya_uusign': 108, 'ya*': 116}
year         n=1 median  94.3  
zero         n=1 median  96.7  
aasign       n=1 median  96.0  
a            n=1 median 102.3 OUT {'a*': 102}
```
