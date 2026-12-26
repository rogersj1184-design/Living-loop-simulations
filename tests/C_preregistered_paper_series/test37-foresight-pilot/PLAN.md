# Living Loop Test 37 Pilot — Predictive Foresight & Internal Low-Energy Warning ("Stomach Growl")
**Pre-Registered Plan (PILOT / EXPLORATORY)**
Written Dec 26, 2026 (PST), BEFORE any pilot seed (`37101–37106`) was executed.
Prepared by Nori (AI research partner) for James Earl Rogers IV.

## Label
**PILOT / EXPLORATORY (Pre-Registered)** — locked with SHA-256 hashes before running any pilot seed. Manuscript v6, PhilArchive, and GitHub remain untouched during this pilot.

## Research Question & Motivation
In Confirmatory Test 36 (12 fresh seeds `36201–36212`, 17,280 creature-lives) on the five-village Central Bounty Oasis world (`t36_world.py`, SHA-256 `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507`), true whole-life Pillar 5 memory (`p5_on`) cut contact/object damage deaths sharply (**37.22% -> 22.60%**) and raised overall survival to **43.37%**, **but battery/starvation deaths stayed completely flat at ~33.4% across all three arms** (`p5_off` **33.44%**, `p5_placebo` **35.28%**, `p5_on` **33.37%**).

Why? Pillar 5 v2 only biases the *single next move* from immediate 10-step episode outcomes. When a creature is out of sight of food in sparse wilderness or a depleted home patch, every single 10-step step drains roughly the same battery, so 1-step recall cannot see that a multi-step trajectory leads back to food.

Following James Earl Rogers IV's Dec 24, 2026 insight ("stomach growl / 2-minute warning"): prediction is most of why organisms remember. An internal low-energy warning derived strictly from the creature's own bodily battery and drain rate should trigger **multi-step episodic self-lookahead** over the creature's own lived episodes before the tank runs dry.

## Strict Zero-Scripted-Behavior Rule ("No Sparking Anything")
- **ZERO** hardcoded food coordinates, **ZERO** oracle maps, **ZERO** scripted "walk toward center/home when hungry" rules.
- The internal warning uses **only** the creature's own internal bodily readings: current `battery` and an exponentially weighted moving average of its own recent battery drain (`bat_drain_ema`) to estimate internal steps-to-empty (`tte = battery / max(bat_drain_ema, 0.005)`).
- Multi-step lookahead simulates `H_ROLL = 3` episodic hops (3 × `WINDOW=10` = 30 steps) **strictly over the creature's own recorded lived episodes** `(start_pos -> end_pos, energy_outcome, salience)`.

## Three-Arm Experimental Design (Exact Test 36 World)
All three arms share the exact locked Test 36 world physics, 5-village Central Bounty geography, neutral heritable village tags, and real 1-step Pillar 5 v2 memory (`memory="on"`):
1. **`p5_on` (Baseline):** Exact Test 36 1-step Pillar 5 v2 baseline (`foresight="off"`). Verified bit-for-bit identical to `T36World(..., "p5_on")` on throwaway seed `99999`.
2. **`p5_foresight_placebo` (Matched-Compute Placebo):** Exact `p5_on` + identical internal warning trigger + identical `H_ROLL = 3` multi-step rollout loop and action-bias scaling, **except** episode end-positions (`fe_plac_pos1`), energy outcomes (`fe_plac_out`), and saliences (`fe_plac_sal`) are online Fisher-Yates shuffled across the creature's stored episodes (matched compute, matched trigger rate, zero real predictive transition content).
3. **`p5_foresight` (Treatment):** Exact `p5_on` + internal low-energy warning + `H_ROLL = 3` multi-step episodic self-lookahead over the creature's real lived episodes.

## Exact World & Foresight Parameters
### Locked Test 36 World Parameters (Zero Drift)
- `SIZE = 50` (48×48 interior), `CENTER = (24, 24)`, `N_VILLAGES = 5`, `PER_VILLAGE = 16`, `GROUP = 80` offspring/generation (+ surviving parents during childhood `t < 125`).
- `HOME_FOOD_PER_VILLAGE = 55`, `BOUNTY_FOOD = 95`, `WILD_FOOD = 70` (`N_FOOD = 440`, `FOOD_CHARGES = 5`, `FOOD_COOLDOWN = 2`).
- `GEN_STEPS = 500`, `BUF_CAP = 500`, `WINDOW = 10`, `SEQ_LEN = 3`, `K_RECALL = 7`, `GAIN_SOCIAL = 1.5`, `GAIN_FORAGE = 0.6`, `BIAS_CLIP = 1.5`, `CONTACT_DMG = 0.025`, `CONTACT_COST = 0.002`, `WIND_DRAIN = 0.020`, `raiders = False`.

### Test 37 Internal Warning & Multi-Step Lookahead Parameters
- Internal bodily drain sensor: `DRAIN_INIT = 0.020`, `DRAIN_EMA_ALPHA = 0.15`, `DRAIN_FLOOR = 0.005`.
- Internal warning trigger ("stomach growl"): `warn_on = (battery <= 0.60) and ((tte <= 22.0) or (battery <= 0.35))`, where `WARN_BAT_MAX = 0.60`, `WARN_BAT_MIN = 0.35`, `WARN_TTE = 22.0`.
- Urgency scaling: `urgency = clip(max((22.0 - tte)/22.0, (0.35 - battery)/0.35), 0.15, 1.0)`.
- Activation scope: calm foraging domain (`dom == 0`) when NOT currently standing on an active food tile (`tile != FOOD`), so foresight never overrides immediate combat/danger avoidance or eating on food.
- Multi-step episodic rollout: `H_ROLL = 3` hops, `GAMMA_ROLL = 0.85`, `K_ROLL = 5` nearest episodes per hop within `ROLL_MAX_DIST = 0.18` (9 tiles), `ROLL_MIN_MATCH = 2`, inverse-square proximity weighting `sal / (dist + 0.02)^2`, optimistic trajectory chaining to `pos1` of the highest-scoring matched episode.
- Action bias (over candidate actions `N, E, S, W, REST`): z-normalized with noise floor `0.15`, `FORESIGHT_GAIN = 0.90`, `FORESIGHT_CLIP = 1.50`, added to `p5_on` bias and clipped to `[-BIAS_CLIP - 1.0, BIAS_CLIP + 1.0]`.

## Fixed Pilot Sample Size & Seeds
- **Fresh fixed seeds (6):** `37101, 37102, 37103, 37104, 37105, 37106`
- **Arms (3):** `p5_on`, `p5_foresight_placebo`, `p5_foresight`
- **Scale:** 18 lineages × 6 generations × 80 offspring = **8,640 creature-lives** (**2,880 per arm**), matching Test 36 Pilot scale directly.

## Pre-Registered Primary Endpoints & Statistical Methods
Four primary hypotheses tested with two-sided **Fisher exact tests** and **Holm-Bonferroni correction** across the 4 primary endpoints (`alpha = 0.05`), alongside **Wilson 95% confidence intervals** and **paired seed-level win/loss/tie counts** (6 paired seeds):
- **P1a (Battery deaths vs baseline):** `p5_foresight` battery-death rate < `p5_on` battery-death rate (Holm `p < 0.05` AND lower in `>= 4/6` seeds).
- **P1b (Battery deaths vs placebo):** `p5_foresight` battery-death rate < `p5_foresight_placebo` battery-death rate (Holm `p < 0.05` AND lower in `>= 4/6` seeds).
- **P2a (Overall survival vs baseline):** `p5_foresight` survival rate > `p5_on` survival rate (Holm `p < 0.05` AND higher in `>= 4/6` seeds).
- **P2b (Overall survival vs placebo):** `p5_foresight` survival rate > `p5_foresight_placebo` survival rate (Holm `p < 0.05` AND higher in `>= 4/6` seeds).

### Secondary & Mechanism Metrics (Descriptive)
- Mean lifespan, damage-death rate, food eaten per life, Central Bounty visitor fraction & bounty survival, mean battery, internal warning steps/life, foresight rollouts/life, foresight bias steps/life, foresight-changed actions/life, and paired seed permutation p-values.

## Explicit PASS / MIXED / FAIL Verdict Rules
- **PASS:** All 4 primary endpoints (`P1a, P1b, P2a, P2b`) achieve Holm `p < 0.05` in the predicted direction AND `>= 4/6` paired seed wins. Proceed to 12-seed Confirmatory Test 37 with zero parameter drift.
- **MIXED:** 1–3 primary endpoints pass, OR battery deaths drop significantly without a net survival gain (e.g., offset by higher damage deaths), OR `p5_foresight` beats `p5_on` without beating `p5_foresight_placebo`. Report plainly and diagnose before deciding whether to iterate on a new Pilot.
- **FAIL / NULL:** 0 primary endpoints pass (or `p5_foresight` underperforms `p5_on` or `p5_foresight_placebo`). Report honestly as a null result with zero post-hoc retuning.
