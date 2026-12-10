# Test 27: The we-loop (Test 18) with the new brains (Dec 10, 2026)

**Question.** Test 18 tried the "we-loop" with the original brain: two creatures that sense each other, share their map of where food is, and can give each other energy. Do the same findings hold when the creatures have the Test 26 brains? Brain A is an evolved recurrent network and Brain B is a reinforcement learner.

- **Plan:** fixed and hashed before any confirmatory training or trial. The file is PLAN.md, with SHA-256 `324789442f8249729b9e93511bdd80dca09c927a3907137c63215a79b2340f11`. The text says it was written at "~4:55 AM PT", but it was actually saved and hashed at about 4:46 AM PT, before the run. The time in the text was a wrong estimate and is left as-is to keep the hash.
- **Run:** started at 4:46 AM PT and took 19 minutes on 6 cores, covering training and 6,300 pair trials.
- **Pilot:** seeds 27901-27940, plus one smoke test on seed 27999. It is exploratory and none of its seeds were reused.

## What was the same as Test 18
- **Coupling:** the same rules and constants: live, scrambled or 40-step-delayed partner sensing; the shared map within 2 cells; V_share; and the help decision.
- **Setup:** the same 7 conditions, the same pair protocol, and the same tests (Fisher exact, Holm over 6, Wilson CIs).

## What was different
- **Training:** each brain was trained in the paired, two-way world with all channels on. There were 3 independent individuals per brain, and both members of a pair are copies of the same individual.
- **No social drive:** the new brains have no temperaments and no built-in pull toward the partner.
- **Sample size:** n = 300 pairs per condition, compared with 180 in Test 18.

## Results (pair survival, changing world, n = 300 per condition)
| Hypothesis | Original (Test 18) | Brain A (evolved RNN) | Brain B (TD learner) |
|---|---|---|---|
| P1 two-way > solo | 31.1 vs 20.0, Holm 0.13 (n.s.) | 48.3 vs 42.7, Holm 1, **replicated (n.s.)** | 31.0 vs 20.3, p=0.004, **Holm 0.015, now significant** |
| P2 one-way > solo | 27.8 vs 20.0, n.s. | 47.3 vs 42.7, n.s., replicated | 25.3 vs 20.3, n.s., replicated |
| P3a two-way > scrambled sense | 31.1 vs 33.9, n.s. | 48.3 vs 49.3, n.s., replicated | 31.0 vs 34.0, n.s., replicated |
| P3b two-way > delayed sense | 31.1 vs 32.8, n.s. | 48.3 vs 48.3, n.s., replicated | 31.0 vs 31.3, n.s., replicated |
| P4 two-way > two-way without self-model | 31.1 vs 31.7, n.s. | 48.3 vs 52.7, n.s., replicated | 31.0 vs **47.7**, Holm 0.0002: **opposite direction**, removing the self-model helped |
| Self-model, solo pairs | 20.0 vs 23.3, n.s. | 42.7 vs 44.7, n.s., replicated | 20.3 vs **36.3**, Holm 0.0001: removing it helped |

### In plain words
- **Brain B:** the two-way pairs gained about 11 points over solo pairs, almost exactly what the original brain gained. With the bigger sample, that gain is now significant. However, pairs with scrambled or delayed partner sensing did just as well (34.0% and 31.3%), so the gain again comes from the shared map, not from sensing the partner.
  - Two-way pairs ate about 1,465 meals using food their partner had shown them, and the scrambled and delayed pairs ate about the same.
  - The original pattern repeated: sharing the map helps, and feeling the partner doesn't add anything.
- **Brain A:** no condition differed. It is a strong, self-sufficient forager (43% of solo pairs survive), and the shared map gave only a small, non-significant lift (+5.6 points).
- **Helping stayed rare and was targeted only when sensing was live:**
  - Original brain: 14 of 180 two-way pairs gave energy, and all 19 gives went to a truly needy partner.
  - Brain B: 5 of 300 two-way pairs gave, and all 9 gives went to a needy partner. All 85 of its two-way help-moves really closed the distance. In one-way pairs, 23 of 23 gives went to a needy partner, and 143 of 147 help-moves closed the distance.
  - Brain A: no two-way pair ever gave, because V_share never got high enough.
  - Scrambled sensing: many attempts but none reached a needy partner (Brain A 0 of 230 gives, Brain B 0 of 88, with 744 failed).
  - Helping was too rare to change survival.
- **The self-model is a new finding (Brain B only):** taking it away raised pair survival by 16-17 points, in both solo and two-way pairs. This held for all 3 independently trained individuals (solo pairs survived 21, 23 and 17 with it, against 39, 34 and 36 without).
  - Without it, they ate more (about 74-80 meals per creature compared with 44-46) and died of hunger less often.
  - Brain B leaned the same way in Test 26 (+9 points when alone, n.s.), and Brain A leans the same way here (+2 to +4 points, n.s.).
  - Exploratory reading: a learner can come to trust its self-model's "I have enough range" estimate, wait too long to eat, and pay for it. The self-model isn't just useless in these worlds; for a reward-trained brain it can be a liability. The interaction with coupling was zero (-0.7 points, 95% CI -9.7 to +8.7), so this isn't a social effect.
- **ONE_WAY, Brain B:** the creature that included its partner survived more often than the one that didn't (152 vs 119 of 300, p = 0.009, secondary and unadjusted). Brain A showed no difference (199 vs 192). In the original it was 77 vs 69, n.s.
- **Static world (secondary):** nothing significant for either brain.

## Caveats
- **Power:** n = 300 gives power 0.66 for an 11-point lift. Brain A's null doesn't rule out a small map benefit.
- **Two copies of one individual:** each pair is two copies of the same trained individual, so "temperament" variety is replaced by the variety between 3 individuals.
- **Brain B keeps learning in every test life:** so a lesion is partly something it can adapt to. That is the same as in Test 26.
- **Approximate tests:** individual-survival tests are approximate, because the two members of a pair aren't independent.
- **Chart code:** t27_chart.py was written after the hash. It only draws figures, and only its axis limits were adjusted.

## Files
- **Plan and hashes:** PLAN.md, PLAN.sha256, and CODE_HASHES.txt (verified OK before analysis).
- **Code (`code/`):** t27_weloop.py (the coupling ported to the new brains), t27_train.py, t27_run.py, t27_analyze.py, t27_chart.py, t27_power.py and t27_pilot.py, plus unchanged copies of t26_brains.py and the Test 16-17 simulator.
- **Models (`models/`):** 3 evolved Brain A genomes, 3 Brain B weight sets, and training_log.json.
- **Data:** data/raw_pairs.csv (one row per pair trial), seeds.json and run.log. The pilot is in `pilot/`.
- **Results:** results/results_table.txt, stats_test27.json, power_analysis.json and test27_weloop_new_brains_chart.png.
- **Rebuild:**

  ```
  cd code && ../../tests16-17/venv/bin/python t27_run.py all && ../../tests16-17/venv/bin/python t27_analyze.py && ../../tests16-17/venv/bin/python t27_chart.py
  ```
