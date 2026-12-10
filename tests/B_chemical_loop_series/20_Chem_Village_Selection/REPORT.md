# Test 20 - Protocell village: natural selection, inherited "body" vs "mind", loop vs open: report (real results, toy model)

**Question (mirrors Tests 08 and 09; transfer questions of 06/07 via newborn survival).** In shared-food reactor villages facing a regime-switching world (benign / hot / poison / cold-lean every 250 time units), does the cell-level feedback loop help? Does it help to inherit the body (catalytic speed kp, damage resistance kr) and/or the "mind" (the Test 17 memory species Z), compared with fresh random bodies and blank memory?
**Setup (v2).** 6 conditions x 3 severities (1.0, 1.5, 2.0) x 3 world draws x 15 villages = 45 villages per condition per severity, 2000 time units. Time-step check at dt 0.0125 on 5 villages (sev 1.0 and 1.5). Numbers from results.md.

## First, a failure: v1 was broken and was thrown out
The pre-registered v1 run (sev 2.5) showed body traits running away without limit (log kp and log kr reached 10-13). This was a design error in my model: raising both traits together raised production at no extra damage. v2 fixed this (damage now grows as production squared) and recalibrated severity on separate calibration draws. All of this happened before the v2 run and is documented in the README addendum. The v1 numbers are not used. For the record, v1 at sev 2.5 had 30-45 of 45 loop villages extinct and OPEN-BODY 27/45.

## Scorecard vs predictions
| # | prediction | result (sev 1.0 / 1.5 / 2.0) | verdict |
|---|---|---|---|
| 1 | loop villages beat open villages in both inheritance designs; some but not all open villages die | inherited bodies: mean population LOOP-BODY 119 / 112 / 77 vs OPEN-BODY 119 / 75 / 21; extinct 0 / 0 / 14 vs 0 / 19 / 43 of 45 (sev 1.5 and 2.0 Holm p < 1e-6). Fresh random bodies: LOOP-NONE 61 / 27 / 24 vs OPEN-NONE 117 / 104 / 15; extinct 33 / 45 / 45 vs 0 / 1 / 43 | **partly**: true with inherited bodies in harsher worlds; with fresh random bodies the loop was much worse at sev 1.0 and 1.5 |
| 2 | inherited bodies beat fresh random bodies; body traits track the regimes | LOOP-BODY vs LOOP-NONE population 119 vs 61, 112 vs 27, 77 vs 24 (Holm p < 1e-9); recovery 0.84 vs 0.62 (sev 1.0). Damage resistance kr in stress minus benign regimes: +0.03 to +0.12 in log, not different from fresh bodies (Holm p >= 0.4) | first part confirmed strongly; tracking **not found** |
| 3 | inherited "mind" gives no detectable benefit | it hurt: LOOP-MIND vs LOOP-NONE population 44 vs 61 (sev 1.0, Holm p 2e-5), extinct 40 vs 33 of 45; LOOP-FULL vs LOOP-BODY 118 vs 119, 105 vs 112, 46 vs 77 (Holm p <= 4e-5); exception: recovery after changes was better with an inherited mind at sev 1.5 / 2.0 (0.76 vs 0.63; 0.69 vs 0.59) | "no benefit" confirmed; mostly harmful |
| 4 | newborn survival differs little between designs | 0.23-0.36 everywhere (washout alone would give ~0.37); largest gap among loop designs 0.03 | confirmed |

## Plain verdicts
1. **Inheriting the body is what matters.** With inherited bodies, loop villages survived everything at sev 1.0 and 1.5 (0 of 45 extinct). With fresh random bodies at every birth, most loop villages died (33/45 at sev 1.0, 45/45 at sev 1.5).
2. **The loop helps only together with an inherited body, and only when the world is harsh.** At sev 2.0: 14/45 loop villages extinct vs 43/45 open. At sev 1.0 loop and open tied. With random bodies the loop made things worse. A plausible reason, not tested: the loop's fixed gain was tuned for the founder body, and some random bodies make it unstable. The finer time step gave the same picture (LOOP-NONE extinct 0.67 vs 0.80), so this is not a numerical artifact.
3. **Inheriting the memory species hurt**, which fits the integral windup of Test 17. Newborns started with a parent's wound-up memory. It helped only with the bounce-back after regime changes in harsher worlds.
4. **Bodies did not visibly adapt to the regimes** within 250-time-unit regimes; the benefit came from keeping a working body, not from tracking.
5. **Time-step check.** Sev 1.0 held up well (population within 4 cells for all inherited-body conditions). Sev 1.5 villages near the extinction edge flipped in the 5-village check (LOOP-BODY extinct 0.00 vs 0.20; OPEN-BODY 0.60 vs 1.00; per-village severities also differ between the two runs), so single-village outcomes there are fragile; the condition-level direction (loop + body best) held.

## Creature vs chemistry
| question | creatures (Tests 08, 09) | chemistry (Test 20) | match? |
|---|---|---|---|
| loop vs open | loop essential: all 60 open villages extinct (08); loop 6.5-8.7 vs open 1.7-2.2 (09) | loop helps only with inherited bodies in harsh worlds (sev 2.0: 14 vs 43 of 45 extinct); with random bodies it hurt | **partly** |
| inherited body helps | modestly (BO 0.83 vs NO 0.74 newborn survival, exploratory; not significant on population) | strongly (population 119 vs 61) | direction yes, much stronger |
| inherited mind/experience helps | not detectably at birth (08: 0.755 vs 0.724) | no; usually hurt | yes on "no help" |
| newborn survival differs by design | no | no | yes |
**Overall: PARTLY.** Inherited mind gives no benefit and newborn survival barely differs, as with the creatures. But the loop is not essential by itself in chemistry; it needs a heritable body to work with.

## Caveats
- Toy model; one controller gain for every body; severity was recalibrated after the v1 failure (on separate draws, disclosed).
- Recovery is undefined for already-extinct villages (n shown in results.md).
- Fresh bodies use the founder spread (sd 0.2 in log); a smaller spread would make NONE closer to BODY.

Files: README.md (pre-registration + addendum), results.md, stats20.json, analysis20.log, raw20_s{1.0,1.5,2.0}_d0-2.npz, raw20_s{1.0,1.5}_fine.npz, charts/20_population_traits.png, code/ (popcore.py v2, runpop.py, analysis20.py), v1_flawed/ (v1 raw data + v1 core, not used).
