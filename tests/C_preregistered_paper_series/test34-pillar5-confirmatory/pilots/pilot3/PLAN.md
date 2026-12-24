# Test 34 Pilot 3 Plan: Complete Whole-Life Autobiographical Memory (Pillar 5 v2) + Dedicated Predator Perception
**PILOT / EXPLORATORY. Not confirmatory, not pre-registered, not a locked result.**
Created Dec 23, 2026. Prepared by Nori, James's AI research partner.

## Question
In Test 34 Pilot 2, a narrow version of Pillar 5 (recording only ~39 raid-only snippets per 400-step life, using single-step action nudges swamped by 12-step energy drift, while painting raiders onto the `WALL` tile channel) showed no benefit over memory-off or a scrambled placebo (29.8% off vs 32.7% on vs 33.3% placebo).
Pilot 3 asks: when creatures have (1) a **dedicated predator sensory channel** (raiders distinct from both `HAZARD` nuts and `WALL` stacks in the brain's own input vector across all arms) and (2) **complete whole-life autobiographical memory** (recording every step of the 400-step life with salience weighting, domain-separated threat vs. foraging outcomes, and interruptible 3-step lived-sequence replay), does real lived memory outperform both memory-off and a scrambled whole-life placebo?

## Prediction (exploratory)
- Real whole-life Pillar 5 (`p5_on`) will beat both `p5_off` and `p5_placebo` on overall survival and/or damage deaths, and show within-life adaptation (better Wave 4 vs Wave 1 raid survival/unharmed rate, lower strikes, or stronger cover/avoidance/foraging habits) without a battle erasing everyday foraging memory.
- If `p5_on` fails to beat `p5_placebo`, that is an honest null result showing that this whole-life memory design still does not confer a selective advantage over random bias/replay of the same magnitude.

## Exact Settings
- Base physics & raiders: verbatim `code/t34_world.py` (SHA-256 `67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649`). General material physics (mass, volume, hardness, toughness, wind porosity, opacity), 4 raid waves/life (`t = 70, 155, 240, 325`), 24 steps each, 0.25 damage, 3-step strike cooldown. Zero pre-coded fort/wall/flee/hide recipes; full free will.
- **Dedicated Predator Perception (identical in all 3 arms):**
  - Live raiders are NOT painted onto the tile view as `HAZARD` (nuts) or `WALL` (stacks); the tile view shows the true underlying terrain/stack.
  - Brain B's action-relative sensory vector `Phi` is extended from 36 to 42 columns with 6 dedicated predator features (cols 36-41):
    - col 36: `pred_vis` (1 if nearest live raider is within `CREATURE_SIGHT = 6` and has clear line of sight, else 0)
    - col 37: `pred_prox` (`1 - min(d, 6)/6` when visible, else 0)
    - col 38: `pred_dest` (1 for move actions whose destination tile holds a live raider, else 0)
    - col 39: `pred_closer` (`+1` move closer to nearest visible raider, `-1` move away, `0` otherwise)
    - col 40: `pred_adj` (1 if a live raider is at Manhattan distance <= 1, else 0)
    - col 41: `pred_hidden` (1 if a live raider is within 6 tiles and blocked from LOS by opaque cover, else 0)
  - Initial weights for cols 36-41 are 0.0 (padding `B_1.npy` from shape `(4, 36)` to `(4, 42)`), identical across all 3 arms.
- **Complete Whole-Life Autobiographical Memory (`p5_on`):**
  - Records EVERY step of the 400-step life (`BUF_CAP = 400`, no forgetting/eviction within a life, cleared at birth).
  - Context vector (18 normalized features): predator present (within 8), predator visible, predator distance, predator bearing, predator hidden (no LOS), recently struck (<= 12 steps), adjacent opaque cover count, current stack height, wind sheltered, carrying object, adjacent material present, food known, food distance, standing on food, battery, damage, in wind, x/SIZE, y/SIZE (19 features total).
  - Stores both first egocentric action and 3-step egocentric action sequence (`SEQ_LEN = 3`), egocentric relative to nearest raider in threat domain and relative to nearest food (or cardinal if none) in foraging domain.
  - Delayed outcome window `WINDOW = 10` steps (or death), cleanly domain-separated:
    - Threat domain (raider within 8 tiles or struck within 12 steps): `threat_out = -3.0 * delta_damage - 2.0 * died_damage + 0.35 * escaped_los_unharmed + 0.15 * survived_unharmed_near_raider` (zero routine eating/battery noise).
    - Foraging domain (safe steps): `forage_out = 2.0 * delta_battery + 0.5 * ate_in_window - 1.5 * died_battery`.
  - Salience weighting: routine step = 1.0; high-stakes foraging (battery gain >= 0.15 or battery < 0.25) = 2.5; close raid encounter unharmed (d <= 3) = 3.0; took damage or died = 4.0.
  - Recall: queries full personal buffer within the active domain using domain-weighted RMS distance (`MATCH_MAX_DIST = 0.40`, top `K_RECALL = 7`, `MIN_MATCH = 3`), salience-weighted action bias (`GAIN_THREAT = 1.5`, `GAIN_FORAGE = 0.6`, clipped to `[-1.5, +1.5]`) added to Brain B Q-values.
  - Soft interruptible sequence replay: when the chosen action matches the first action of the highest-value positive lived episode in the recalled set (salience >= 1.5, outcome > recalled mean + 0.05, sequence len >= 2), queues its remaining 1-2 lived steps mapped to current absolute actions as a soft Q-value bonus (`SEQ_BONUS_THREAT = 1.0`, `SEQ_BONUS_FORAGE = 0.5`) so Brain B can still override if immediate survival requires it; automatically cancelled if threat state changes abruptly (raider appears during safe replay, or creature is struck / raider vanishes during threat replay).
- **Placebo (`p5_placebo`):** Identical whole-life buffer, domain separation, salience distribution, bias gain, and sequence replay machinery, except outcomes and salience weights are uniformly randomly permuted within each domain (exact incremental Fisher-Yates shuffle), breaking all link to actual lived consequences.
- **Arms:** `p5_off`, `p5_on`, `p5_placebo` (all with raiders ON, curiosity ON, dedicated predator perception ON).
- **Seeds & Scale:** Fresh PILOT seeds `34301, 34302, 34303` (never confirmatory; distinct from Pilot 1 `34101-34103` and Pilot 2 `34201-34203`). 25 generations x 8 creatures = 600 creature-lives/arm (1,800 total).
- **Verification before pilot:** (a) Dedicated predator perception unit check confirming raiders, nuts (`HAZARD`), and rock stacks (`WALL`) produce 3 distinct `Phi` vectors; (b) 3-generation smoke test verifying ~200-400 whole-life episodes/survivor in `p5_on`, recalls & sequence replays in both foraging and threat domains, 0 recalls in `p5_off`, and clean outcome shuffling in `p5_placebo`.

## Pass / Fail Guide (exploratory only)
- **Signal worth pursuing to confirmatory:** `p5_on` beats BOTH `p5_off` and `p5_placebo` on survival (Holm p < 0.05 or clear consistent directional gain across all 3 seeds) AND/OR shows a clean within-life Wave 4 vs Wave 1 improvement over `p5_off` and `p5_placebo`.
- **Null / inconclusive:** `p5_on` does not beat `p5_placebo` or differences are within noise (Holm p >= 0.05). Report honestly without spinning.
