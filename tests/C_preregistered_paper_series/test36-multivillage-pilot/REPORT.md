# Living Loop Test 36 Pilot — Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag
**Label:** PILOT / EXPLORATORY (Pre-Registered)
**Date:** December 24, 2026 (PT)
**Prepared by:** Nori (AI research partner) for James Earl Rogers IV

---

## Pre-Registered Verdict: **WIN**

In a structured **48×48 interior** multi-village world with **5 perimeter villages**, a **rich Central Bounty Oasis**, a **neutral heritable 2D village tag**, and **zero scripted raiders or social/tribal rules**, Pillar 5 whole-life autobiographical memory (`p5_on`) **passed all four primary Holm-corrected endpoints** and won **6 out of 6 fresh seeds** against both no memory (`p5_off`) and scrambled false memory (`p5_placebo`).

- **Survival (2,880 creature-lives per arm; 8,640 total across 6 fresh seeds `36101–36106`):**
  - `p5_on` (whole-life memory): **43.68%** (1,258/2,880, Wilson 95% CI 41.88%–45.50%)
  - `p5_placebo` (scrambled false memory): **37.40%** (1,077/2,880, Wilson 95% CI 35.65%–39.18%)
  - `p5_off` (no memory): **27.53%** (793/2,880, Wilson 95% CI 25.93%–29.20%)
- **P1a Survival `p5_on` vs `p5_off`:** **+16.15 pts** [+13.71, +18.58], Fisher `p = 1.454e-37`, **Holm `p = 4.363e-37`**, seeds **6/0/0** (W/L/T), paired permutation `p = 0.0322`. **PASS.**
- **P1b Survival `p5_on` vs `p5_placebo`:** **+6.28 pts** [+3.75, +8.82], Fisher `p = 1.348e-06`, **Holm `p = 2.697e-06`**, seeds **6/0/0** (W/L/T), paired permutation `p = 0.0322`. **PASS.**
- **P2a Damage deaths `p5_on` vs `p5_off`:** **−16.56 pts** [−18.91, −14.21] (22.6% vs 39.2%), Fisher `p = 2.413e-42`, **Holm `p = 9.651e-42`**, seeds **6/0/0**. **PASS.**
- **P2b Damage deaths `p5_on` vs `p5_placebo`:** **−3.68 pts** [−5.90, −1.46] (22.6% vs 26.3%), Fisher `p = 1.281e-03`, **Holm `p = 1.281e-03`**, seeds **5/1/0**. **PASS.**

---

## Plain-English Summary

1. **Structured geography finally gave whole-life memory a real job to do.** In Test 35 Pilot 1 (10×10) and Pilot 2 (16×16), uniform random food maps let reactive `p5_off` tie `p5_on`. Here, with 5 villages and a rich Central Bounty Oasis, `p5_on` beat `p5_off` by **+16.15 percentage points** and beat scrambled `p5_placebo` by **+6.28 percentage points**, winning **6 out of 6 seeds** on both.
2. **Two separate effects drove the win, and the placebo arm cleanly separated them.**
   - *Loop-breaking / dispersal effect (`p5_placebo` vs `p5_off`, +9.87 pts):* In dense home villages, reactive `p5_off` creatures get trapped in repetitive head-on bumping loops (39.2% damage deaths). Even scrambled bias breaks those loops and pushes creatures to disperse (26.3% damage deaths).
   - *True autobiographical memory content (`p5_on` vs `p5_placebo`, +6.28 pts, 6/6 seeds, Holm `p = 2.70e-06`):* With the exact same action-change rate (52.92 vs 52.71 changed actions per life) and sequence-replay rate (43.51 vs 44.05), accurate outcome memory cut **both** damage deaths (22.6% vs 26.3%) and starvation deaths (33.3% vs 36.0%), raised food eaten (44.47 vs 40.05 bites/life), and lifted survival in every single seed.
3. **The Central Bounty Oasis worked as a massive evolutionary magnet.** Roughly **21.7%–28.8%** of creatures made the trek into the central oasis (most in `p5_on` at **28.78%**). Creatures that reached the central bounty survived at **60.10%–76.60%**, compared to just **18.53%–30.38%** for homebodies who never reached it (`p <= 3.37e-86` in every arm).
4. **First contact between villages was real, heavy, and peaceful-leaning—not xenophobic.** Nearly half of all visible encounters (**45.2%–49.5%**) were with outsiders, and **71.9%–75.1%** of all physical contacts inside the central bounty were between outsiders. Across all arms, creatures moved away more often from outsiders (~48%–53%) than from own villagers (~43%–48%) and initiated roughly half as many contacts per 100 sight-steps with outsiders (10.2–15.4) as with villagers (22.6–29.2). Crucially, that exact ~5-point gap appeared identically in `p5_off` (+5.45 pts), `p5_placebo` (+5.07 pts), and `p5_on` (+5.41 pts)—meaning it came from **map geometry** (crowded home patches vs open wilderness/center), **not evolved tribalism or tag-based xenophobia**.
5. **Villages mixed heavily within 6 generations.** Roughly **38.4%–42.5%** of creatures visited another village, **69.4%–71.4%** of offspring had mixed-village parentage under purely geographic mating, and between-village tag distance narrowed from `0.6247` at Gen 0 to `0.299–0.376` by Gen 5 while remaining wider than within-village tag distance (`0.162–0.251`).

---

## Pre-Registration Lock & Integrity

- **`PLAN.md` SHA-256:** `6c2dec50e6eb5ae251e591e35a234cee7604cab0f386300593a026f5ce3ec998`
- **Lock Timestamp:** `2026-12-24T20:18:47-08:00` (PT)
- **Pre-run & Post-run Verification:** `sha256sum -c PLAN.sha256 LOCK_SHA256.txt` returned **OK** on all 7 locked files (`PLAN.md`, `t36_world.py`, `t36_run.py`, `t36_analyze.py`, `t33_base.py`, `living_loop_t17.py`, `t26_brains.py`).
- **Analysis Integrity:** `t36_analyze.py` ran cleanly (exit code 0) with zero post-run edits; every death cause (`battery`, `damage`, `temperature`) accounted for (`other = 0` in all arms).
- **Runtime:** 18 lineages (6 seeds × 3 arms × 6 generations = 8,640 creature-lives) completed in **419.0 s** wall time on 8 cores.
- **Boundary:** Manuscript v5, PhilArchive, and GitHub were **not** touched.

---

## Calibrated World Parameters (Locked Before Pilot)

Calibrated exclusively on throwaway seed `99903` (`p5_off` only, excluded from pilot results):
- **Arena:** `SIZE = 50` (**48×48 interior = 2,304 tiles**), center `(24, 24)`.
- **Villages:** 5 villages on a pentagon ring `R = 17.0` (`(41,24)`, `(29,40)`, `(10,34)`, `(10,14)`, `(29,8)`), `VILLAGE_RADIUS = 6.5`, **16 offspring/village** (`GROUP = 80` offspring + up to 80 surviving parents during childhood `t < 125`).
- **Central Bounty Oasis:** `BOUNTY_RADIUS = 6.5` around `(24, 24)`.
- **Food & Objects:** `HOME_FOOD_PER_VILLAGE = 55` (275 home tiles), `BOUNTY_FOOD = 95`, `WILD_FOOD = 70` (`N_FOOD = LEAN_FOOD_TILES = 440`, `FOOD_CHARGES = 5`, `FOOD_COOLDOWN = 2`); `N_NUT_P3 = 100`, `N_ROCK = 50`, `N_STICK = 150`, `N_HEAT = 12`, `N_COLD = 12`, `N_SLOPE = 60`.
- **Lifespan & Physics:** `GEN_STEPS = 500`, `BUF_CAP = 500`, `CONTACT_DMG = 0.025`, `CONTACT_COST = 0.002`, `WIND_DRAIN = 0.020`, `raiders = False`.
- **Neutral Heritable Village Tag:** 2D unit-circle vector `vtag`, `TAG_INIT_SD = 0.05`, `TAG_MUT_SD = 0.04`, geographic mating `MATE_SCALE = 3.0`, `NF_OTHER = 8` (initial tag weights `0.0`), `NF_CTX = 20` (`W_SOCIAL[19] = 1.8`, `W_FORAGE[19] = 0.0`).

---

## Arm-by-Arm Results (2,880 Creature-Lives per Arm; 8,640 Total)

| Arm | Survival | Wilson 95% CI | Mean Life (steps) | Starvation | Damage Deaths | Temp Deaths | Mean Food Eaten | Adj Frac (`d<=1`) | Mean NN (Surv / Dead) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| `p5_off` | **27.53%** (793/2880) | 25.93%–29.20% | 238.3 | 33.0% (950) | 39.2% (1129) | 0.3% (8) | 33.78 | 0.5239 | 4.86 / 1.95 |
| `p5_placebo` | **37.40%** (1077/2880) | 35.65%–39.18% | 272.1 | 36.0% (1036) | 26.3% (758) | 0.3% (9) | 40.05 | 0.4766 | 4.22 / 1.92 |
| `p5_on` | **43.68%** (1258/2880) | 41.88%–45.50% | 293.9 | 33.3% (958) | 22.6% (651) | 0.5% (13) | 44.47 | 0.4459 | 4.08 / 1.89 |

### Primary Holm-Corrected Comparisons (4 Tests)

| Endpoint | Comparison | Diff (pts) | 95% CI (pts) | Fisher `p` | Holm `p` | Seeds (W/L/T) | Paired Perm `p` | Status |
|---|---|---:|---|---:|---:|---|---:|---|
| **P1a Survival** | `p5_on` vs `p5_off` | **+16.15** | [+13.71, +18.58] | `1.454e-37` | **`4.363e-37`** | **6/0/0** | `0.0322` | **PASS** |
| **P1b Survival** | `p5_on` vs `p5_placebo` | **+6.28** | [+3.75, +8.82] | `1.348e-06` | **`2.697e-06`** | **6/0/0** | `0.0322` | **PASS** |
| **P2a Damage Deaths** | `p5_on` vs `p5_off` | **−16.56** | [−18.91, −14.21] | `2.413e-42` | **`9.651e-42`** | **6/0/0** | `0.0322` | **PASS** |
| **P2b Damage Deaths** | `p5_on` vs `p5_placebo` | **−3.68** | [−5.90, −1.46] | `1.281e-03` | **`1.281e-03`** | **5/1/0** | `0.1551` | **PASS** |

### Per-Seed Survival Breakdown (%)

| Seed | `p5_off` | `p5_placebo` | `p5_on` | `p5_on − p5_off` | `p5_on − p5_placebo` |
|---|---:|---:|---:|---:|---:|
| 36101 | 25.00% | 34.38% | **46.88%** | +21.88 | +12.50 |
| 36102 | 28.96% | 40.83% | **45.00%** | +16.04 | +4.17 |
| 36103 | 29.58% | 41.46% | **46.04%** | +16.46 | +4.58 |
| 36104 | 23.75% | 32.71% | **41.67%** | +17.92 | +8.96 |
| 36105 | 29.58% | 37.08% | **41.04%** | +11.46 | +3.96 |
| 36106 | 28.33% | 37.92% | **41.46%** | +13.13 | +3.54 |

---

## Central Bounty Findings

| Arm | Visited Bounty | Mean 1st Visit (tick) | Visitor Survival | Non-Visitor Survival | Fisher `p` | Food Share: Bounty / Home / Wild / Other Village |
|---|---:|---:|---:|---:|---:|---|
| `p5_off` | 21.67% (624) | 128.5 | **60.10%** | 18.53% | `3.37e-86` | 10.94% / 32.47% / 29.06% / 27.53% |
| `p5_placebo` | 27.05% (779) | 153.1 | **71.89%** | 24.61% | `1.24e-118` | 12.22% / 32.46% / 27.59% / 27.73% |
| `p5_on` | **28.78%** (829) | 154.1 | **76.60%** | 30.38% | `5.55e-116` | 11.99% / 33.30% / 28.11% / 26.60% |

---

## First-Contact Findings (Outsiders vs Own Villagers)

| Arm | Outsider Share of Visible Encounters | Move Away: Villager vs Outsider | Move Away: Low-Tag vs High-Tag | Contacts / 100 Sight (Villager / Outsider) | Lethal Kills (Villager / Outsider) | Bounty Contacts Involving Outsiders |
|---|---:|---:|---:|---:|---:|---:|
| `p5_off` | 45.17% | 42.98% / 48.43% (+5.45) | 44.02% / 46.67% (+2.65) | 29.19 / 15.37 | 755 / 369 | 74.50% (4,225/5,671) |
| `p5_placebo` | 47.90% | 45.93% / 51.00% (+5.07) | 47.02% / 49.63% (+2.61) | 24.84 / 11.92 | 594 / 214 | 75.12% (4,196/5,586) |
| `p5_on` | 49.48% | 47.61% / 53.02% (+5.41) | 49.22% / 51.39% (+2.17) | 22.58 / 10.19 | 534 / 174 | 71.85% (3,977/5,535) |

- **No emergent xenophobia or tag-based raiding:** The villager-vs-outsider avoidance gap (+5.07 to +5.45 pts) and low-tag vs high-tag gap (+2.17 to +2.65 pts) are virtually identical across `p5_off`, `p5_placebo`, and `p5_on`. That proves the gap is geographic (dense home patches vs open wilderness/center), not tag-driven hostility.
- **Unscripted lethal combat stayed massive, and memory cut it sharply:** Total direct-contact kills fell from **1,124** in `p5_off` to **808** in `p5_placebo` to **708** in `p5_on` (outsider kills dropped more than half, from **369** in `p5_off` to **174** in `p5_on`). Over **60%–66%** of all contacts across the map were food-tile contests (73,920–81,668 food contests per arm).

---

## Village Mixing, Tag Structure & Pillar 5 Memory Balance

| Arm | Mixed-Lineage Offspring | Ended Nearest Home Village | Visited Another Village | Pairwise Tag Diff Gen 0 (Within / Between) | Pairwise Tag Diff Gen 5 (Within / Between) | Pillar 5 Foraging Share (Episodes / Recalls) | Mean Changed Actions / Seq Replays |
|---|---:|---:|---:|---:|---:|---:|---:|
| `p5_off` | 70.62% | 55.80% | 38.44% | 0.0012 / 0.6247 | 0.2100 / 0.3173 | 46.12% / 0.00% | 0.00 / 0.00 |
| `p5_placebo` | 69.38% | 52.67% | 41.32% | 0.0012 / 0.6247 | 0.2513 / 0.3756 | 45.23% / 46.18% | 52.71 / 44.05 |
| `p5_on` | 71.39% | 51.39% | 42.47% | 0.0012 / 0.6247 | 0.1622 / 0.2992 | 47.64% / 48.73% | 52.92 / 43.51 |

Pillar 5 memory achieved a clean **~48/52 foraging-to-social balance** (138.12 foraging vs 151.81 social episodes; 132.09 vs 138.95 recalls in `p5_on`).

---

## Recommended Next Step

Run a **pre-registered Confirmatory Test 36** on **12 fresh seeds** (`36201–36212`) with the exact same locked world parameters—adding a 4th **random-noise dispersal control** (or keeping the 3-arm design with tighter `p5_on` vs `p5_placebo` power) so the +6.28 pt true-memory win over scrambled placebo and +16.15 pt win over no-memory are confirmed at thesis-grade power before touching Manuscript v5, PhilArchive, or GitHub.
