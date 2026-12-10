# Test 09 — Results: inherited body traits in the village

150 villages (BM, BO, MO, NO, MIX × LOOP/OPEN × 15 seeds), 3,000 ticks, new layout every 500 ticks, Test-08 rules (homeostasis is the only built-in objective; optional gated breeding; natural selection). Numbers come from `code/village09.py` + `analysis.py`. Protocol: README.md. Unit = village (n = 15). BM = BODY+MIND, BO = BODY-only, MO = MIND-only, NO = NONE.

## Plain verdicts
**1. Do inherited bodies help after world changes (unlike the stale map)? Not specifically after changes.**
Newborn survival to age 100 for births within 150 ticks of a layout change: BM 0.857 vs MO 0.865 (Holm p = 0.95); BO 0.812 vs NO 0.737 (Holm p = 0.42). Neither pre-specified body contrast is significant. In an exploratory look, an inherited body did help blank-minded newborns in general (all births: BO 0.828 vs NO 0.740, uncorrected p = 0.003; settled periods 0.845 vs 0.729, p = 0.002), but the advantage was no bigger right after a change (gap 0.075) than in settled periods (0.116). With a full mind the body added little (all births BM 0.864 vs MO 0.830, p = 0.19). The *mind* effect after changes was the significant one: MO 0.865 vs NO 0.737 (Holm p = 0.018) — so a full inherited mind (map included) did not hurt after changes here either.

**2. Do body traits climb? Yes for some genes, and part of it is survival filtering that happens even when bodies are not inherited.**
Mean gene value of the living at tick 3000 vs the founders' 0.50 (BODY+MIND / BODY-only, LOOP villages): **metabolic efficiency 0.669 / 0.697** (Holm p = 0.0077 / 0.0043), **sensing 0.643 / 0.623** (Holm 0.016 / 0.040), **speed 0.356 / 0.379** (Holm 0.024 / 0.051), heart 0.401 / 0.389 (Holm 0.36 / 0.086), reserve 0.468 / 0.486 (Holm 0.55 / 0.93). I.e. villages drifted toward efficient, far-sensing, slow bodies — the direction the calibration pilot predicted (README). But villages whose bodies were NOT inherited (random body each birth) showed a similar filter: sense 0.61 / 0.62, speed 0.38 / 0.43, metab 0.58 / 0.55 (living at end vs 0.5, exploratory, p ≤ 0.048 for most). The extra push from inheritance is clearest for metabolism (BO 0.697 vs NO 0.546, p = 0.007; BM 0.669 vs MO 0.576, p = 0.12; exploratory); for sense and speed inheritance added little.
Population in the last third vs the first third (ratio of mean population): **BM 1.18** (8.5 → 10.0 living; it grew), BO 0.87, MO 0.90, NO 0.82. BM vs BO: Holm p = 0.046; BM vs MO: Holm p = 0.093; BO vs NO: Holm p = 1.0; MO vs NO: Holm p = 1.0. Newborn survival in the last vs first third did not change significantly in any design (all Holm p = 1.0).

**3. Does BODY+MIND beat each alone? Nominally yes, not significantly. Do body-inheriting families dominate a mixed village? Leaning yes, not significant.**
Mean population over the run: BM 8.73 vs BO 7.37 (raw p = 0.075, Holm 0.41) and vs MO 7.37 (raw p = 0.068, Holm 0.41) (BO and MO happen to be 7.371 and 7.370). In MIX-loop villages the living at tick 3000 were 40% BODY+MIND, 23% BODY-only, 15% MIND-only, 22% NONE; body-inheriting families (BM+BO) 64% vs 50% chance (p = 0.25, Holm 0.99), BM 40% vs 25% chance (p = 0.36). MIX-open: n = 7 villages alive, nothing to conclude.

**4. Does the loop still matter when bodies are inherited? Yes, strongly.**
Mean population, loop vs no-loop: BM 8.73 vs 1.99, BO 7.37 vs 1.68, MO 7.37 vs 1.71, NO 6.50 vs 1.79, MIX 6.75 vs 2.19 (each Holm p ≤ 8.2e-5). Newborn survival to 100: BM 0.86 vs 0.44, BO 0.83 vs 0.48, MO 0.83 vs 0.49, NO 0.74 vs 0.49, MIX 0.78 vs 0.52 (Holm p ≤ 0.0067). Recovery after a change (pop at +200 ÷ pop at the change): loop ≈ 1.0 vs no-loop 0.63–0.85 (significant for BM, BO, MO, NO; MIX n.s., Holm 0.79). Open-loop villages: 12/15 (BM), 11/15 (BO), 12/15 (MO), 13/15 (NO), 8/15 (MIX) went extinct, median extinction tick 826–1,411. A body does not substitute for learning, but note the open-loop villages lasted longer than in Test 08 (every one extinct by tick ~1,450 there) — see caveat 1.

## Descriptive table
{{DESC}}

Gene means of the living at the end are in `stats.json` (`descriptive.*.end_traits`); trait/gene–offspring Spearman correlations among mature creatures (descriptive) are in `stats.json` (`selection`): in all four LOOP designs metabolism and sensing correlate positively with the number of offspring (ρ ≈ +0.09 to +0.19), speed and heart negatively (ρ ≈ −0.04 to −0.19), reserve between −0.02 and +0.10.

## Pre-specified tests (Holm within each family; nan = quantity undefined)
### Q1 — body/mind effects on newborn survival after world changes (LOOP)
{{Q1}}
### Q2a — trait means of the living at the end vs founders (LOOP, body-inheriting designs)
{{Q2a}}
### Q2b — population last third ÷ first third
{{Q2b}}
### Q2c — newborn survival, last third births vs first third births
{{Q2c}}
### Q3 — BODY+MIND vs each alone; mixed village shares
{{Q3}}
### Q4 — loop vs no-loop
{{Q4}}

## Exploratory (uncorrected)
{{EX}}

Charts: `chart_traits.png` (gene means of the living over time, layout changes marked), `chart_population.png` (population over time by condition, loop and open-loop; MIX shares), `chart_loop_vs_noloop.png` (loop vs no-loop per design).

## Caveats
1. **Baseline economy changed.** The body module rescales net energy and damage each step, so even a neutral body is not the Test-08 creature, and the mean multipliers are not exactly 1. Do not compare absolute populations or extinction times with Test 08 (e.g. open-loop villages lasted longer here); compare within Test 09.
2. **Trade-offs are not balanced** (pilot in README): high metabolism, reserve and sensing were net-beneficial at the extreme, high speed and heart net-costly. So gene "climb" is largely selection in the direction of the cheap/benefit-heavy genes, and it appears partly even without inheritance (random-body villages show survival filtering among the living).
3. Inheritance is not isolated from survival filtering by design: "living at the end" mixes who is born with who survives. The clean inheritance contrasts are BM vs MO and BO vs NO (end-gene tests above, uncorrected).
4. Bodies stay fixed in a life; the speed gene's extra cell skips environmental effects of the intermediate cell; there is no aging; breeding is rule-based, not learned; creatures do not seek mates.
5. With 15 villages per cell only large effects survive Holm correction; the BM population advantage (+18% growth vs −10–18% decline) is suggestive, with Holm p between 0.046 and 0.41 depending on the contrast.
6. The Test 07-style generational version was not run.

## Files
`raw_body.json` · `stats.json` · `analysis.py` · `make_results.py` · `code/` · `chart_traits.png` · `chart_population.png` · `chart_loop_vs_noloop.png`
