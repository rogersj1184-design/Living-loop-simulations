# Living Loop Test 37 Pilot — Predictive Foresight & Internal Low-Energy Warning ("Stomach Growl")
**PILOT / EXPLORATORY REPORT (Pre-Registered, SHA-256 Locked)**
Prepared Dec 26, 2026 (PST) by Nori (AI research partner) for James Earl Rogers IV.

---

## Plain-Language Summary for James

**Verdict: MIXED (1 of 4 pre-registered primary endpoints passed).** Do **not** jump straight to a 12-seed Confirmatory run on this version—iterate on the foresight mechanism in a Pilot v2 first.

Here is what actually happened across **6 completely fresh seeds** (`37101–37106`, **18 lineages**, **8,640 creature-lives** total, **2,880 per arm**, 482.1 s wall time) on the exact locked Test 36 five-village world:

- **The baseline replicated Test 36 dead-on:** `p5_on` survived at **43.65%**, with **33.58%** battery/starvation deaths and **22.36%** damage deaths (matching Confirmatory Test 36's 43.37% / 33.37% / 22.60%).
- **Real foresight beat scrambled placebo foresight on starvation (`P1b` PASSED):** `p5_foresight` had **32.36%** battery deaths vs **36.18%** in `p5_foresight_placebo` (**−3.82 percentage points**, Holm `p = 0.00989`, winning **5 of 6 seeds**), while making *fewer* action overrides (**2.71** vs **3.42** per life). Scrambled foresight actively hurt foraging; real foresight protected against that harm and nudged survival up to **44.83%** vs **42.71%** in placebo (+2.12 pts, 5/6 seeds, Holm `p = 0.333`, not significant).
- **Against our 1-step `p5_on` baseline, the gain was too small to crack the 33% starvation wall (`P1a` and `P2a` FAILED):** `p5_foresight` nudged battery deaths down by only **−1.22 percentage points** (**32.36%** vs **33.58%**, Holm `p = 0.681`, 4/6 seeds) and overall survival up by only **+1.18 percentage points** (**44.83%** vs **43.65%**, Holm `p = 0.681`, 3 wins / 2 losses / 1 tie).
- **Why the effect over `p5_on` was tiny—the data points straight to the bottleneck:** The internal stomach-growl warning fired cleanly (**55.82 steps/life**, 19.0% of life), **but local multi-step rollouts only matched enough nearby episodes on 10.91 steps/life and only changed 2.71 actions per 500-step life** (compared to 52.04 changed actions/life for 1-step `p5_on`). When a creature wanders into sparse wilderness and gets hungry, it often has zero prior episodes within the 9-tile local rollout radius, so local lookahead goes silent right when it is needed most—and 2.7 single-step nudges over a 500-step life are not enough to route a hungry creature back to a food patch it visited earlier.

**Recommendation:** Keep this honest mixed pilot result on the record, do **not** run Confirmatory Test 37 on this v1 mechanism, and design **Test 37 Pilot v2** so the internal stomach-growl warning can recall the creature's own *best lived food-rich episode* regardless of distance (still 100% from its own lived memory, zero oracle, zero scripted coordinates, paired with an identical shuffled-episode placebo) and sustain a multi-step return trajectory until fed or interrupted by danger.

---

## Pre-Registration & SHA-256 Lock Verification

All locked files matched byte-for-byte before and after execution (`diff PRE_RUN_SHA256.txt POST_RUN_SHA256.txt` returned empty / exit code 0):

| File | Pre-Run & Post-Run SHA-256 | Verified |
|---|---|---|
| `PLAN.md` | `b48a9d459327769583707fcccca6affa96bb2a54620f3afa1bbca826928ba51e` | EXACT MATCH |
| `code/t37_world.py` | `506073c83003a38e571a9405cb303eb78b8abc9b8762c8bed2756af58b6df901` | EXACT MATCH |
| `code/t36_world.py` | `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507` | EXACT MATCH (Test 36 lock) |
| `code/t37_run.py` | `812bac63bcff1a76f2ec39237f2ae82e09e18691d01347bcdc86d11156a7ecff` | EXACT MATCH |

- **Bit-for-bit baseline verification (pre-lock, throwaway seed `99999`):** `T37World(99999, "p5_on", gens=1)` produced **0 differences** across all 97 creature fields compared to `T36World(99999, "p5_on", gens=1)`.
- **Run scale:** 6 fresh fixed seeds (`37101–37106`) × 3 arms = **18 lineages** × 6 generations × 80 offspring = **8,640 creature-lives** (**2,880 per arm**), completed in **482.1 seconds** wall time across 8 CPU cores.

---

## Full 3-Arm Results Table (N = 2,880 Creature-Lives per Arm)

| Metric | `p5_on` (1-Step Baseline) | `p5_foresight_placebo` (Matched-Compute Placebo) | `p5_foresight` (Warning + 3-Hop Foresight) |
|---|---:|---:|---:|
| **Overall Survival** | **43.65%** (1,257/2,880) | **42.71%** (1,230/2,880) | **44.83%** (1,291/2,880) |
| **Survival 95% Wilson CI** | [41.84%, 45.46%] | [40.91%, 44.52%] | [43.02%, 46.65%] |
| **Battery / Starvation Deaths** | **33.58%** (967) [31.87%–35.32%] | **36.18%** (1,042) [34.45%–37.95%] | **32.36%** (932) [30.68%–34.09%] |
| **Damage Deaths** | **22.36%** (644) [20.88%–23.92%] | **20.66%** (595) [19.22%–22.18%] | **22.33%** (643) [20.84%–23.88%] |
| **Temp Deaths** | 0.42% (12) | 0.45% (13) | 0.49% (14) |
| **Mean Lifespan (steps)** | 291.24 ± 201.91 | 290.47 ± 201.50 | **293.71** ± 202.28 |
| **Food Eaten / Life** | 44.046 | 43.649 | **44.365** |
| **Mean Battery** | 0.6223 | 0.6218 | **0.6249** |
| **Central Bounty Visitors** | 30.73% (885) | 29.17% (840) | 27.92% (804) |
| **Bounty Visitor Survival** | 73.33% | 78.21% | **79.98%** |
| **Non-Bounty Survival** | 30.48% | 28.09% | **31.21%** |
| **Contact Kills (total)** | 722 | 669 | 702 |
| **Internal Warning Steps / Life** | 55.33 (19.00% of life) | 56.31 (19.39% of life) | 55.82 (19.00% of life) |
| **Foresight Rollouts / Life** | 0.00 | 11.12 | 10.91 |
| **Foresight-Changed Actions / Life** | 0.00 | 3.42 | 2.71 |
| **1-Step P5 Recalls / Life** | 268.49 | 267.75 | 270.81 |
| **Total P5-Changed Actions / Life** | 52.04 | 53.84 | 53.86 |

---

## Pre-Registered Primary Endpoints (Holm-Bonferroni Corrected Across 4 Tests)

Pass rule per endpoint: correct direction AND Holm-adjusted two-sided Fisher exact `p < 0.05` AND `>= 4/6` paired seed wins.

| Endpoint | Comparison | Rate 1 vs Rate 2 | Effect (pp) | Raw Fisher `p` | Holm `p` | Paired Perm `p` | Seeds (W/L/T) | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **P1a** | Battery deaths: `p5_foresight` < `p5_on` | 32.36% vs 33.58% | −1.22 pp | 0.3406 | 0.6812 | 0.4035 | 4/2/0 | **FAIL** |
| **P1b** | Battery deaths: `p5_foresight` < `p5_foresight_placebo` | 32.36% vs 36.18% | **−3.82 pp** | 0.00247 | **0.00989** | 0.0584 | **5/1/0** | **PASS** |
| **P2a** | Survival: `p5_foresight` > `p5_on` | 44.83% vs 43.65% | +1.18 pp | 0.3813 | 0.6812 | 0.4961 | 3/2/1 | **FAIL** |
| **P2b** | Survival: `p5_foresight` > `p5_foresight_placebo` | 44.83% vs 42.71% | +2.12 pp | 0.1110 | 0.3331 | 0.2431 | 5/1/0 | **FAIL** |

**Overall Pre-Registered Verdict:** **MIXED (1/4 passed).**

---

## Per-Seed Breakdown (480 Creature-Lives per Arm per Seed)

| Seed | `p5_on` Surv / Bat / Dmg | `p5_foresight_placebo` Surv / Bat / Dmg | `p5_foresight` Surv / Bat / Dmg | Foresight Rollouts / Chg |
|---:|---:|---:|---:|---:|
| 37101 | 46.88% / 31.46% / 21.25% | 42.29% / 36.46% / 20.83% | 43.96% / 34.17% / 21.46% | 9.78 / 2.37 |
| 37102 | 43.12% / 36.04% / 20.00% | 46.67% / 34.79% / 18.54% | 43.75% / 35.83% / 19.58% | 11.13 / 2.90 |
| 37103 | 49.58% / 31.25% / 18.96% | 41.04% / 35.42% / 23.12% | 49.58% / 31.67% / 18.33% | 11.94 / 3.05 |
| 37104 | 39.79% / 34.17% / 25.83% | 41.46% / 38.96% / 18.75% | 44.38% / 28.96% / 25.83% | 11.29 / 2.83 |
| 37105 | 42.71% / 37.08% / 19.58% | 40.83% / 35.21% / 23.33% | 41.04% / 32.29% / 26.46% | 10.76 / 2.51 |
| 37106 | 39.79% / 31.46% / 28.54% | 43.96% / 36.25% / 19.38% | 46.25% / 31.25% / 22.29% | 10.55 / 2.62 |

---

## Scientific Interpretation & Next Step

1. **The placebo control worked as intended:** `p5_foresight` and `p5_foresight_placebo` had nearly identical warning rates (55.82 vs 56.31 steps/life) and rollout counts (10.91 vs 11.12 rollouts/life). Real foresight outperformed scrambled foresight on starvation by **−3.82 pp** (Holm `p = 0.00989`, 5/6 seeds) with *fewer* overrides (2.71 vs 3.42), confirming that the creature's own episodic transitions carry real predictive energy signal.
2. **Why local 3-hop rollout alone did not crack the 33% wall over `p5_on`:**
   - **Coverage gap in wilderness:** Requiring `>= 2` prior episodes within `ROLL_MAX_DIST = 9` tiles caused rollouts to fire on only **19.5%** of warning steps (10.91 / 55.82). Creatures starving in unfamiliar wilderness had no local episodes to chain.
   - **No multi-step commitment:** Changing only **2.71 actions per 500-step life** produces single-step nudges that Brain B's default wandering quickly undoes before the creature reaches food.
3. **Recommended Next Step (Test 37 Pilot v2):** Instead of only chaining episodes within a 9-tile local ball, allow the internal stomach-growl warning to recall the creature's **own highest-payoff lived foraging episode** from anywhere in its own episodic buffer (zero oracle—only places it personally ate before) and commit to a short multi-step homing bias toward that self-remembered episode's coordinates until it eats, refills above warning threshold, or encounters immediate danger (`dom == 1`), paired with the exact same matched-compute shuffled-episode placebo.
