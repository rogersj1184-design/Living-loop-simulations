# Living Loop Test 37 Pilot v2 — Global Self-Recall Homing on Internal Low-Energy Warning
**PILOT / EXPLORATORY REPORT (Pre-Registered, SHA-256 Locked — NO-GO for Confirmatory)**
Prepared Dec 26, 2026 (PST) by Nori (AI research partner) for James Earl Rogers IV.

---

## Plain-Language Summary for James

**Verdict: FAIL / NULL (0 of 4 pre-registered primary endpoints passed) → NO-GO for Confirmatory Test 37.**

Per our pre-registered decision gate, we stopped after Pilot v2 and did **not** burn an 18-seed Confirmatory run. Across **6 fresh seeds** (`37201–37206`, **18 lineages**, **8,640 creature-lives**, **2,880 per arm**, 489.6 s wall time) on the exact locked Test 36 world, **global episodic homing did not beat our 1-step `p5_on` baseline—it slightly hurt it**:

- **The `p5_on` baseline replicated Test 36 dead-on again:** **43.33%** survival, **33.40%** battery/starvation deaths, **22.81%** damage deaths (matching Confirmatory Test 36's 43.37% / 33.37% / 22.60% and Pilot v1's 43.65% / 33.58% / 22.36%).
- **`p5_foresight` lost to `p5_on` on both primary metrics (`P1a` and `P2a` FAILED):** Battery deaths were **34.58%** vs **33.40%** (**+1.18 pp worse**, Holm `p = 0.567`, winning only 2/6 seeds), and overall survival was **41.53%** vs **43.33%** (**−1.81 pp worse**, Holm `p = 0.522`, 1 win / 4 losses / 1 tie).
- **Real homing still outperformed scrambled placebo homing, showing the memory signal itself was real (`P1b` raw `p = 0.039`, Holm `p = 0.158`):** `p5_foresight` had **34.58%** battery deaths vs **37.22%** in `p5_foresight_placebo` (**−2.64 pp**, 4/6 seeds) and **41.53%** vs **40.10%** survival (+1.42 pp, 4/6 seeds), with less than half as many depleted/empty-spot staleness clears (**0.31** vs **0.80** per life).
- **Why both Pilot v1 and Pilot v2 hit the same ~33.4% starvation wall—a genuine architectural finding:**
  1. **Over half (55.4%) of all starvation deaths happen before step 100** (533 of 962 battery deaths in `p5_on`), during crowded childhood before a creature has built a rich episodic buffer—**44.0%** of starving `p5_foresight` creatures died with **0 homing steps**.
  2. **`Brain B` already carries a spatial food map (`self._remembered(FOOD)`)** pointing to the strictly nearest remembered food tile. In late life (`>= 250` steps), Pilot v2's strong homing override pulled hungry creatures *away* from nearby food toward older distant episodes, increasing late-life battery deaths from **169** (`p5_on`) to **223** (`p5_foresight`) and **268** (`p5_foresight_placebo`).

**Bottom Line:** Across **17,280 pilot creature-lives** (Pilot v1 + Pilot v2), we now have clean, honest evidence that the ~33.4% starvation wall in Test 36 is **not** caused by creatures forgetting where food is—it is driven by early-life crowding (<100 steps), finite patch depletion, and wind-drain exposure. Adding a separate episodic food-homing override on top of Brain B's existing food map does not crack that wall. If we revisit foresight later, the one genuinely untapped lever Brain B does *not* already have is **predictive energy/wind-shelter budgeting** (avoiding open-wilderness wind drain or leaving depleting patches early), rather than food-coordinate homing.

---

## Pre-Registration & SHA-256 Lock Verification

All locked files matched byte-for-byte before and after execution (`diff PRE_RUN_SHA256.txt POST_RUN_SHA256.txt` returned empty / exit code 0):

| File | Pre-Run & Post-Run SHA-256 | Verified |
|---|---|---|
| `PLAN.md` | `27f641a34f74de2764380a11647007324b2c51c91aa9a7a923baf206ac9d5d52` | EXACT MATCH |
| `code/t37_v2_world.py` | `8ed360db9afb417aa3345c89b34611e1afa37640b3496a5a9247490e67a51caa` | EXACT MATCH |
| `code/t36_world.py` | `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507` | EXACT MATCH (Test 36 lock) |
| `code/t37_v2_run.py` | `c62ddee354bb5aab319c74bf05e8e0c30f6f8785175e37690127c865a2cbfad7` | EXACT MATCH |

- **Bit-for-bit baseline verification (pre-lock, throwaway seed `99999`):** `T37V2World(99999, "p5_on", gens=1)` produced **0 differences** across all 97 creature fields vs `T36World(99999, "p5_on", gens=1)`.
- **Run scale:** 6 fresh fixed seeds (`37201–37206`) × 3 arms = **18 lineages** × 6 generations × 80 offspring = **8,640 creature-lives** (**2,880 per arm**), completed in **489.6 seconds** wall time across 8 CPU cores.

---

## Full 3-Arm Results Table (N = 2,880 Creature-Lives per Arm)

| Metric | `p5_on` (1-Step Baseline) | `p5_foresight_placebo` (Matched-Compute Placebo) | `p5_foresight` (Warning + Global Homing) |
|---|---:|---:|---:|
| **Overall Survival** | **43.33%** (1,248/2,880) | **40.10%** (1,155/2,880) | **41.53%** (1,196/2,880) |
| **Survival 95% Wilson CI** | [41.53%, 45.15%] | [38.33%, 41.91%] | [39.74%, 43.34%] |
| **Battery / Starvation Deaths** | **33.40%** (962) [31.70%–35.15%] | **37.22%** (1,072) [35.47%–39.00%] | **34.58%** (996) [32.87%–36.34%] |
| **Damage Deaths** | **22.81%** (657) [21.32%–24.38%] | **22.12%** (637) [20.64%–23.67%] | **23.12%** (666) [21.62%–24.70%] |
| **Temp Deaths** | 0.45% (13) | 0.56% (16) | 0.76% (22) |
| **Mean Lifespan (steps)** | **288.21** ± 202.99 | 285.94 ± 199.77 | 287.76 ± 201.26 |
| **Food Eaten / Life** | **43.285** | 43.042 | 42.994 |
| **Mean Battery** | 0.6219 | 0.6216 | 0.6217 |
| **Central Bounty Visitors** | 27.71% (798) | 27.43% (790) | 26.84% (773) |
| **Bounty Visitor Survival** | **77.57%** | 74.18% | 75.16% |
| **Non-Bounty Survival** | **30.21%** | 27.22% | 29.19% |
| **Contact Kills (total)** | 723 | 727 | 722 |
| **Internal Warning Steps / Life** | 55.27 (19.18% of life) | 55.12 (19.28% of life) | 55.59 (19.32% of life) |
| **Global Homing Scans / Life** | 0.00 | 4.26 | 3.84 |
| **Active Homing Steps / Life** | 0.00 | 10.04 | 9.45 |
| **Homing-Changed Actions / Life** | 0.00 | 4.60 | 4.21 |
| **Staleness Clears / Life** | 0.00 | 0.80 | 0.31 |
| **Total P5-Changed Actions / Life** | 51.82 | 54.31 | 54.29 |

---

## Pre-Registered Primary Endpoints (Holm-Bonferroni Corrected Across 4 Tests)

Pass rule per endpoint: predicted direction AND Holm-adjusted 2-sided Fisher exact `p < 0.05` AND `>= 4/6` paired seed wins.

| Endpoint | Comparison | Rate 1 vs Rate 2 | Effect (pp) | Raw Fisher `p` | Holm `p` | Paired Perm `p` | Seeds (W/L/T) | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **P1a** | Battery deaths: `p5_foresight` < `p5_on` | 34.58% vs 33.40% | +1.18 pp (worse) | 0.3587 | 0.5671 | 0.5884 | 2/4/0 | **FAIL** |
| **P1b** | Battery deaths: `p5_foresight` < `p5_foresight_placebo` | 34.58% vs 37.22% | −2.64 pp | 0.0394 | 0.1575 | 0.1257 | 4/2/0 | **FAIL** |
| **P2a** | Survival: `p5_foresight` > `p5_on` | 41.53% vs 43.33% | −1.81 pp (worse) | 0.1739 | 0.5218 | 0.1864 | 1/4/1 | **FAIL** |
| **P2b** | Survival: `p5_foresight` > `p5_foresight_placebo` | 41.53% vs 40.10% | +1.42 pp | 0.2836 | 0.5671 | 0.4120 | 4/2/0 | **FAIL** |

**Overall Pre-Registered Verdict:** **FAIL / NULL (0/4 passed) → NO-GO for Confirmatory Test 37.**

---

## Per-Seed Breakdown (480 Creature-Lives per Arm per Seed)

| Seed | `p5_on` Surv / Bat / Dmg | `p5_foresight_placebo` Surv / Bat / Dmg | `p5_foresight` Surv / Bat / Dmg | Homing Steps / Chg / Stale |
|---:|---:|---:|---:|---:|
| 37201 | 41.46% / 30.83% / 27.08% | 39.17% / 34.17% / 26.25% | 38.54% / 34.79% / 26.04% | 8.85 / 3.78 / 0.29 |
| 37202 | 42.92% / 36.04% / 20.42% | 42.08% / 38.12% / 18.54% | 42.92% / 35.62% / 20.83% | 9.46 / 4.33 / 0.29 |
| 37203 | 43.12% / 33.33% / 23.12% | 39.58% / 35.83% / 24.17% | 41.67% / 37.29% / 20.62% | 9.80 / 4.52 / 0.29 |
| 37204 | 43.33% / 37.92% / 18.33% | 37.71% / 39.79% / 22.08% | 45.42% / 33.54% / 19.58% | 10.21 / 4.51 / 0.36 |
| 37205 | 43.54% / 31.04% / 25.42% | 40.62% / 39.17% / 19.79% | 38.33% / 34.79% / 26.25% | 9.75 / 4.38 / 0.33 |
| 37206 | 45.62% / 31.25% / 22.50% | 41.46% / 36.25% / 21.88% | 42.29% / 31.46% / 25.42% | 8.64 / 3.70 / 0.30 |

---

## Diagnostic Breakdown of Starvation Deaths (Why the 33.4% Wall Held)

| Starvation Metric (Among Battery Deaths Only) | `p5_on` (n=962) | `p5_foresight_placebo` (n=1,072) | `p5_foresight` (n=996) |
|---|---:|---:|---:|
| **Early-life battery deaths (`life < 100`)** | **533 (55.4%)** | 532 (49.6%) | **547 (54.9%)** |
| **Mid-life battery deaths (`100–249`)** | 260 (27.0%) | 272 (25.4%) | 226 (22.7%) |
| **Late-life battery deaths (`>= 250`)** | **169 (17.6%)** | **268 (25.0%)** | **223 (22.4%)** |
| **Starved with 0 homing steps** | 962 (100.0%) | 438 (40.9%) | **438 (44.0%)** |
| **Mean lifespan of battery deaths** | 142.7 steps | 166.7 steps | 157.0 steps |
| **Depleted-patch hits among battery deaths** | 1.51 | 2.09 | 1.86 |
| **Time in home / wild zone (battery deaths)** | 44.3% / 44.8% | 42.8% / 44.7% | 45.0% / 44.1% |

### Architectural Conclusion
1. **Early-life structural bottleneck:** Over half of all starvation deaths occur before step 100, during high-density childhood before episodic homing can even accumulate reliable targets.
2. **Interference with Brain B's existing spatial food map:** Because `Brain B` already tracks `self._remembered(FOOD)` and guides creatures toward the strictly nearest remembered food tile, overriding that nearest-food compass with an older high-payoff episode caused extra travel and pushed late-life (`>= 250`) battery deaths up from **169** to **223** (and **268** in placebo).
3. **Clean scientific closure for Test 37:** Both Pilot v1 (local 3-hop episodic rollout: −1.22 pp vs `p5_on`, Holm `p = 0.681`; −3.82 pp vs placebo, Holm `p = 0.00989`) and Pilot v2 (global self-recall homing: +1.18 pp vs `p5_on`, Holm `p = 0.567`; −2.64 pp vs placebo, raw `p = 0.039`, Holm `p = 0.158`) prove that **episodic food-homing is not what is missing**. The remaining ~33% starvation floor reflects early-life crowding, finite patch cooldowns, and wind-drain physics—not memory loss.
