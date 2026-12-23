import sys,json,re; sys.path.insert(0,'draw'); import all as A, ufoLib2
f=ufoLib2.Font.open('../../sources/Sathiyam-Text.ufo'); old=open('REPORT_phase1.md').read()
tab=open('overlays/table.txt').read(); ds=open('proofs/e_instance_distances.txt').read(); asm=open('crops/assemble.log').read()
kv=sorted(f.kerning.values()); big=[v for v in kv if abs(v)>80]
src='\n'.join(f'| {n} | {A.ALL[n]["src"]} |' for n in [e['name'] for e in json.load(open('../../sources/glyphset.json'))] if n in A.ALL)
cuts={s:[n for n in f.keys() if re.search(r'-tamil(\.old)?\.'+s+'$|^[a-z]+\.'+s+'$',n)] for s in('small','bold','pictures')}
new=f'''# Sathiyam Text report

Phase 2 (clean master) first; the phase 1 trace report follows as an appendix. Where they disagree, phase 2 is current.

Rebuild from work/text: `python3 build_ufo.py` (traces, about 10 min) -> `python3 assemble.py` (UFO, spacing, sources/features_text.fea) -> `python tools/build.py text --strict-coverage` -> `python3 draw/proofs.py`. Drawing models: `draw/letters.py` (cast letters), `draw/all.py` (everything else), `draw/kit.py` (stroke engine), `draw/master.py` (spacing and kerning).

## 1. Default design

Every default glyph is now drawn, not traced: a centre line through a few points (Hobby splines), expanded with the measured stroke (vertical 100, horizontal 105 units, v/h 0.95), round terminals, and softened by a 15 unit blur so joins fillet like brush ink. Shared parts are shared code: one bowl (`spiral`), one head stroke with the measured 3% rise, one pulli ring, one i-sign and one ii-sign per attachment type. Weight is reduced 5-14% only in dense letters (a, aa, i, ja, u, uu, ai, o, oo, au, om, pulli ring) and 20-44% in the miniature parts of uu, om, month, rupee, number.

Distance of the clean glyph from each cast-line scan instance (mean boundary distance in font units after translation; 16.3 u = 1 px), against how much the instances differ from each other:

```
{ds}```

13 of these have two or more cast instances. In 12 of them the clean glyph is closer to the instances than they are to each other; `e` is the exception (17.8 against 16.1), and `ca` is a near tie (14.7 against 14.8). Letters with one instance have no variation band to test against. esign, la_isign and pa_isign are deliberately far from their only source, because that source (05-films-b, 05-chennai) is wider than the cast lines and was narrowed to cast proportions.

Limits of this test: instances were aligned by translation only, and I placed the centre lines by reading the same averaged traces.

## 2. Coverage

231 of 231 glyphs, none empty except space, ZWNJ and ZWJ. `coverage_test.py text`: 744/744. No overlaps left after build; the compiled outlines match the UFO (`ttfcheck.py`).

- Old forms: naa uses the NOTCHED construction (hook curl on the right, sweep under), because the only cast-line specimen of this family, naa in Manorama (nnna_aasign.old), is notched. The un-notched naa of 05-films-b is kept as `nna_aasign-tamil.old.alt1`. raa is derived from the same hook; nnai, llai and nnnai from the head of lai.
- ka_ssa is a true conjunct in the master (no source for it; structure from the reference). In ss02 the lettered line uses the as-lettered k + ssa drawing, and any other ka_ssa decomposes to ka_pulli + ssa.
- `.small` (ss04), `.bold` (ss05) and `.pictures` (ss06) are PARTIAL cuts: only the glyphs lettered in the ad exist ({len(cuts['small'])}, {len(cuts['bold'])} and {len(cuts['pictures'])} glyphs). Everything else falls back to the master, so mixed text shows two weights (proof g). Small: {', '.join(sorted(cuts['small']))}. Bold: {', '.join(sorted(cuts['bold']))}. Pictures: {', '.join(sorted(cuts['pictures']))}.

## 3. Spacing

```
{asm}```

Side bearing = 53.5 - 0.6 x (mean open white on that side), fitted to 46 cast-line letter pairs. The residual (33 u, 2 px) is the lettering's own unevenness. Word space from the median lettered word gap; eight gaps ranging 165-608 u, so it is only a central value.

Kerning is class based: {len(kv)} class pairs, {kv[0]} to {kv[-1]} u. {len(big)} class pairs exceed 80 u, nearly all where the long left tail of ta, ra or rra meets a descender on the previous letter (for example vuu + ta, 257 u). The overlap is real, but those gaps are visibly wide; a short-tail alternate would be the better fix. The hand spacing of the ad lines lives only in ss02 `pos` rules.

## 4. Line scores

Feature strings: 02 and 05-films-a `ss02,ss06`; 03-5 and 03-6 `ss02,ss04`; 03-7 `ss02,ss05`; all others `ss02`.

```
{tab}```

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
{src}

---

# Appendix: phase 1 trace report

'''
open('REPORT.md','w').write(new+old); print(len(kv),len(big),{k:len(v) for k,v in cuts.items()})
