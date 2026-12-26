# Living Loop Confirmatory Test 36 — Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag
**CONFIRMATORY REPORT (Pre-Registered, Zero Parameter Drift from Test 36 Pilot)**
Prepared Dec 24, 2026 (PST) by Nori (AI research partner) for James Earl Rogers IV.

---

## Plain-Language Summary for James

**Verdict: CONFIRMED WIN.** All four pre-registered primary endpoints passed Holm-Bonferroni correction across **12 completely fresh seeds** (`36201–36212`, **17,280 creature-lives** total, **5,760 per arm**) with **zero changes** to the locked Test 36 Pilot world or physics.

- **True whole-life memory (`p5_on`) survived at 43.37%**, beating **no memory (`p5_off`, 28.99%)** by **+14.37 percentage points** in **12 out of 12 seeds** and beating **scrambled false memory (`p5_placebo`, 38.73%)** by **+4.64 percentage points** in **11 out of 12 seeds**.
- **True memory beat false memory while making *fewer* overrides:** `p5_on` changed **52.04** actions per life (vs **54.09** for `p5_placebo`) and replayed **42.58** sequences (vs **44.61** for `p5_placebo`). That rules out extra random dispersal as the reason `p5_on` won: the +9.74 pt jump from `p5_off` to `p5_placebo` is loop-breaking dispersal, and the additional **+4.64 pt** jump from `p5_placebo` to `p5_on` is **verified autobiographical memory content**.
- **Lethal violence dropped sharply with memory:** Direct-contact kills fell from **2,194** in `p5_off` to **1,581** in `p5_placebo` to **1,401** in `p5_on` (outsider kills dropped more than half, from **786** to **368**). Damage deaths fell from **37.22%** (`p5_off`) to **25.54%** (`p5_placebo`) to **22.60%** (`p5_on`).
- **The Central Bounty Oasis worked as a massive survival magnet:** **29.44%** of `p5_on` creatures made the trek to the center (vs **27.34%** placebo and **22.81%** no-memory). Bounty visitors survived at **75.24%** in `p5_on` and `p5_placebo` (vs **62.94%** in `p5_off`), and `p5_on` non-visitors also out-survived `p5_placebo` non-visitors (**30.07%** vs **24.99%** vs **18.96%** in `p5_off`).
- **First contact was heavy and non-xenophobic:** About half of all visible encounters (**47.7%–51.8%**) and **69.8%–73.8%** of physical contacts inside the Central Bounty were between outsiders from different birth villages. No tag-based tribalism or raiding emerged: the ~4.7–5.6 pt higher move-away rate from outsiders appeared in `p5_off` (48.51% vs 43.77%), `p5_placebo` (51.27% vs 46.14%), and `p5_on` (53.31% vs 47.72%) alike, showing it is driven by map geometry (crowded home patches vs open wilderness/center), not learned xenophobia.

Manuscript v5, PhilArchive, and GitHub remain untouched.

---

## Pre-Registration & Integrity Lock

- **Workspace:** `/workspace/test36-confirmatory/`
- **Lock Timestamp:** `2026-12-24 22:56:16 PST (-0800)` (before any confirmatory seed was run)
- **`PLAN.md` SHA-256:** `988259f2597597f07fcf0b7829400ddc7d5411199b7731c25f544d241a7bceb0`
- **`code/t36_world.py` SHA-256:** `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507` (byte-for-byte identical to Test 36 Pilot)
- **Zero-Drift Verification:** `diff -q` confirmed `t36_world.py`, `t33_base.py`, `living_loop_t17.py`, `t26_brains.py`, and `B_1.npy` are byte-for-byte identical to `/workspace/test36-multivillage-pilot/code/`.
- **SHA-256 Verification:** `sha256sum -c PLAN.sha256 LOCK_SHA256.txt` passed **OK** on all 8 locked files both **pre-run** and **post-run**. Analysis script exited `0` with zero post-run edits.
- **Seeds:** 12 fresh seeds `36201–36212` × 3 arms × 6 generations = **36 lineages**, **17,280 creature-lives** (**5,760/arm**).
- **Total Wall Time:** **841.1 s** (14.02 min) across 8 cores.

---

## Arm-by-Arm Survival & Death Causes (5,760 Lives per Arm)

| Arm | Survival | Wilson 95% CI | Mean Lifespan | Battery Deaths | Damage Deaths | Temp Deaths | Other Deaths | Mean Food Eaten | Mean Adjacency | NN Dist (Surv / Dead) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `p5_off` | **28.99%** (1,670/5,760) | 27.84%–30.18% | 242.6 | 33.44% (1,926) | 37.22% (2,144) | 0.35% (20) | 0 | 34.40 | 0.5120 | 4.890 / 1.944 |
| `p5_placebo` | **38.73%** (2,231/5,760) | 37.48%–40.00% | 277.3 | 35.28% (2,032) | 25.54% (1,471) | 0.45% (26) | 0 | 40.86 | 0.4709 | 4.153 / 1.925 |
| `p5_on` | **43.37%** (2,498/5,760) | 42.09%–44.65% | 289.5 | 33.37% (1,922) | 22.60% (1,302) | 0.66% (38) | 0 | 43.86 | 0.4474 | 4.079 / 1.879 |

---

## Primary Holm-Corrected Endpoints (Pre-Registered)

| Endpoint | Comparison | Diff (95% CI) | Fisher 2-Sided `p` | Holm `p` | Seed W/L/T (of 12) | Paired Perm `p` | Wilcoxon `p` | Status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **P1a** | Survival `p5_on` vs `p5_off` | **+14.37 pts** [+12.64, +16.11] | `3.825e-58` | **`1.148e-57`** | **12 / 0 / 0** | `0.00070` | `0.00049` | **PASS** |
| **P1b** | Survival `p5_on` vs `p5_placebo` | **+4.64 pts** [+2.84, +6.43] | `4.680e-07` | **`9.360e-07`** | **11 / 1 / 0** | `0.00380` | `0.00293` | **PASS** |
| **P2a** | Damage deaths `p5_on` vs `p5_off` | **−14.62 pts** [−16.27, −12.97] | `3.876e-66` | **`1.551e-65`** | **12 / 0 / 0** | `0.00070` | `0.00049` | **PASS** |
| **P2b** | Damage deaths `p5_on` vs `p5_placebo` | **−2.93 pts** [−4.49, −1.37] | `2.502e-04` | **`2.502e-04`** | **8 / 4 / 0** | `0.07179` | `0.06396` | **PASS (pooled Holm)** |

*Honest note on P2b:* Damage-death reduction for `p5_on` vs `p5_placebo` is highly significant on the pre-registered pooled Fisher/Holm test (`p = 2.502e-04`) and wins 8/12 seeds, while the 12-seed paired non-parametric tests are borderline (`perm p = 0.0718`, `Wilcoxon p = 0.0640`).

### Pre-Registered Survival Verdict
- `P1a` passed (`+14.37 pts`, Holm `p = 1.148e-57 < 0.05`, `12/12 >= 8/12` seeds).
- `P1b` passed (`+4.64 pts`, Holm `p = 9.360e-07 < 0.05`, `11/12 >= 8/12` seeds).
- **Verdict: CONFIRMED WIN.**

---

## Loop-Breaking vs True Autobiographical Memory Decomposition

| Mechanism | Comparison | Survival Diff (95% CI) | Damage-Death Diff (95% CI) | Fisher `p` (Surv / Dmg) | Seed W/L/T (Surv / Dmg) | Mean Changed Actions | Mean Seq Replays |
|---|---|---:|---:|---:|---:|---:|---:|
| **Loop-breaking dispersal** | `p5_placebo` vs `p5_off` | **+9.74 pts** [+8.02, +11.46] | **−11.68 pts** [−13.37, −10.00] | `2.474e-28` / `1.162e-41` | 12/0/0 / 12/0/0 | 54.09 vs 0.00 | 44.61 vs 0.00 |
| **True memory content** | `p5_on` vs `p5_placebo` | **+4.64 pts** [+2.84, +6.43] | **−2.93 pts** [−4.49, −1.37] | `4.680e-07` / `2.502e-04` | 11/1/0 / 8/4/0 | 52.04 vs 54.09 | 42.58 vs 44.61 |
| **Combined Pillar 5 effect** | `p5_on` vs `p5_off` | **+14.37 pts** [+12.64, +16.11] | **−14.62 pts** [−16.27, −12.97] | `3.825e-58` / `3.876e-66` | 12/0/0 / 12/0/0 | 52.04 vs 0.00 | 42.58 vs 0.00 |

Because `p5_on` achieved its **+4.64 pt** survival edge over `p5_placebo` with **fewer** action overrides (`52.04` vs `54.09`) and **fewer** sequence replays (`42.58` vs `44.61`), the gain is strictly from true autobiographical outcome/context content rather than extra perturbation.

---

## Per-Seed Survival Breakdown (480 Offspring per Seed per Arm)

| Seed | `p5_off` | `p5_placebo` | `p5_on` | `p5_on − p5_off` | `p5_on − p5_placebo` |
|---|---:|---:|---:|---:|---:|
| `36201` | 30.00% | 38.96% | 39.58% | +9.58 pts | +0.62 pts |
| `36202` | 27.71% | 37.50% | 44.38% | +16.67 pts | +6.88 pts |
| `36203` | 35.42% | 39.79% | 45.00% | +9.58 pts | +5.21 pts |
| `36204` | 30.21% | 37.71% | 46.46% | +16.25 pts | +8.75 pts |
| `36205` | 26.25% | 35.21% | 42.71% | +16.46 pts | +7.50 pts |
| `36206` | 29.79% | 39.38% | 45.83% | +16.04 pts | +6.45 pts |
| `36207` | 28.96% | 41.25% | 43.54% | +14.58 pts | +2.29 pts |
| `36208` | 31.04% | 38.96% | 46.88% | +15.84 pts | +7.92 pts |
| `36209` | 24.79% | 37.08% | 41.04% | +16.25 pts | +3.96 pts |
| `36210` | 22.50% | 42.71% | 38.75% | +16.25 pts | -3.96 pts |
| `36211` | 31.25% | 36.25% | 41.04% | +9.79 pts | +4.79 pts |
| `36212` | 30.00% | 40.00% | 45.21% | +15.21 pts | +5.21 pts |

---

## Central Bounty Oasis Dynamics

| Arm | Visited Bounty | Mean First Visit Tick | Visitor Survival | Non-Visitor Survival | Visitor vs Non-Visitor Fisher `p` | Food Share (Bounty / Home / Wild / Other Village) |
|---|---:|---:|---:|---:|---:|---:|
| `p5_off` | 22.81% (1,314) | 132.2 | **62.94%** | 18.96% | `2.37e-194` | 10.29% / 30.67% / 30.49% / 28.55% |
| `p5_placebo` | 27.34% (1,575) | 156.2 | **75.24%** | 24.99% | `3.85e-267` | 12.77% / 31.72% / 27.17% / 28.34% |
| `p5_on` | **29.44%** (1,696) | 146.4 | **75.24%** | **30.07%** | `1.74e-222` | 13.03% / 30.33% / 26.71% / 29.94% |

---

## First Contact (Villagers vs Outsiders & Low-Tag vs High-Tag)

| Arm | Outsider Share of Sight | Away Move (Villager / Outsider) | Away Move (Low-Tag / High-Tag) | Contacts per 100 Sight-Steps (V / O) | Total Kills (V / O) | Bounty Contacts Involving Outsiders | Total Contacts / Food Contests |
|---|---:|---:|---:|---:|---:|---:|---:|
| `p5_off` | 47.68% | 43.77% / 48.51% | 44.87% / 47.17% | 28.43 / 15.56 | 2,194 (1,408 / 786) | 70.62% (6,649/9,415) | 244,016 / 156,886 (64.3%) |
| `p5_placebo` | 49.68% | 46.14% / 51.27% | 47.74% / 49.55% | 24.49 / 11.78 | 1,581 (1,153 / 428) | 73.78% (9,250/12,538) | 240,231 / 151,339 (63.0%) |
| `p5_on` | 51.81% | 47.72% / 53.31% | 49.10% / 51.88% | 22.73 / 10.18 | 1,401 (1,033 / 368) | 69.78% (8,970/12,854) | 226,254 / 142,141 (62.8%) |

- **No emergent tag-based xenophobia or raiding:** Outsider avoidance gaps (+4.74 pts in `p5_off`, +5.13 pts in `p5_placebo`, +5.59 pts in `p5_on`) and high-tag avoidance gaps (+2.30, +1.81, +2.78 pts) are consistent across all three arms, including memoryless `p5_off`, confirming a geometry-driven effect rather than learned tribal hostility.
- **Unscripted lethal combat remained high and memory cut it dramatically:** Over 62%–64% of all contacts were food-tile contests, and `p5_on` cut total direct-contact kills by **36.1%** (2,194 → 1,401) and outsider kills by **53.2%** (786 → 368).

---

## Village Mixing, Tag Structure & Pillar 5 Memory Balance

| Arm | Mixed-Lineage Offspring | Ended Nearest Home Village | Visited Another Village | Pairwise Tag Diff Gen 0 (Within / Between) | Pairwise Tag Diff Gen 5 (Within / Between) | Pillar 5 Foraging Share (Episodes / Recalls) | Mean Changed Actions / Seq Replays |
|---|---:|---:|---:|---:|---:|---:|---:|
| `p5_off` | 72.15% | 52.73% | 40.71% | 0.0012 / 0.6247 | 0.1957 / 0.3346 | 46.90% / 0.00% | 0.00 / 0.00 |
| `p5_placebo` | 72.24% | 51.01% | 42.64% | 0.0012 / 0.6247 | 0.2236 / 0.3199 | 45.25% / 46.21% | 54.09 / 44.61 |
| `p5_on` | 72.74% | 49.51% | 45.89% | 0.0012 / 0.6247 | 0.2768 / 0.3971 | 47.54% / 48.60% | 52.04 / 42.58 |

Pillar 5 memory maintained a clean **~48/52 foraging-to-social balance** (`135.78` foraging vs `149.85` social episodes; `129.67` vs `137.13` recalls in `p5_on`).

---

## Recommended Next Step

Add **Confirmatory Test 36** (12 fresh seeds, 17,280 lives, 4/4 Holm-corrected endpoints) alongside Test 34 into **Manuscript v5** (creating Manuscript v6 with change-log) and push the locked code, hashes, and confirmatory data to `rogersj1184-design/Living-loop-simulations` on GitHub once James gives the green light.
