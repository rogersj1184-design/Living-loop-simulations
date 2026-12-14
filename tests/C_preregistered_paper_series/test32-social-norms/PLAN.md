# Test 32 PLAN - LOCKED

LOCKED Dec 14, 2026, 10:58 AM PT, after James approved locking and running the confirmatory study (Dec 14, 2026,
10:57 AM PT). The SHA-256 of this file is recorded in DESIGN.md, README.md and LOCK.txt.

History: draft written Dec 14, 2026, after pilot 1 (pilot/, seeds 32001-32004); updated the same day after outcome
learning was added (approved by James), after pilot 2 (pilot2/, seeds 32011-32014), and after James decided the
learning rate is per-creature and heritable (pilot 3, seeds 32021-32024).

Acknowledged by James before locking: the capacity_control social decline seen in the pilots, and that the
fast-learner (learning rate vs norm leadership) question rests on pilots with only 4 lineages per cell.

## Question
Across generations in a shared leisure world, does social copying of successful peers (culture) produce a different
trajectory of group outcomes and norms than inheritance from parents (genes)? And do self, feelings and replay
(core_plus_three) change that, compared with matched-memory capacity_control?

## Setup (details in DESIGN.md)
- 8 creatures on the shared Test 31 A3 leisure world; 400 steps per generation; 10 generations per lineage.
- Tokens: observers within 3 tiles give with p = sigmoid(-1 + w . f); each token +0.05 TD reward to the receiver.
- Seeded norm: respect, kindness, cooperation at weight 1.0; five non-seeded features start at 0.
- Outcome learning: 20 steps after giving a token, the giver scores 0.5 x receiver battery change (death = -1) +
  0.5 x group mean battery change (dead = 0), compares with its running baseline, and updates every active feature
  (seeded and non-seeded): w_k += lr x advantage x f_k, clipped to [-3, 3], where lr is the creature's own rate.
- Learning rate (declared primary design; James's decision, motivated by the fixed-rate pilots 2 and sensitivity):
  per-creature and heritable. Generation 0: log-uniform between 0.02 and 0.10. Offspring: two genetic parents; child
  log-rate = uniform between the two parents' log-rates + Gaussian mutation SD 0.10 (log space), clipped to
  [0.01, 0.20]. Genetic parents are chosen proportional to tokens earned + 1 in every condition: inherit uses the
  rule/brain parent as parent 1; social and none (no parent for rule/brain) draw both separately; parent 2 is
  distinct from parent 1 if possible. Rule/brain transmission per condition unchanged.
- Learned rules: social copying passes the model's learned end-of-life rule; inheritance passes the parent's birth
  rule plus mutation; none resets to the seeded rule.
- Transmission: social (copy top-2 token earners; token rule fully, brain w = B_1 + 0.75 x (model w - B_1); copying
  error SD 0.10 token weights, 0.05 brain weights), inherit (parent by tokens + 1; birth weights + mutation, same SD),
  none (B_1 + seeded rule).
- Cells: 2 architectures (core_plus_three, capacity_control) x 3 transmissions (social, inherit, none) = 6 cells.

## Seeds and sample size
- Confirmatory lineage seeds 42000-42019: 20 lineages per cell, 120 lineages, 1,200 lineage-generations,
  9,600 creature-lives. Seeds shared across cells.
- Sample size from the pilots: paired SD of the lineage ratchet-slope difference (social - inherit) was 0.0028
  (core_plus_three) and 0.0011 (capacity_control) in pilot 1, and 0.0031 and 0.0073 in pilot 2, from only 4 pairs
  each, so uncertain. With 20 pairs, a two-sided
  paired test at alpha .05 has about 80% power for a difference of about 1.8 x SD / sqrt(20): roughly 0.0011 for
  core_plus_three and 0.0004 for capacity_control. The pilot capacity_control difference was -0.0080, well above that.
- Runtime estimate: about 0.22 s wall per lineage-generation on 8 cores, so about 4-5 minutes wall for the full run.

## Outcomes
Primary: ratchet slope = OLS slope over generations 0-9 of group_score = (mean life steps / 400) x (mean battery),
per lineage.
Secondary: norm agreement, norm persistence, seeded retention, norm complexity, unseeded-norm occurrence (definitions
in DESIGN.md), survival, tokens given, LOOK share, builds + deposits.

## Hypotheses
- H1: in core_plus_three, the ratchet slope differs between social and inherit.
- H2: in capacity_control, the ratchet slope differs between social and inherit.
- H3: under social transmission, the ratchet slope differs between core_plus_three and capacity_control.
All two-sided: no direction is predicted. The pilot showed a negative social slope in capacity_control.

## Tests
Each contrast: lineage-level differences paired by seed, two-sided sign-flip permutation test (10,000 flips,
seed 32). Holm correction across the 3 confirmatory tests H1-H3.

## Secondary (reported, not in the Holm family)
- social vs inherit, and core_plus_three vs capacity_control, on agreement, persistence, seeded retention, complexity.
- social vs none and inherit vs none, descriptive.
- Unseeded norms: count of lineages with at least one, per cell, with Wilson 95% CIs; Fisher exact tests descriptive
  (social vs inherit, social vs none). Also the generation-by-generation group-mean weight of each feature.
- Learning rate vs norm leadership: per cell, correlate each creature's learning rate with its contribution to the
  group-mean shift on the non-seeded feature that moved most (contribution = (end-of-life - start-of-life weight)/8,
  signed in the direction of the shift; also outcome-learning-only). Compare learning rates of social-copying models
  (top-2 token earners) with other creatures. Report mean and SD of learning rate by generation and whether faster or
  slower learning is selected. Descriptive only.
- Survival and battery deaths per cell and generation; LOOK share and builds + deposits by generation.
- Transmission check: newborn-to-source similarity.

## Decision rules
- If survival in a cell averages below 75% over the last 3 generations, that cell's ratchet is reported as
  survival-limited, and the primary contrasts are also rerun with group_score replaced by mean battery of survivors
  only, as a sensitivity check.
- If group_score has SD < 0.005 across lineages within a cell, its slope test is reported as uninformative.
- No changes to outcomes, tests or seeds after the confirmatory run starts; deviations are listed in the README.
