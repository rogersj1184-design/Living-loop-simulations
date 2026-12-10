# Test 08 — Results: the Village (natural selection, optional reproduction, inheritance level × loop)

120 villages (4 inheritance designs × loop/open-loop × 15 seeds), 3,000 ticks, world re-randomised every 500 ticks. All numbers are produced by `code/village.py` + `analysis.py`. Protocol and rules (homeostasis is the only built-in objective; no fitness function; no chosen parents; breeding is an optional, gated behaviour): README.md. Unit of analysis = village (n = 15).

## Plain-language answers
1. **Loop vs no-loop: the loop is essential.** Every one of the 60 open-loop villages went extinct (median extinction tick 350 FULL, 467 TRAITS, 583 NONE, 708 MIX; 9/15 FULL, 9/15 TRAITS, 6/15 NONE and 5/15 MIX open-loop villages were already extinct before the first layout change at tick 500). Mean population over the run: loop 6.9 / 5.9 / 5.1 / 6.2 (FULL / TRAITS / NONE / MIX) vs open-loop 0.75 / 0.84 / 0.91 / 0.97 — Holm p = 4.1e-5 for each of the four. A frozen creature's inherited map goes stale as food patches deplete and regrow elsewhere, and it cannot update it. Recovery after a world change and newborn survival could only be compared on the few open-loop villages still alive (n shown in the tables); there FULL recovery ratio was 0.99 vs 0.25 (Holm p = 0.039, n = 15/6) and TRAITS newborn survival 0.77 vs 0.45 (Holm p = 0.0085); the rest were not significant. Those open-loop estimates rest on few creatures.
2. **Does full experience help at birth?** Not detectably. In settled periods newborn survival to age 100 was FULL 0.755, TRAITS 0.771, NONE 0.724 (all Holm p ≥ 0.61). Mean population was nominally highest for FULL (6.86 vs NONE 5.08, raw p = 0.014, Holm p = 0.115; vs TRAITS 5.93, Holm p = 0.95): a hint, not a result.
3. **Does it help or hurt after a world change (stale inherited map)?** It did not hurt. Newborns born within 150 ticks of a change survived to age 100 at FULL 0.899, TRAITS 0.755, NONE 0.675 — FULL vs NONE raw p = 0.011 (Holm 0.10), FULL vs TRAITS raw p = 0.018 (Holm 0.13): nominally better, not significant after correction. Population recovery ratios (pop at +200 ÷ pop at change) in loop villages were ≈ 0.91–0.99 for all levels, i.e. populations held steady across changes while the long-run trend is down (below).
4. **Which inheritance level dominates over time (MIX villages)?** In the MIX-loop villages the living population at tick 3000 was on average 46% FULL-level, 36% TRAITS-level, 18% NONE-level (14 villages still alive; start 33/33/33). Ordering FULL > TRAITS > NONE, but not significant: FULL vs 1/3 raw p = 0.37; NONE vs 1/3 raw p = 0.068 (Holm 0.135). MIX-OPEN villages all went extinct (no test possible).
5. **Reproductive drive and whether anyone must breed.** Nobody is forced to, and many never do: **33% (FULL-loop), 36% (TRAITS-loop), 40% (NONE-loop), 39% (MIX-loop) of mature creatures never reproduced**; in open-loop villages 67–69% (they mostly died first). The drive of the living rose where it is heritable: mean 0.627 (FULL-loop) and 0.593 (TRAITS-loop) at the end vs 0.50 for the founders (FULL: raw p = 0.018, Holm 0.072; TRAITS: p = 0.19) — a modest, not-significant-after-correction drift upward. Where it is not heritable (NONE-loop; each newborn draws a fresh random drive) the living mean ended at 0.38. Mature creatures with drive < 0.25 left 0.41–0.63 offspring on average vs 1.8–2.05 for drive > 0.75 (loop villages).
6. **Do low-drive lineages persist?** Yes, but as a minority. Ancestry share of the living at tick 3000 for the 4 lowest-drive founders vs the 4 highest-drive founders: FULL-loop 0.16 vs 0.43 (Holm 0.078); TRAITS-loop 0.19 vs 0.42 (Holm 0.15); NONE-loop 0.13 vs 0.60 (Holm 0.022). (An even split would be 0.33 each.) The high-drive advantage is as large when the drive is not inherited at all (NONE), so it comes mostly from high-drive *founders* simply leaving more offspring, not from the dial being passed on; heredity added at most a modest upward drift.

**Honest overall picture:** even in loop villages populations shrink from 12 founders to ~2.4–4.7 living creatures at tick 3000 (1 extinction each in TRAITS, NONE, MIX; none in FULL). So the village is not in a stable equilibrium in this setup, and differences between inheritance levels are small relative to the loop effect. Natural selection acts here only through who survives and chooses to breed; with 15 villages, only large effects survive Holm correction.

## Descriptive table
| Design | mean pop (run) | pop at end | extinct villages | median extinct tick | births/village | newborn surv→100 (settled / fresh) | recovery ratio | never reproduced (mature) | mean drive of living at end |
|---|---|---|---|---|---|---|---|---|---|
| FULL-LOOP | 6.86 | 4.7 | 0/15 | – | 28.6 | 0.75 / 0.90 | 0.99 | 166/551 (0.33) | 0.63 |
| FULL-OPEN | 0.75 | 0.0 | 15/15 | 350 | 2.1 | 0.50 / 0.62 | 0.25 | 138/200 (0.69) | – |
| TRAITS-LOOP | 5.93 | 3.6 | 1/15 | 2760 | 22.1 | 0.77 / 0.75 | 0.96 | 147/442 (0.36) | 0.59 |
| TRAITS-OPEN | 0.84 | 0.0 | 15/15 | 467 | 2.5 | 0.50 / 0.44 | 0.61 | 133/200 (0.67) | – |
| NONE-LOOP | 5.08 | 2.5 | 1/15 | 2504 | 14.8 | 0.72 / 0.67 | 0.91 | 138/350 (0.40) | 0.38 |
| NONE-OPEN | 0.91 | 0.0 | 15/15 | 583 | 2.5 | 0.25 / 0.71 | 0.46 | 139/205 (0.69) | – |
| MIX-LOOP | 6.19 | 4.0 | 1/15 | 2345 | 20.9 | 0.87 / 0.85 | 0.97 | 165/449 (0.39) | 0.60 |
| MIX-OPEN | 0.97 | 0.0 | 15/15 | 708 | 2.5 | 0.58 / 0.64 | 0.62 | 137/206 (0.68) | – |

## Pre-specified tests (Holm within family; tests that could not be computed because every open-loop village was extinct are marked nan and are not counted in the Holm denominator)
### V1 — inheritance level, pure LOOP villages
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| AT BIRTH (settled periods) newborn survival to age 100: FULL vs NONE | 0.75 | 0.72 | 15/14 | 0.1 | **0.61** |
| AT BIRTH (settled periods) newborn survival to age 100: FULL vs TRAITS | 0.75 | 0.77 | 15/15 | 0.19 | **0.95** |
| AT BIRTH (settled periods) newborn survival to age 100: TRAITS vs NONE | 0.77 | 0.72 | 15/14 | 0.65 | **1** |
| AFTER WORLD CHANGE (fresh periods, stale map) newborn survival to age 100: FULL vs NONE | 0.9 | 0.67 | 15/15 | 0.011 | **0.1** |
| AFTER WORLD CHANGE (fresh periods, stale map) newborn survival to age 100: FULL vs TRAITS | 0.9 | 0.75 | 15/15 | 0.018 | **0.13** |
| AFTER WORLD CHANGE (fresh periods, stale map) newborn survival to age 100: TRAITS vs NONE | 0.75 | 0.67 | 15/15 | 0.66 | **1** |
| POPULATION mean size over run: FULL vs NONE | 6.9 | 5.1 | 15/15 | 0.014 | **0.12** |
| POPULATION mean size over run: FULL vs TRAITS | 6.9 | 5.9 | 15/15 | 0.23 | **0.95** |
| POPULATION mean size over run: TRAITS vs NONE | 5.9 | 5.1 | 15/15 | 0.44 | **1** |
### V2 — MIX dominance (share of living at end vs 1/3)
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| MIX-LOOP: end share of FULL-level creatures vs 1/3 | 0.46 | 0.33 | 14 | 0.37 | **0.37** |
| MIX-LOOP: end share of NONE-level creatures vs 1/3 | 0.18 | 0.33 | 14 | 0.068 | **0.14** |
| MIX-OPEN: end share of FULL-level creatures vs 1/3 | nan | 0.33 | 0 | nan | **nan** |
| MIX-OPEN: end share of NONE-level creatures vs 1/3 | nan | 0.33 | 0 | nan | **nan** |
### V3 — loop vs no-loop
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| FULL: LOOP vs OPEN, mean population | 6.9 | 0.75 | 15/15 | 3.4e-06 | **4.0e-05** |
| FULL: LOOP vs OPEN, newborn survival to 100 | 0.83 | 0.6 | 15/14 | 0.28 | **0.97** |
| FULL: LOOP vs OPEN, recovery ratio (pop at +200 / pop at change) | 0.99 | 0.25 | 15/6 | 0.0056 | **0.039** |
| TRAITS: LOOP vs OPEN, mean population | 5.9 | 0.84 | 15/15 | 3.4e-06 | **4.0e-05** |
| TRAITS: LOOP vs OPEN, newborn survival to 100 | 0.77 | 0.45 | 15/14 | 0.0011 | **0.0085** |
| TRAITS: LOOP vs OPEN, recovery ratio (pop at +200 / pop at change) | 0.96 | 0.61 | 15/6 | 0.37 | **0.97** |
| NONE: LOOP vs OPEN, mean population | 5.1 | 0.91 | 15/15 | 3.4e-06 | **4.0e-05** |
| NONE: LOOP vs OPEN, newborn survival to 100 | 0.72 | 0.62 | 15/14 | 0.4 | **0.97** |
| NONE: LOOP vs OPEN, recovery ratio (pop at +200 / pop at change) | 0.91 | 0.46 | 15/8 | 0.24 | **0.97** |
| MIX: LOOP vs OPEN, mean population | 6.2 | 0.97 | 15/15 | 3.4e-06 | **4.0e-05** |
| MIX: LOOP vs OPEN, newborn survival to 100 | 0.86 | 0.62 | 15/14 | 0.1 | **0.5** |
| MIX: LOOP vs OPEN, recovery ratio (pop at +200 / pop at change) | 0.97 | 0.62 | 15/10 | 0.042 | **0.25** |
### V4 — reproductive drive
| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |
|---|---|---|---|---|---|
| FULL-LOOP: reproductive drive of the living at end vs founders' mean | 0.63 | 0.5 | 15 | 0.018 | **0.072** |
| FULL-OPEN: reproductive drive of the living at end vs founders' mean | nan | 0.5 | 0 | nan | **nan** |
| TRAITS-LOOP: reproductive drive of the living at end vs founders' mean | 0.59 | 0.5 | 14 | 0.19 | **0.19** |
| TRAITS-OPEN: reproductive drive of the living at end vs founders' mean | nan | 0.5 | 0 | nan | **nan** |
| FULL-LOOP: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4) | 0.16 | 0.43 | 15 | 0.026 | **0.078** |
| FULL-OPEN: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4) | nan | nan | 0 | nan | **nan** |
| TRAITS-LOOP: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4) | 0.19 | 0.42 | 14 | 0.075 | **0.15** |
| TRAITS-OPEN: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4) | nan | nan | 0 | nan | **nan** |
| NONE-LOOP: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4) | 0.13 | 0.6 | 14 | 0.0044 | **0.022** |
| NONE-OPEN: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4) | nan | nan | 0 | nan | **nan** |

Charts: `chart_population.png` (population over time, loop and open-loop; MIX shares by inheritance level), `chart_drive.png` (drive over time, never-reproduced fractions, low- vs high-drive founder ancestry).

## Caveats
- Creatures do not seek mates; breeding follows the drive-and-energy rule in the README, it is not a learned decision. No aging. Everything is for this simulator and these settings.
- The village settings were tuned on separate pilot seeds only so that FULL-LOOP villages did not go extinct immediately (README); they were not tuned on the comparisons reported here.
- Open-loop founders are frozen after their 150-step apprenticeship; since food patches deplete and regrow elsewhere, even the unchanged world makes a frozen map stale, which is why open-loop extinction came so early.
- "Newborn survival" is conditional on a birth happening; levels with fewer births have fewer, noisier newborn samples. Open-loop newborn/recovery estimates use only the few villages with data.
- Ancestry share of the living is only defined for villages that were alive at the end (n = 14–15 in loop villages).
- The inheritance level also changes the *mutation* exposure of the dials (NONE has no inherited dials), so "NONE" is "no heredity at all", as specified.
- In MIX, a child takes the inheritance level of a randomly chosen parent; this is a modelling choice.

## Files
`raw_village.json` · `stats.json` · `analysis.py` · `make_results.py` · `code/` · `chart_population.png` · `chart_drive.png`
