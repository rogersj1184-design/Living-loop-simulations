# Living Loop Test 37 Pilot v2 — Global Self-Recall Homing on Internal Low-Energy Warning
**Pre-Registered Plan (PILOT / EXPLORATORY)**
Written Dec 26, 2026 (PST), BEFORE any Pilot v2 seed (`37201–37206`) was executed.
Prepared by Nori (AI research partner) for James Earl Rogers IV.

## Label
**PILOT / EXPLORATORY (Pre-Registered)** — locked with SHA-256 hashes before running any Pilot v2 seed. Manuscript v6, PhilArchive, and GitHub remain untouched.

## Motivation from Test 37 Pilot v1
In Test 37 Pilot v1 (`37101–37106`, 8,640 creature-lives), real 3-hop local episodic foresight significantly beat its matched-compute shuffled placebo on battery/starvation deaths (**32.36% vs 36.18%**, −3.82 pp, Holm `p = 0.00989`, 5/6 seeds), confirming genuine predictive content. However, it only nudged starvation down **−1.22 pp** vs `p5_on` (Holm `p = 0.681`) because restricting lookahead to a 9-tile local radius caused rollouts to fire on only **10.91 of 55.82** warning steps and changed only **2.71 actions per 500-step life**.

**Pilot v2** directly addresses that bottleneck with **Global Self-Recall Homing**: when the creature's own internal stomach-growl warning fires, it scans its **entire own lived episode buffer** (no 9-tile cap) for its best positive-energy lived foraging episode and holds a sustained directional homing bias toward that self-experienced coordinate until it eats/recovers, immediate danger interrupts (`dom == 1`), or it arrives without finding food (marking that spot stale for the current warning bout).

## Strict Zero-Scripted-Behavior Rule ("No Sparking Anything")
- **ZERO** hardcoded food coordinates, **ZERO** oracle maps, **ZERO** scripted navigation rules.
- Internal warning uses strictly the creature's own bodily `battery` and `bat_drain_ema` (`tte = battery / max(bat_drain_ema, 0.005)`).
- Homing targets come **strictly** from coordinates the creature personally experienced gaining energy at during its own lived episodes.

## Three-Arm Design (Exact Locked Test 36 World)
1. **`p5_on` (Baseline):** Exact locked Test 36 1-step Pillar 5 v2 baseline (`foresight="off"`). Verified **0 bit-for-bit diffs** vs `T36World` on throwaway seed `99999`.
2. **`p5_foresight_placebo` (Matched-Compute Placebo):** Exact `p5_on` + identical internal warning + identical global buffer scan + identical sustained homing + staleness-clear loop, **except** `fe_plac_out` and `fe_plac_sal` are online Fisher-Yates shuffled across the creature's own visited coordinates `fe_plac_pos1` (same visited coordinate distribution, same payoff distribution, zero true payoff-to-location link).
3. **`p5_foresight` (Treatment):** Exact `p5_on` + internal low-energy warning + global self-recall sustained homing over the creature's real lived episodes.

## Exact Parameters
- **Locked Test 36 World:** `t36_world.py` byte-for-byte identical (SHA-256 `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507`). `SIZE=50`, 5 villages, Central Bounty Oasis, 440 food tiles, `GROUP=80`, `GEN_STEPS=500`, `raiders=False`.
- **Internal Warning:** `DRAIN_INIT=0.020`, `DRAIN_EMA_ALPHA=0.15`, `DRAIN_FLOOR=0.005`, `WARN_BAT_MAX=0.60`, `WARN_BAT_MIN=0.35`, `WARN_TTE=22.0`, `URGENCY_FLOOR=0.35`.
- **Global Self-Recall Homing:** `MIN_EP_OUT=0.25`, `DIST_DECAY=0.12` (6 tiles), `ARRIVE_RADIUS=1.5` tiles, `STALE_CLUSTER_R=2.5` tiles, `HOME_MAX_STEPS=25`, `HOME_GAIN=1.60`, `HOME_CLIP=1.80`. Active when `warn_on` is True, `dom == 0`, and `tile != FOOD`.

## Fixed Sample Size & Seeds
- **6 fresh unused seeds:** `37201, 37202, 37203, 37204, 37205, 37206`
- **Scale:** 18 lineages × 6 generations × 80 offspring = **8,640 creature-lives** (**2,880 per arm**).

## Pre-Registered Primary Endpoints & Decision Gate
Four primary hypotheses tested with two-sided **Fisher exact tests** and **Holm-Bonferroni correction** (`alpha = 0.05`), Wilson 95% CIs, and paired seed-level checks (`>= 4/6` seeds):
- **P1a:** Battery deaths `p5_foresight` < `p5_on` (Holm `p < 0.05` & `>= 4/6` seeds).
- **P1b:** Battery deaths `p5_foresight` < `p5_foresight_placebo` (Holm `p < 0.05` & `>= 4/6` seeds).
- **P2a:** Overall survival `p5_foresight` > `p5_on` (Holm `p < 0.05` & `>= 4/6` seeds).
- **P2b:** Overall survival `p5_foresight` > `p5_foresight_placebo` (Holm `p < 0.05` & `>= 4/6` seeds).

### Stage 2 Decision Gate
- **GO to 18-seed Confirmatory Test 37 (zero code edits):** All 4 primary endpoints PASS, OR both battery-death endpoints (`P1a` + `P1b`) PASS with positive survival improvement on both `P2a` and `P2b` and `>= 4/6` seeds on starvation.
- **NO-GO:** If `P1a` fails, stop after Pilot v2 and report the honest diagnostic outcome.
