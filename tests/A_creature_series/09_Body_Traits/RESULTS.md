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
| Design | mean pop | pop 1st third → last third | extinct | median extinct tick | births/village | newborn surv→100 (settled / fresh) | recovery | never reproduced (mature) |
|---|---|---|---|---|---|---|---|---|
| BM-LOOP | 8.73 | 8.5 → 10.0 | 0/15 | – | 38.1 | 0.87 / 0.86 | 1.05 | 210/664 (0.32) |
| BM-OPEN | 1.99 | 4.3 → 0.6 | 12/15 | 1290 | 3.7 | 0.53 / 0.43 | 0.69 | 131/216 (0.61) |
| BO-LOOP | 7.37 | 8.4 → 7.2 | 0/15 | – | 23.3 | 0.84 / 0.81 | 0.98 | 187/465 (0.40) |
| BO-OPEN | 1.68 | 4.0 → 0.4 | 11/15 | 826 | 3.7 | 0.62 / 0.45 | 0.63 | 123/211 (0.58) |
| MO-LOOP | 7.37 | 8.1 → 6.9 | 0/15 | – | 29.9 | 0.81 / 0.86 | 1.00 | 192/551 (0.35) |
| MO-OPEN | 1.71 | 4.4 → 0.2 | 12/15 | 1050 | 3.9 | 0.63 / 0.46 | 0.77 | 128/219 (0.58) |
| NO-LOOP | 6.50 | 7.6 → 6.2 | 0/15 | – | 21.7 | 0.73 / 0.74 | 1.03 | 181/428 (0.42) |
| NO-OPEN | 1.79 | 4.3 → 0.3 | 13/15 | 1411 | 4.1 | 0.54 / 0.49 | 0.85 | 129/219 (0.59) |
| MIX-LOOP | 6.75 | 8.0 → 6.2 | 0/15 | – | 24.3 | 0.73 / 0.83 | 0.97 | 184/477 (0.39) |
| MIX-OPEN | 2.19 | 4.6 → 0.9 | 8/15 | 1028 | 5.4 | 0.63 / 0.43 | 0.83 | 129/231 (0.56) |

Gene means of the living at the end are in `stats.json` (`descriptive.*.end_traits`); trait/gene–offspring Spearman correlations among mature creatures (descriptive) are in `stats.json` (`selection`): in all four LOOP designs metabolism and sensing correlate positively with the number of offspring (ρ ≈ +0.09 to +0.19), speed and heart negatively (ρ ≈ −0.04 to −0.19), reserve between −0.02 and +0.10.

## Pre-specified tests (Holm within each family; nan = quantity undefined)
### Q1 — body/mind effects on newborn survival after world changes (LOOP)
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| Q1 fresh-period newborn survival: BM vs MO (body effect | full mind) | 0.86 | 0.86 | 15/15 | 0.95 | **0.95** |
| Q1 fresh-period newborn survival: BO vs NO (body effect | blank mind) | 0.81 | 0.74 | 15/14 | 0.14 | **0.42** |
| Q1 fresh-period newborn survival: BM vs BO (mind effect | inherited body) | 0.86 | 0.81 | 15/15 | 0.43 | **0.86** |
| Q1 fresh-period newborn survival: MO vs NO (mind effect | random body) | 0.86 | 0.74 | 15/14 | 0.0044 | **0.018** |
### Q2a — trait means of the living at the end vs founders (LOOP, body-inheriting designs)
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| Q2a BM-LOOP: metab gene, living at end vs founders' mean | 0.67 | 0.5 | 15 | 8.5e-04 | **0.0077** |
| Q2a BM-LOOP: reserve gene, living at end vs founders' mean | 0.47 | 0.5 | 15 | 0.28 | **0.55** |
| Q2a BM-LOOP: heart gene, living at end vs founders' mean | 0.4 | 0.5 | 15 | 0.12 | **0.36** |
| Q2a BM-LOOP: speed gene, living at end vs founders' mean | 0.36 | 0.5 | 15 | 0.0034 | **0.023** |
| Q2a BM-LOOP: sense gene, living at end vs founders' mean | 0.64 | 0.5 | 15 | 0.002 | **0.016** |
| Q2a BO-LOOP: metab gene, living at end vs founders' mean | 0.7 | 0.5 | 15 | 4.3e-04 | **0.0043** |
| Q2a BO-LOOP: reserve gene, living at end vs founders' mean | 0.49 | 0.5 | 15 | 0.93 | **0.93** |
| Q2a BO-LOOP: heart gene, living at end vs founders' mean | 0.39 | 0.5 | 15 | 0.022 | **0.086** |
| Q2a BO-LOOP: speed gene, living at end vs founders' mean | 0.38 | 0.5 | 15 | 0.01 | **0.051** |
| Q2a BO-LOOP: sense gene, living at end vs founders' mean | 0.62 | 0.5 | 15 | 0.0067 | **0.04** |
### Q2b — population last third ÷ first third
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| Q2b population last third / first third: BM vs MO (body effect | full mind) | 1.2 | 0.89 | 15/15 | 0.031 | **0.093** |
| Q2b population last third / first third: BO vs NO (body effect | blank mind) | 0.87 | 0.81 | 15/15 | 0.65 | **1** |
| Q2b population last third / first third: BM vs BO (mind effect | inherited body) | 1.2 | 0.87 | 15/15 | 0.011 | **0.046** |
| Q2b population last third / first third: MO vs NO (mind effect | random body) | 0.89 | 0.81 | 15/15 | 0.93 | **1** |
### Q2c — newborn survival, last third births vs first third births
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| Q2c BM-LOOP newborn survival, births in last third vs first third | 0.85 | 0.83 | 15 | 0.53 | **1** |
| Q2c BO-LOOP newborn survival, births in last third vs first third | 0.84 | 0.78 | 14 | 0.27 | **1** |
| Q2c MO-LOOP newborn survival, births in last third vs first third | 0.82 | 0.83 | 13 | 0.84 | **1** |
| Q2c NO-LOOP newborn survival, births in last third vs first third | 0.76 | 0.73 | 13 | 0.58 | **1** |
### Q3 — BODY+MIND vs each alone; mixed village shares
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| Q3 mean population: BM vs BO | 8.7 | 7.4 | 15/15 | 0.074 | **0.41** |
| Q3 mean population: BM vs MO | 8.7 | 7.4 | 15/15 | 0.068 | **0.41** |
| Q3 MIX-LOOP: end share of body-inheriting families (BM+BO) vs 1/2 | 0.64 | 0.5 | 15 | 0.25 | **0.99** |
| Q3 MIX-LOOP: end share of BODY+MIND vs 1/4 | 0.4 | 0.25 | 15 | 0.36 | **1** |
| Q3 MIX-OPEN: end share of body-inheriting families (BM+BO) vs 1/2 | 0.64 | 0.5 | 7 | 0.69 | **1** |
| Q3 MIX-OPEN: end share of BODY+MIND vs 1/4 | 0.21 | 0.25 | 7 | 0.77 | **1** |
### Q4 — loop vs no-loop
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| Q4 BM: LOOP vs OPEN mean population | 8.7 | 2 | 15/15 | 3.4e-06 | **5.1e-05** |
| Q4 BM: LOOP vs OPEN newborn survival to 100 | 0.86 | 0.44 | 15/15 | 2.3e-04 | **0.0016** |
| Q4 BM: LOOP vs OPEN recovery ratio (+200/at change) | 1.1 | 0.69 | 15/15 | 3.1e-04 | **0.0018** |
| Q4 BO: LOOP vs OPEN mean population | 7.4 | 1.7 | 15/15 | 3.4e-06 | **5.1e-05** |
| Q4 BO: LOOP vs OPEN newborn survival to 100 | 0.83 | 0.48 | 15/15 | 9.2e-05 | **9.2e-04** |
| Q4 BO: LOOP vs OPEN recovery ratio (+200/at change) | 0.98 | 0.63 | 15/14 | 0.0012 | **0.0049** |
| Q4 MO: LOOP vs OPEN mean population | 7.4 | 1.7 | 15/15 | 3.4e-06 | **5.1e-05** |
| Q4 MO: LOOP vs OPEN newborn survival to 100 | 0.83 | 0.49 | 15/15 | 2.0e-04 | **0.0016** |
| Q4 MO: LOOP vs OPEN recovery ratio (+200/at change) | 1 | 0.77 | 15/13 | 0.0065 | **0.013** |
| Q4 NO: LOOP vs OPEN mean population | 6.5 | 1.8 | 15/15 | 3.4e-06 | **5.1e-05** |
| Q4 NO: LOOP vs OPEN newborn survival to 100 | 0.74 | 0.49 | 15/15 | 1.5e-04 | **0.0013** |
| Q4 NO: LOOP vs OPEN recovery ratio (+200/at change) | 1 | 0.85 | 15/13 | 8.8e-04 | **0.0044** |
| Q4 MIX: LOOP vs OPEN mean population | 6.8 | 2.2 | 15/15 | 7.5e-06 | **8.2e-05** |
| Q4 MIX: LOOP vs OPEN newborn survival to 100 | 0.78 | 0.52 | 15/15 | 0.0022 | **0.0067** |
| Q4 MIX: LOOP vs OPEN recovery ratio (+200/at change) | 0.97 | 0.83 | 15/14 | 0.79 | **0.79** |

## Exploratory (uncorrected)
| Test | Mean 1 | Mean 2 | n | raw p | 
|---|---|---|---|---|
| settled-period newborn survival: BM vs MO (body effect | full mind) | 0.87 | 0.81 | 15/15 | 0.1 |
| newborn survival, all births: BM vs MO (body effect | full mind) | 0.86 | 0.83 | 15/15 | 0.19 |
| mean population: BM vs MO (body effect | full mind) | 8.7 | 7.4 | 15/15 | 0.068 |
| settled-period newborn survival: BO vs NO (body effect | blank mind) | 0.84 | 0.73 | 15/15 | 0.0021 |
| newborn survival, all births: BO vs NO (body effect | blank mind) | 0.83 | 0.74 | 15/15 | 0.003 |
| mean population: BO vs NO (body effect | blank mind) | 7.4 | 6.5 | 15/15 | 0.068 |
| settled-period newborn survival: BM vs BO (mind effect | inherited body) | 0.87 | 0.84 | 15/15 | 0.25 |
| newborn survival, all births: BM vs BO (mind effect | inherited body) | 0.86 | 0.83 | 15/15 | 0.097 |
| mean population: BM vs BO (mind effect | inherited body) | 8.7 | 7.4 | 15/15 | 0.074 |
| settled-period newborn survival: MO vs NO (mind effect | random body) | 0.81 | 0.73 | 15/15 | 0.056 |
| newborn survival, all births: MO vs NO (mind effect | random body) | 0.83 | 0.74 | 15/15 | 0.0084 |
| mean population: MO vs NO (mind effect | random body) | 7.4 | 6.5 | 15/15 | 0.12 |
| MO-LOOP (body NOT inherited): metab gene of the living at end vs 0.5 (survival selection only) | 0.58 | 0.5 | 15 | 0.022 |
| MO-LOOP (body NOT inherited): reserve gene of the living at end vs 0.5 (survival selection only) | 0.55 | 0.5 | 15 | 0.055 |
| MO-LOOP (body NOT inherited): heart gene of the living at end vs 0.5 (survival selection only) | 0.51 | 0.5 | 15 | 0.93 |
| MO-LOOP (body NOT inherited): speed gene of the living at end vs 0.5 (survival selection only) | 0.38 | 0.5 | 15 | 8.5e-04 |
| MO-LOOP (body NOT inherited): sense gene of the living at end vs 0.5 (survival selection only) | 0.61 | 0.5 | 15 | 6.1e-04 |
| NO-LOOP (body NOT inherited): metab gene of the living at end vs 0.5 (survival selection only) | 0.55 | 0.5 | 15 | 0.048 |
| NO-LOOP (body NOT inherited): reserve gene of the living at end vs 0.5 (survival selection only) | 0.54 | 0.5 | 15 | 0.23 |
| NO-LOOP (body NOT inherited): heart gene of the living at end vs 0.5 (survival selection only) | 0.49 | 0.5 | 15 | 0.49 |
| NO-LOOP (body NOT inherited): speed gene of the living at end vs 0.5 (survival selection only) | 0.43 | 0.5 | 15 | 0.0067 |
| NO-LOOP (body NOT inherited): sense gene of the living at end vs 0.5 (survival selection only) | 0.62 | 0.5 | 15 | 1.2e-04 |
| BM-LOOP: metab gene, first-third mean of living vs last-third mean of living (paired) | 0.55 | 0.66 | 15 | 8.5e-04 |
| BM-LOOP: reserve gene, first-third mean of living vs last-third mean of living (paired) | 0.5 | 0.48 | 15 | 0.68 |
| BM-LOOP: heart gene, first-third mean of living vs last-third mean of living (paired) | 0.47 | 0.41 | 15 | 0.19 |
| BM-LOOP: speed gene, first-third mean of living vs last-third mean of living (paired) | 0.43 | 0.37 | 15 | 0.055 |
| BM-LOOP: sense gene, first-third mean of living vs last-third mean of living (paired) | 0.56 | 0.64 | 15 | 0.0043 |
| BO-LOOP: metab gene, first-third mean of living vs last-third mean of living (paired) | 0.57 | 0.69 | 15 | 0.002 |
| BO-LOOP: reserve gene, first-third mean of living vs last-third mean of living (paired) | 0.51 | 0.48 | 15 | 0.39 |
| BO-LOOP: heart gene, first-third mean of living vs last-third mean of living (paired) | 0.43 | 0.38 | 15 | 0.083 |
| BO-LOOP: speed gene, first-third mean of living vs last-third mean of living (paired) | 0.44 | 0.38 | 15 | 0.022 |
| BO-LOOP: sense gene, first-third mean of living vs last-third mean of living (paired) | 0.55 | 0.62 | 15 | 0.022 |
| END GENE inheritance effect: BM-LOOP vs MO-LOOP, metab gene of the living at end (inherited body vs random-body survival filtering) | 0.67 | 0.58 | 15/15 | 0.11 |
| END GENE inheritance effect: BM-LOOP vs MO-LOOP, reserve gene of the living at end (inherited body vs random-body survival filtering) | 0.47 | 0.55 | 15/15 | 0.051 |
| END GENE inheritance effect: BM-LOOP vs MO-LOOP, heart gene of the living at end (inherited body vs random-body survival filtering) | 0.4 | 0.51 | 15/15 | 0.2 |
| END GENE inheritance effect: BM-LOOP vs MO-LOOP, speed gene of the living at end (inherited body vs random-body survival filtering) | 0.36 | 0.38 | 15/15 | 0.3 |
| END GENE inheritance effect: BM-LOOP vs MO-LOOP, sense gene of the living at end (inherited body vs random-body survival filtering) | 0.64 | 0.61 | 15/15 | 0.17 |
| END GENE inheritance effect: BO-LOOP vs NO-LOOP, metab gene of the living at end (inherited body vs random-body survival filtering) | 0.7 | 0.55 | 15/15 | 0.007 |
| END GENE inheritance effect: BO-LOOP vs NO-LOOP, reserve gene of the living at end (inherited body vs random-body survival filtering) | 0.49 | 0.54 | 15/15 | 0.56 |
| END GENE inheritance effect: BO-LOOP vs NO-LOOP, heart gene of the living at end (inherited body vs random-body survival filtering) | 0.39 | 0.49 | 15/15 | 0.081 |
| END GENE inheritance effect: BO-LOOP vs NO-LOOP, speed gene of the living at end (inherited body vs random-body survival filtering) | 0.38 | 0.43 | 15/15 | 0.21 |
| END GENE inheritance effect: BO-LOOP vs NO-LOOP, sense gene of the living at end (inherited body vs random-body survival filtering) | 0.62 | 0.62 | 15/15 | 0.65 |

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
