# Test 10 — Compassion / Social Village: results

75 villages (5 conditions × 15 seeds, matched seeds), 3,000 ticks, Test 09 rules + GIVE / PUNISH / IGNORE, social memory, five heritable social dials. Protocol: README.md (written before the main run). Code: `code/village10.py`, `analysis.py`, `extras.py`. Numbers: `stats.json`, `stats_extra.json`, `analysis_out.txt`. Unit = village, paired Wilcoxon, Holm within family; "exploratory" = not pre-specified, uncorrected.

## Plain verdicts (numbers first)

**1. Distinct social types — mostly NO. One dominant type, plus a punisher minority.** In the loop villages ~80% of the living were classed "reciprocator" (SOC-LOOP 63–83% depending on tick; GIVE-LOOP 93–99%), 11–26% "other (indiscriminate) punishers" (SOC-LOOP only; this share rose from 13–19% to 26% at tick 3000), 1–5% loners, and ≤3% each for kin-only givers, stranger-givers, unconditional/mixed givers and free-riders. Every one of 382 creatures that lived ≥ 300 ticks gave at least once (median 8.0 gives per 100 ticks, 10th–90th percentile 4.5–10.8) — giving was a village-wide habit, not a trait of some creatures. The "reciprocator" label is also loose: 85% of gives went to someone with positive standing, because with this much mutual giving almost everyone has positive standing. Only punishing separates creatures cleanly: 36% never punished, the 90th percentile punished 1.6 times per 100 ticks, and the punitiveness dial predicts it (Spearman 0.62, exploratory). Distinct kin-only / stranger-only / free-rider types appeared mainly in the few surviving SOC-OPEN creatures (kin-only 33–50% of 3–16 survivors from tick 750), where there is no memory and the dials act alone — too few creatures to call a result.

**2. Anti-social punishment (punishing the generous) — did NOT emerge.** Anti-social punishers: 1 of 15 SOC-LOOP villages ever had one at a snapshot (first at tick 1,750, a single creature); 1 of 15 SOC-OPEN (tick 500, a single creature); 0 of 15 GIVE-LOOP (can't punish). Of SOC-LOOP punishes (n = 1,934), 88.4% landed on a "generous" creature, but 89.0% of the creatures standing nearby were generous, so there was no excess: −2.1 points vs the neighbour baseline (Holm p = 0.20). Cheaters (free-riders) were not targeted either: 1.50% vs 1.50% baseline (Holm p = 0.44). No period of the run showed a positive excess (every 500-tick window within ±1.6 points of zero, exploratory). 29% of punishes were retaliation (target had punished the actor in the prior 300 ticks, exploratory) and 55% were aimed at someone the punisher currently rated positively — i.e. punishment here is mostly noise/retaliation/dial propensity, not resentment of givers and not policing of cheaters.

**3. Do generous creatures convert others — NO detectable conversion.** Regression over creatures that lived ≥ 400 ticks, per village (13 villages with enough creatures), own giving rate vs gives seen in the first 200 ticks of life: mean coefficient +1.12 gives/100 ticks per SD, Holm p = 0.38; vs energy received early (reciprocity route): −0.30, Holm p = 0.28; exposure × conformity dial: −0.17, Holm p = 0.68. The *generosity dial itself* hardly shows in behaviour (Spearman 0.09 with realised giving rate, p = 0.07), so there is little individual variation in generosity to spread. Meanwhile the population-level dial moved *down*, not up (Family C below), the opposite of spreading.

**4. Does sharing change the village? Barely; the loop still matters hugely.**
Mean population, loop: SOC 8.21, GIVE-only 8.89, no-sharing 8.84 (SOC vs OFF Holm p = 1.0, GIVE vs OFF Holm p = 1.0, SOC vs GIVE Holm p = 1.0; SOC > OFF in only 6 of 15 villages). Newborn survival to 100: SOC 0.888, GIVE 0.882, OFF 0.834 — a hint (SOC vs OFF raw p = 0.055, Holm 0.39; GIVE vs OFF raw 0.107, Holm 0.64): not significant. Last/first-third population: SOC 1.05, GIVE 1.15, OFF 1.07 (n.s.). Births per village: SOC 35.4, GIVE 34.1, OFF 39.9. So sharing neither rescued nor sank the village; a possible small survival gain for newborns was offset by slightly fewer births.
Loop vs no-loop with sharing on: mean population 8.21 vs 1.40 (Holm p = 0.0004), newborn survival 0.89 vs 0.60 (Holm 0.029, n = 14), recovery after a layout change 1.05 vs 0.72 (raw 0.027, Holm 0.054, n = 12). Without sharing: 8.84 vs 2.22 (Holm 0.0004), 0.83 vs 0.53 (Holm 0.054), recovery 1.04 vs 0.82 (Holm 0.039). Extinctions: SOC-OPEN 14/15 (median tick 756), OFF-OPEN 9/15 (median 1,466), all loop conditions 0/15. Sharing did not substitute for learning: with no loop, social ON had *fewer* survivors than OFF (mean pop 1.40 vs 2.22, exploratory p = 0.016) — frozen creatures give away energy by their dials without learning who to give it to.

**5. Free-riding inside pairs / families — present but not above ordinary levels (exploratory).** Of 310 breeding-partner pairs that exchanged ≥ 0.1 energy, 39% were one-sided (one partner gave ≥ 3× the other or the other gave nothing); the same measure was 30% for kin pairs and 35% for stranger pairs. In 350 cases where a creature received ≥ 0.15 from its partner, 42 (12%) gave ≤ 0.02 back. Within families the flows were symmetric: parent→child 242, child→parent 246, sibling 283 energy units. So partners free-ride somewhat more often than strangers (39% vs 35%), but that gap is small and untested; no "false courtship" pattern stands out. Note the kin-bias dial did not show in behaviour (Spearman −0.03 with the kin share of gives; kin/partner got 43% of gives and 23% of punishes).

## Pre-specified tests (Holm within family)
| test | A | B | n | raw p | Holm p |
|---|---|---|---|---|---|
| A: SOC vs OFF (loop), mean population | 8.21 | 8.84 | 15 | 0.30 | 1.0 |
| A: GIVE vs OFF, mean population | 8.89 | 8.84 | 15 | 0.64 | 1.0 |
| A: SOC vs OFF, newborn survival | 0.888 | 0.834 | 15 | 0.055 | 0.39 |
| A: GIVE vs OFF, newborn survival | 0.882 | 0.834 | 15 | 0.107 | 0.64 |
| A: SOC vs OFF, pop last/first third | 1.05 | 1.07 | 15 | 0.76 | 1.0 |
| A: GIVE vs OFF, pop last/first third | 1.15 | 1.07 | 15 | 0.49 | 1.0 |
| A: SOC vs GIVE, mean population | 8.21 | 8.89 | 15 | 0.49 | 1.0 |
| B: SOC-LOOP vs SOC-OPEN, mean population | 8.21 | 1.40 | 15 | 6e-5 | **0.0004** |
| B: OFF-LOOP vs OFF-OPEN, mean population | 8.84 | 2.22 | 15 | 6e-5 | **0.0004** |
| B: SOC loop vs open, newborn survival | 0.89 | 0.60 | 14 | 0.0071 | **0.029** |
| B: OFF loop vs open, newborn survival | 0.83 | 0.53 | 15 | 0.035 | 0.054 |
| B: SOC loop vs open, recovery | 1.05 | 0.72 | 12 | 0.027 | 0.054 |
| B: OFF loop vs open, recovery | 1.04 | 0.82 | 15 | 0.013 | **0.039** |
| C: SOC-LOOP generosity at end vs 0.5 | 0.322 | 0.5 | 15 | 0.0006 | **0.0055** |
| C: SOC-LOOP trust / kin bias / punitiveness / conformity | 0.486 / 0.470 / 0.494 / 0.424 | 0.5 | 15 | 0.64 / 0.60 / 0.98 / 0.15 | 1.0 (all) |
| C: GIVE-LOOP generosity | 0.376 | 0.5 | 15 | 0.012 | 0.10 |
| C: GIVE-LOOP trust / kin bias / conformity | 0.558 / 0.460 / 0.545 | 0.5 | 15 | 0.19 / 0.40 / 0.33 | 1.0 (all) |
| D: punishes on generous − baseline (SOC-LOOP) | −0.021 | 0 | 15 | 0.10 | 0.20 |
| D: punishes on cheaters − baseline | +0.004 | 0 | 15 | 0.44 | 0.44 |
| E: exposure → own giving | +1.12 | 0 | 13 | 0.19 | 0.38 |
| E: received early → own giving | −0.30 | 0 | 13 | 0.094 | 0.28 |
| E: exposure × conformity | −0.17 | 0 | 13 | 0.68 | 0.68 |

**Dial drift (Family C):** the one significant move was *generosity falling* from 0.50 to 0.32 in SOC-LOOP (Holm 0.0055); GIVE-LOOP fell to 0.38 (Holm 0.10, same direction). Other dials stayed near 0.5. In OFF-LOOP (dials inert) generosity stayed ≈ 0.46, so the fall is selection, not drift: because each gift loses 20% and the giver keeps ≥ 0.30 energy, creatures that give smaller amounts did better — evolution trimmed the *size* of gifts, but giving itself persisted (propensity is set by other terms and the learned weights). SOC-OPEN trends in the chart rest on 1–5 surviving villages after tick ~1,500 and should be ignored.

## Do creatures resent the compassionate? (your question)
Not in this run, and not by design. What had to be coded: the *capability* — a PUNISH action (pay energy to drain someone's energy) and memory of who did what. What was not coded: any reason to prefer punishing givers; targeting depends on standing (what the target did to me or was seen doing), the punisher's inherited propensity, conformity, and weights learned from what came back. Result: punishes landed on generous creatures exactly as often as chance, no creature type specialised in it, and the generosity of the population fell for efficiency reasons, not under social pressure. My read: resentment of the compassionate would need a mechanism that makes it pay — e.g. givers becoming rich and competitors for a scarce resource, or a norm-enforcement rule that treats deviation from the local norm as punishable. Neither exists here (punished energy is destroyed, not captured; conformity shifts propensity toward the observed norm but doesn't target deviants). It could emerge in a variant where drained energy goes to the punisher or where givers accumulate a visible surplus; I haven't tested that.

## Caveats
1. Giving was nearly universal and cheap in effect (≈1,800 gives per village), which makes a "mutual-aid exchange" world, not a world with givers and takers; the type scheme (my thresholds) therefore collapses into one dominant label. The "reciprocator" label mostly means "gave to someone with good standing" and is 0% by construction in SOC-OPEN (no memory).
2. The kin-bias and generosity dials barely express in behaviour (Spearman −0.03 and 0.09), so "kin-only givers" could hardly arise; this is a limitation of my minimal design (scores are softmax of summed terms), not proof that kin-bias can't evolve.
3. Punishment destroys energy and gives the punisher nothing (by design) — the most pessimistic setting for emergent spite/anti-social punishment; the null on anti-social punishment applies to this setting only.
4. SOC-OPEN is nearly all extinct (14/15), so its types and dials rest on a handful of creatures; the open-vs-loop contrasts with fewer than 15 villages drop villages with no value (n stated).
5. Social memory and the learned scoring weights are not inherited; only dials, body and the Test 09 mind snapshot are. Conversion tests are correlational (exposure is confounded with neighbourhood).
6. "Village gives vs population" correlates 0.94, but that is mostly bigger villages having more creatures to give; not evidence that giving causes growth.
7. Body genes still carry Test 09's unbalanced trade-offs. Small villages (~8–10 living) mean small counts per type.

## Charts
* `chart_types.png` — social-type shares of the living over time (SOC-LOOP, GIVE-LOOP)
* `chart_population.png` — population by condition (mean ± SE)
* `chart_dials.png` — dial drift by condition

## Addendum — robustness grid (STEAL + DEFEND, added after the main run)
See RESULTS_robustness.md and README_robustness.md (pre-registered). The main run had no steal/defend; a new condition was built and swept over steal profitability k (0.4 / 0.65 / 0.9) × defense cost d (0.01 / 0.03 / 0.06), 8 villages per cell, loop and no-loop. Result: all 9 cells are a stable, polymorphic MIX (thieves 26–47%, give+defend 41–70%, normalised entropy 0.77–0.91); no cell was taken over by exploiters or by givers/defenders. No anti-social punishment in 9/9 cells; the loop matters in all 9 (71/72 villages) though the pre-registered Holm rule can't pass at n = 8. "One cooperative type dominates" (main result 1) does NOT hold once stealing exists (0/9), and stealing lowered mean population in every cell (6.1–7.9 vs 8.81, not significant per cell). The grid was flat (no phase boundary in this range), so robustness beyond it is untested.
