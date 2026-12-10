# Chemistry versions of the creature-world tests (Tests 16-22): summary and comparison

Dec 1-2, 2026. Every test was pre-registered (README written before the main run), then run, then scored against its predictions. Each also had a finer-time-step check. All numbers come from each test's results.md. These are toy models. "Match" means the chemistry gave the same qualitative answer as the creature test.

## Inventory: creature Tests 01-15 and their chemistry versions
| creature test | what it asked | chemistry version | notes |
|---|---|---|---|
| 01 Stage 1 baseline personalities | do personality dials diverge; do feelings help | **skipped** | personalities and feelings have no clean chemical counterpart |
| 02 Open-loop ablation | does removing UPDATE kill the creature | Test 16 (open vs closed controller), Test 22 (complexity without the loop) | |
| 03 Six pillars / self-model | does a self-model help | Test 17 (self-tracking memory species Z) | |
| 04 Harsh world relearn | relearning after body change | Test 17 body-change world | |
| 05 Survivable world | same, milder | Test 17 mild/medium harshness | |
| 06 Offspring seed code | does passing on learned state help offspring | Test 18 (heritable marks), Test 20 (newborn survival by inheritance) | |
| 07 Harder world offspring, twins, traits-only | same, harder; loop vs open twins | Test 20 (LOOP vs OPEN x inheritance) | |
| 08 Village natural selection | inheritance level x loop in a village | Test 20 | |
| 09 Inherited body traits | body vs mind inheritance | Test 20 (kp, kr = body; Z = mind) | |
| 10 Compassion village | giving, punishing | Test 19, giving only (public enzyme q) | punishment and stealing **skipped**: no meaningful chemical analogue of choosing to punish a specific individual |
| 11 Defend others | defending | **skipped** | same reason as punishment |
| 12 Simple tools | does a tool emerge and spread (inherit vs imitate) | Test 21 (new enzyme X; vertical vs horizontal transfer) | |
| 13 Slow world | farming and shelter by chance; does inheritance speed it | Test 19 (public enzyme = farming, private shield = shelter) | |
| 14 Thousand generations | use-it-or-lose-it hunch vs plain vs genetic, rule change | Test 18 | |
| 15 Loop closure | sharp threshold; self-tracking x loop | Test 16 (threshold), Test 17 (2x2 + onset) | |

## Test-by-test comparison
| test | one-line result (real numbers) | match with creatures? |
|---|---|---|
| 16 Chemical loop (Test 15 threshold) | survival flips 0% -> ~100% over a narrow band of controller strength, and the threshold rises with harshness; SHARP on 2 of 4 axes at medium | PARTLY |
| 17 Self-tracking (Test 15 2x2) | the loop matters most (+0.38 to +0.67 liveliness). Tracking rescues an open loop in a mild world (L 0.65, 100% alive) but hurts a strong loop at medium (0.90 -> 0.64) and harsh (0.71 -> 0.06) because of integral windup. Creatures got +0.10 from tracking | PARTLY (synergy did NOT replicate; it reversed) |
| 18 Inheritance, 1200-2000 generations (Test 14) | the use-driven hunch builds fast (P 0.98 by ~44 generations, chance 0.17), beats plain blending (0.74) and needs the in-life loop (0.19 without). But without selection it fails (0.14; creatures 0.96), and after a rule change plain selection rebuilds in 14 generations while the hunch mostly does not within 150 | PARTLY |
| 19 Slow world (Test 13) | private shield evolved in 45/45 villages with inheritance (s 0.38 vs 0.001 without); public enzyme never evolved (98.9% of its benefit went to others); shield did not raise population (114 vs 114) and deepened shock dips; loop beat no loop (114 vs 106) | PARTLY (creature shelter did not beat chance; here it clearly evolved) |
| 20 Village selection (Tests 08/09) | inherited body is what matters (population 119 vs 61 with random bodies, sev 1.0). The loop helps only with an inherited body in harsh worlds (sev 2.0: 14 vs 43 of 45 villages extinct) and hurts with random bodies (33 vs 0 of 45 extinct). Inherited memory hurt (44 vs 61). First version broken (runaway traits), fixed and disclosed | PARTLY (creatures: loop essential everywhere) |
| 21 Social-learning analogue (Tests 12/13) | inheritance + low-rate transfer spread the new enzyme ~3x faster than inheritance alone (113 vs 340 time units) with a smaller crash (0.80 vs 0.34 of pre-switch size); transfer alone at low rate never spread (0/45); high-rate transfer kept a useless costly enzyme at 62-99%, which then prevented any crash; loop gave no benefit (142 vs 150 cells) | PARTLY (spread routes match; loop and village effects do not) |
| 22 Loop vs complexity (Tests 02/15) | random extra chemistry never rescued the open loop (0% alive in all 60 cells) and hurt the closed loop (harsh: 93% -> 25% alive from K 0 to K 36 extra species) | YES on the main point (complexity is no substitute for the loop); new finding: complexity hurt |

## Overall verdict: PARTLY
- **Held up in chemistry.**
  - A closed feedback loop is what keeps a single self-maintaining chemical system alive: Tests 16, 17 and 22, with the open loop at 0% alive at every harshness.
  - Extra complexity is no substitute for it (Test 22).
  - Experience-driven inheritance needs the in-life loop (Test 18).
  - A public good mostly benefits others and did not evolve (Test 19).
  - Innovations spread best by inheritance plus copying (Test 21).
  - Inherited "mind" does not help newborns (Test 20).
- **Did not hold up.**
  - Self-tracking on top of a strong loop hurt instead of helping (17).
  - The use-it-or-lose-it hunch needed selection and adapted poorly to rule changes (18).
  - In villages the loop was not essential by itself: it needed heritable bodies and harsh conditions, and with random bodies it hurt (20). Without the loop, villages did as well or better in the innovation test (21).
  - A private protective trait clearly evolved, unlike creature shelter (19).
- **Plain reading.** The single-system claim (a closed loop separates alive from not alive) replicates in chemistry. The richer claims about self-tracking, inheritance and village life depend on the model and did not transfer cleanly.

## Caveats across the series
- These are toy models designed by me, with free parameters set before the main runs but after pilots or smoke runs, which are disclosed in each README.
- The feedback "loop" in chemistry is a homeostatic controller. It is not learning, so the analogy to creature learning is loose.
- Test 20 v1 had a design error (unbounded body traits). It was caught, fixed and recalibrated before the v2 run; the v1 numbers are not used.
- Time-step checks: no artifacts in 16 (after its own disclosed fix), 17, 22 (max difference 0.016) or 19 (direction held). In 18, post-rule-change GENETIC numbers moved by ~0.2. In 20 and 21, single-village outcomes near thresholds are sensitive (5-village check).
