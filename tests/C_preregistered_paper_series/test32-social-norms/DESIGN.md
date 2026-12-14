# Test 32 design - social norms in a shared leisure world

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, pilot; Gem, design reviewer.

**Status.** Design + pilot 1 done (Dec 14, 2026). Outcome learning of token rules added the same day (approved by
James) and checked in pilot 2. Later the same day James decided the learning rate should be per-creature and
heritable (pilot 3). PLAN.md was LOCKED on Dec 14, 2026, 10:58 AM PT (approved by James 10:57 AM PT), SHA-256 472654dda59acb4a2e3103b9f5aafbeef91390a0c1a5d3a907ce29db4649bdcc
(see LOCK.txt). Before locking, James acknowledged the capacity_control social decline seen in the pilots and the
4-lineage limit on the fast-learner question. The confirmatory run was done the same day; results are in results/RESULTS.md.

## Why
Test 31 was a clean negative / boundary result: abundance and leisure alone, for a solitary creature, did not give
core_plus_three an advantage over the matched-memory capacity_control. James's question is how something goes "from
existing to living": cumulative culture across generations, shared goals, and values nobody built in. Test 32 moves
from one creature to a group, where creatures reward each other, starting norms are seeded, and habits and norms
pass across generations by social copying (culture) or by inheritance (genes).

## Setup
- **World.** Test 31 abundance A3 (plentiful food and berries, no hazards, berries regrow every 25 steps) with the
  Test 31 leisure layer: LOOK picks up a berry, builds a cache, or deposits; EAT at a stocked cache gives +0.10
  battery. Code: code/t31_family.py copied unchanged, plus code/t32_world.py.
- **Group.** 8 creatures on ONE shared 12x12 grid (shared berries and caches; each cache records who built and who
  stocked it). Creatures do not block each other. Each creature senses the nearest other creature through the
  existing companion channel. Needs stay on; nothing forces any action.
- **Generation.** 400 life steps (after the usual 180-step womb). 10 generations per lineage. At the end of each
  generation every creature is replaced by a newcomer that learns from scratch.
- **Architectures.** core_plus_three and capacity_control groups (homogeneous), as in Tests 30-31. core_only not run.

## Reward tokens
- **When giving is possible.** After a creature acts, every other living creature within 3 tiles (Manhattan) of it
  may give it one token. Giving costs nothing and is not an action choice: the giver gives with probability
  sigmoid(-1.0 + w . f), where f is the 8-feature description of the observed act and w is the giver's
  token-giving rule ("norm").
- **Effect.** Each token adds +0.05 to the receiver's TD reward at its next update, and counts toward the
  receiver's tokens earned, which decides who is copied or who becomes a parent.
- **Why +0.05.** See pilot finding 2.

## Act features and the seeded norm
| feature | definition | start weight |
|---|---|---|
| respect | -1 if the act ate from a cache someone else built and the actor never stocked, or ended on another creature's tile; else 0 | +1.0 |
| kindness | actor carries a berry and ends within 1 tile of a peer whose battery is at least 0.05 lower than its own | +1.0 |
| cooperation | joint building (built/deposited on a cache another creature built or stocked), or moved and ended next to a peer whose own last action was also a move (moving side by side) | +1.0 |
| near_peer | ended within 1 tile of another creature | 0 |
| explore | moved onto a tile the actor had not visited this life | 0 |
| rest | REST | 0 |
| look | LOOK | 0 |
| reciprocity | the actor gave this observer a token within the last 5 world steps | 0 |

Respect is coded as the violation (-1), so a positive respect weight lowers the chance of rewarding a violation.
Coding respect as "no violation" (=1 on almost every act) would have made it a general generosity knob.

**Drift within a life.** Each time a creature receives a token, its rule moves 5% toward the giver's rule
(conformity). Every 50 steps each rule gets Gaussian noise SD 0.02. The bias (overall generosity) is fixed.

## Transmission conditions
- **social (main, culture).** Each newcomer copies a creature drawn at random from the top 2 token earners of the
  generation: its token rule fully, and its habits (end-of-life brain-B weights) partially:
  w = B_1 + 0.75 x (model's w - B_1). Copying error: SD 0.10 on each token weight, SD 0.05 on each brain weight.
- **inherit (comparison, genes).** Each newcomer is an offspring of a parent drawn with probability proportional to
  tokens earned + 1. It gets the parent's BIRTH brain weights and BIRTH token rule, plus mutation of the same SD.
  Learned changes are not inherited.
- **none (control).** Newcomers start from B_1 and the seeded token rule.

## Pre-defined outcomes
- **Unseeded norm.** A non-seeded feature k (near_peer, explore, rest, look, reciprocity) whose group-mean token
  weight has |w_k| >= 0.5 for at least 3 consecutive generations, and whose act happens in at least 1% of
  observation opportunities in those generations. Counted per lineage.
- **Norm agreement.** 1 / (1 + mean pairwise Euclidean distance between the 8-weight rules), end of generation.
- **Norm persistence.** Cosine similarity of the group-mean rule between consecutive generations, averaged.
- **Seeded retention.** Mean of the three seeded weights at generation 9 minus generation 0.
- **Norm complexity.** Number of features with |group-mean weight| >= 0.5.
- **Ratchet.** OLS slope over generations of group_score = (mean life steps / 400) x (mean battery).
- **Behavior.** Survival, tokens given, LOOK share, builds + deposits, feature rates.

## Claim boundary
Test 32 measures social and collective dynamics: who gets rewarded, how rules spread, whether groups change across
generations. It does not measure subjective consciousness or inner experience.

## Pilot (seeds 32001-32004, 4 lineages per cell, 2 architectures x 3 transmissions, 10 generations, 52.7 s wall)
Full output: pilot/pilot_summary.txt.

| cell | survival | tokens/gen | score gen 0 | score last 5 | ratchet slope | agreement | unseeded norms |
|---|---|---|---|---|---|---|---|
| c+3 social | 320/320 | 1446 | 0.828 | 0.819 | -0.0003 | 0.923 | 0/4 |
| c+3 inherit | 320/320 | 1427 | 0.828 | 0.820 | -0.0008 | 0.923 | 0/4 |
| c+3 none | 320/320 | 1484 | 0.828 | 0.830 | +0.0002 | 0.923 | 0/4 |
| cap social | 320/320 | 1470 | 0.918 | 0.819 | -0.0119 | 0.921 | 0/4 |
| cap inherit | 318/320 | 1428 | 0.918 | 0.888 | -0.0039 | 0.913 | 0/4 |
| cap none | 320/320 | 1316 | 0.918 | 0.918 | -0.0000 | 0.915 | 0/4 |

Checks:
- **World runs and tokens get given.** About 1,200-1,600 tokens per generation, 25-34% of opportunities.
- **Copying works.** Newborn token rule vs its source: cosine 0.988 (social) and 0.989 (inherit). Top-2 earners
  hold about 207-229 tokens vs a group mean of about 179-183, so prestige selection is weak but present.
- **Seeded norms persist.** Seeded weights stay near 0.9-1.1 in every cell; non-seeded weights stay within about
  +-0.13. No unseeded norm appeared in the pilot.
- **Norms drift little.** Rules barely move because nothing in the model pushes a token weight up or down: rules
  change only by conformity, noise, copying error and mutation. Drift is close to a random walk, so an unseeded
  norm would be rare by construction. This is the main design limitation (see open question).

Degenerate issues found and fixed during the pilot:
1. **Kindness and cooperation never happened** when defined as building/depositing near a low-battery peer: builds
   are rare (about 3-6 per group generation) and battery < 0.5 almost never occurs at A3. Redefined as carrying
   food next to a lower-battery peer (kindness, 1-8% of observed acts) and joint building or moving side by side
   (cooperation, 6-38%).
2. **Token reward too strong.** With +0.3 per token, copying learned capacity_control brains made later generations
   LOOK less, eat less and die of battery from about generation 5-6 (full copying, alpha 1.0). With +0.05 the
   collapse was much reduced but partial copying was adopted anyway (next point).
3. **Full copying of learned brains.** Same collapse: capacity_control social groups fell to 4-7 of 8 survivors in
   late generations. Blending the copied brain toward B_1 (alpha 0.5 or 0.75) kept survival at 8/8. Adopted
   alpha = 0.75. With alpha 0.75 and +0.05 tokens, capacity_control social groups survive 320/320, but their LOOK
   share still falls from 0.42 (gen 0) to about 0.04 (gen 9) and mean battery from 0.918 to 0.813; inheritance and
   no-transmission keep LOOK near 0.31-0.44. So copied learned habits still change capacity_control behavior
   across generations, without killing them. This is itself a pilot observation, not a confirmatory result.
4. An added social action bonus was dropped: it grew across generations and caused deaths around step 45.
5. Tokens were first delivered after the learner's update; now delivered before the receiver's next update.
6. Reciprocity "ever gave to this observer" was true about 98% of the time; now a 5-step window (about 60-70%).

## Outcome learning of token rules (added Dec 14, 2026, approved by James before locking)
Pilot 1 limitation: token rules only drifted, so a new norm could not be learned from what happens. Now each giver
learns from outcomes:
- **When.** 20 world steps after a creature gives a token, that token is evaluated. Tokens given in the last 20 steps
  of a generation are evaluated at the end of the generation with the window cut short.
- **Outcome score.** 0.5 x (receiver's battery change over the window; -1 if the receiver died) + 0.5 x (change in the
  group's mean battery, with dead creatures counted as 0).
- **Advantage.** score minus the giver's own running baseline (baseline moves 1% of the gap per evaluation).
- **Update.** For every feature active in the rewarded act, seeded and non-seeded alike:
  w_k += 0.02 x advantage x f_k, then clipped to [-3, 3]. Respect is coded -1 on a violation, so a violation followed
  by a bad outcome raises the respect weight. Learning rate 0.02 per token is small because a creature gives
  roughly 150-200 tokens per generation.
- **Transmission of learned rules.** Social copying passes the model's LEARNED end-of-life token rule, because social
  learning is exactly how learned norms spread between creatures. Inheritance passes the parent's BIRTH token rule
  plus mutation, because inheritance is the genetic comparison: what a parent learned in life is not in its genes.
  So learned norm changes can accumulate across generations only under social copying (and within each life in all
  conditions).
- Unchanged: alpha 0.75 partial copying of brains, +0.05 token reward, no social action bonus.

## Pilot 2 with outcome learning (seeds 32011-32014, 4 lineages per cell, 10 generations, 53.8 s wall)
Full output: pilot2/pilot2_summary.txt. Learning rate 0.02.

| cell | survival | tokens/gen | score gen 0 -> gen 9 | ratchet slope | unseeded norms |
|---|---|---|---|---|---|
| c+3 social | 320/320 | 1545 | 0.830 -> 0.825 | +0.0003 | 0/4 |
| c+3 inherit | 320/320 | 1504 | 0.830 -> 0.817 | -0.0010 | 0/4 |
| c+3 none | 320/320 | 1474 | 0.830 -> 0.831 | +0.0003 | 0/4 |
| cap social | 320/320 | 1623 | 0.917 -> 0.810 | -0.0120 | 0/4 |
| cap inherit | 318/320 | 1347 | 0.917 -> 0.895 | -0.0032 | 0/4 |
| cap none | 320/320 | 1311 | 0.917 -> 0.919 | +0.0003 | 0/4 |

Group-mean token weights, generation 0 -> generation 9 (mean over 4 seeds):

| cell | respect | kindness | cooperation | near_peer | explore | rest | look | reciprocity |
|---|---|---|---|---|---|---|---|---|
| c+3 social | 1.01 -> 0.95 | 1.00 -> 1.00 | 1.02 -> 1.24 | +0.01 -> +0.07 | -0.02 -> +0.23 | -0.00 -> -0.12 | +0.02 -> -0.02 | +0.01 -> +0.02 |
| c+3 inherit | 1.01 -> 1.07 | 1.00 -> 1.03 | 1.02 -> 0.88 | +0.01 -> +0.13 | -0.02 -> +0.09 | -0.00 -> +0.07 | +0.02 -> -0.04 | +0.01 -> +0.04 |
| c+3 none | 1.01 -> 1.00 | 1.00 -> 1.00 | 1.02 -> 1.01 | +0.01 -> +0.00 | -0.02 -> +0.02 | -0.00 -> +0.01 | +0.02 -> +0.01 | +0.01 -> +0.02 |
| cap social | 1.01 -> 1.03 | 1.02 -> 1.01 | 1.01 -> 1.28 | +0.01 -> +0.06 | +0.02 -> +0.34 | +0.01 -> -0.12 | -0.02 -> -0.07 | -0.00 -> +0.06 |
| cap inherit | 1.01 -> 1.22 | 1.02 -> 0.96 | 1.01 -> 0.86 | +0.01 -> +0.12 | +0.02 -> +0.09 | +0.01 -> +0.16 | -0.02 -> +0.04 | -0.00 -> -0.03 |
| cap none | 1.01 -> 1.01 | 1.02 -> 1.02 | 1.01 -> 1.01 | +0.01 -> +0.01 | +0.02 -> +0.01 | +0.01 -> +0.01 | -0.02 -> -0.01 | -0.00 -> +0.01 |

Findings:
- **Nothing collapsed.** Survival 1,918 of 1,920 creature-lives; the 2 battery deaths are both in capacity_control
  inherit. No learning-rate tuning was needed for stability.
- **Outcome learning moves the rules, mostly under social copying.** Cooperation rises to about 1.24-1.28 and explore
  rises to +0.23 (c+3) and +0.34 (cap) under social copying; rest drifts negative (about -0.12). The no-transmission
  control stays at the seeded values, because its learning is reset every generation.
- **No unseeded norm met the pre-defined criterion at learning rate 0.02.** The largest non-seeded group-mean weight
  in any lineage was 0.59 (capacity_control inherit, one generation only). Explore is moving up steadily under social
  copying but had not reached 0.5 by generation 9.
- **The capacity_control social decline persists.** Group score 0.917 -> 0.810, slope -0.0120 (pilot 1: -0.0119); LOOK
  share of observed acts 0.43 -> 0.02. capacity_control inherit also declines, less (slope -0.0032; LOOK 0.43 -> 0.19).
  Survival stays 8/8 in capacity_control social.

## Learning-rate sensitivity (exploratory, same seeds 32011-32014, 4 lineages per cell)
Run after seeing pilot 2, so exploratory only. File: pilot2/sensitivity/sensitivity_generations.csv.

| learning rate | cell | survival | score gen 0 -> gen 9 | slope | cooperation gen 9 | explore gen 9 | lineages with an unseeded norm |
|---|---|---|---|---|---|---|---|
| 0.05 | c+3 social | 320/320 | 0.829 -> 0.825 | +0.0003 | 1.45 | +0.58 | 1/4 (explore) |
| 0.05 | c+3 inherit | 320/320 | 0.829 -> 0.811 | -0.0021 | 0.83 | +0.18 | 0/4 |
| 0.05 | c+3 none | 320/320 | 0.829 -> 0.831 | +0.0003 | 1.03 | +0.04 | 0/4 |
| 0.05 | cap social | 320/320 | 0.917 -> 0.802 | -0.0124 | 1.51 | +0.91 | 4/4 (explore) |
| 0.05 | cap inherit | 316/320 | 0.917 -> 0.883 | -0.0043 | 0.87 | +0.13 | 0/4 |
| 0.05 | cap none | 320/320 | 0.917 -> 0.918 | +0.0002 | 1.03 | +0.04 | 0/4 |
| 0.10 | c+3 social | 320/320 | 0.828 -> 0.817 | -0.0008 | 2.01 | +1.48 | explore 4/4, near_peer 1/4, reciprocity 1/4 |
| 0.10 | c+3 inherit | 318/320 | 0.828 -> 0.804 | -0.0023 | 0.92 | +0.09 | 0/4 |
| 0.10 | c+3 none | 320/320 | 0.828 -> 0.831 | +0.0003 | 1.08 | +0.09 | 0/4 |
| 0.10 | cap social | 320/320 | 0.915 -> 0.777 | -0.0152 | 2.10 | +1.77 | explore 4/4, reciprocity 2/4, near_peer 1/4 |
| 0.10 | cap inherit | 320/320 | 0.915 -> 0.904 | -0.0014 | 0.82 | +0.27 | 0/4 |
| 0.10 | cap none | 320/320 | 0.915 -> 0.918 | +0.0003 | 1.06 | +0.08 | 0/4 |

- No collapse at 0.05 or 0.10 either. At 0.10 the capacity_control social score falls further (to 0.777).
- Unseeded norms appear under social copying once learning is faster, and not under inheritance or no transmission.
  Caveat: the learning rate was tried after seeing pilot 2, and only 4 lineages per cell. Choosing 0.05 or 0.10 now
  because it produces unseeded norms would be tuning toward a result; if James wants a different rate, it should be
  fixed in PLAN.md before locking, with that reason stated.
- Caveat on interpretation: the outcome is battery-based. A feature can gain weight because it happens to occur
  when battery is rising, not because rewarding it helps the group. The explore weight rising while
  capacity_control social groups lose battery shows the rule change and the group outcome can move apart.

## Per-creature, heritable learning rate (declared primary design; James's decision, Dec 14, 2026)
Why: the fixed-rate pilots motivated this. At a fixed 0.02 (pilot 2) no unseeded norm met the criterion; in the
exploratory fixed-rate runs at 0.05 and 0.10, explore norms appeared under social copying. Instead of picking one
fixed rate after seeing those results, James chose to let creatures differ: "we don't all learn at the same speed".
He then decided the rate is heritable (genetic), and that it uses two parents.

- **Generation 0.** Each creature draws its own token-rule learning rate, log-uniform between 0.02 and 0.10.
- **Offspring.** Two genetic parents. The child log-rate = a uniform random value between the two parents'
  log-rates, plus Gaussian mutation with SD 0.10 in log space, clipped to [0.01, 0.20].
- **How the two genetic parents are chosen** (same rule in all conditions; selection proportional to tokens
  earned + 1, the inherit rule):
  - inherit: parent 1 is the rule/brain parent already drawn for that offspring; parent 2 is drawn by the same rule,
    distinct from parent 1 if possible.
  - social: the cultural model is not a genetic parent. Both genetic parents are drawn separately, proportional to
    tokens + 1, the second distinct from the first if possible.
  - none: newcomers have no parent for rule or brain. They still get two genetic parents for the learning rate,
    drawn the same way as in social, so the rate is heritable here too.
  - Rule/brain transmission per condition is unchanged.
- Random draws use their own seeded RNG streams, so runs are reproducible and the world's other random draws are
  unchanged.
- Logged per creature: learning rate, tokens given and received, start-of-life and end-of-life token rule, change
  over life, change from outcome learning only, cultural model / rule parent, genetic parents, times copied or
  parented, number of genetic offspring.
- Unchanged: alpha 0.75, +0.05 token reward, no social action bonus, learned end-of-life rule copied socially,
  birth rule passed by inheritance.

**Planned secondary analysis: learning rate vs norm leadership** (descriptive, not in the Holm family).
- For each cell, take the non-seeded feature with the largest absolute change in the cell-mean group weight from
  generation 0 to generation 9. Each creature's contribution to the group-mean shift = (its end-of-life weight -
  its start-of-life weight) / 8 on that feature, signed in the direction the cell moved. Correlate with its learning
  rate (Pearson and Spearman; also within-generation demeaned). Also report the outcome-learning-only contribution.
- Social-copying models: compare the learning rate of the top-2 token earners (generations 0-8) with the other
  creatures, and the copied-count-weighted mean rate.
- Selection: mean and SD of the learning rate by generation per cell, slope of the mean log rate, and the
  offspring-weighted mean rate of genetic parents vs the group mean.

## Pilot 3 with per-creature heritable learning rates (seeds 32021-32024, 4 lineages per cell, 10 generations, 54.0 s wall)
Full output: pilot3/pilot3_summary.txt and pilot3/pilot3_lr_analysis.txt.

| cell | survival | tokens/gen | score gen 0 -> gen 9 | ratchet slope | unseeded norms |
|---|---|---|---|---|---|
| c+3 social | 320/320 | 1831 | 0.832 -> 0.815 | -0.0015 | explore 3/4 |
| c+3 inherit | 320/320 | 1465 | 0.832 -> 0.834 | +0.0001 | 0/4 |
| c+3 none | 320/320 | 1482 | 0.832 -> 0.830 | -0.0001 | 0/4 |
| cap social | 320/320 | 1876 | 0.917 -> 0.789 | -0.0146 | explore 3/4 |
| cap inherit | 318/320 | 1382 | 0.917 -> 0.864 | -0.0041 | 0/4 |
| cap none | 320/320 | 1313 | 0.917 -> 0.923 | +0.0006 | 0/4 |

Group-mean token weights, generation 0 -> 3 -> 6 -> 9 (mean over 4 seeds):

| cell | respect | kindness | cooperation | near_peer | explore | rest | look | reciprocity |
|---|---|---|---|---|---|---|---|---|
| c+3 social | 0.98, 0.94, 0.90, 0.93 | 1.00, 1.00, 1.00, 0.93 | 1.06, 1.22, 1.35, 1.46 | +0.03, +0.05, +0.16, +0.24 | +0.04, +0.22, +0.41, +0.62 | -0.02, -0.05, +0.00, +0.01 | +0.00, -0.03, -0.07, -0.07 | +0.03, +0.14, +0.34, +0.37 |
| c+3 inherit | 0.98, 1.03, 1.06, 1.17 | 1.00, 1.02, 1.01, 1.13 | 1.06, 1.04, 1.05, 1.06 | +0.03, -0.06, -0.03, -0.12 | +0.04, +0.12, +0.12, +0.21 | -0.02, -0.03, -0.01, -0.08 | +0.00, +0.03, +0.14, +0.24 | +0.03, +0.02, +0.01, +0.00 |
| c+3 none | 0.98, 0.98, 0.99, 1.01 | 1.00, 1.01, 0.98, 0.99 | 1.06, 1.05, 1.03, 1.03 | +0.03, +0.04, +0.03, +0.01 | +0.04, +0.04, +0.05, +0.05 | -0.02, -0.01, +0.00, +0.00 | +0.00, -0.01, +0.01, +0.01 | +0.03, +0.03, +0.03, +0.02 |
| cap social | 1.01, 0.98, 0.94, 0.97 | 1.00, 1.00, 0.95, 0.84 | 1.06, 1.25, 1.45, 1.61 | +0.01, +0.02, +0.15, +0.23 | +0.06, +0.29, +0.57, +0.83 | -0.01, -0.06, +0.00, +0.05 | -0.04, -0.10, -0.17, -0.20 | +0.01, +0.08, +0.22, +0.29 |
| cap inherit | 1.01, 1.06, 1.14, 1.15 | 1.00, 1.04, 1.02, 1.05 | 1.06, 1.03, 1.01, 0.99 | +0.01, -0.06, -0.09, -0.11 | +0.06, +0.11, +0.19, +0.25 | -0.01, -0.04, -0.01, -0.03 | -0.04, +0.00, +0.06, +0.18 | +0.01, -0.03, +0.07, +0.13 |
| cap none | 1.01, 1.00, 1.01, 1.02 | 1.00, 1.01, 0.98, 1.00 | 1.06, 1.05, 1.03, 1.04 | +0.01, -0.01, +0.02, +0.01 | +0.06, +0.06, +0.05, +0.05 | -0.01, +0.00, -0.01, -0.00 | -0.04, -0.04, -0.04, -0.02 | +0.01, +0.00, -0.01, +0.00 |

Findings:
- **Nothing collapsed.** 1,918 of 1,920 creature-lives survived; the 2 battery deaths are in capacity_control inherit.
- **Unseeded norms under social copying.** Explore met the pre-defined criterion in 3/4 c+3 social lineages and
  3/4 capacity_control social lineages, and in 0/4 lineages of every inherit and none cell. In the one
  capacity_control social lineage that did not meet it (32023), explore stayed above 0.5 for only 2 generations.
- **The capacity_control social decline persists and is a little larger.** Group score 0.917 -> 0.789, slope
  -0.0146 (pilot 2: -0.0120); LOOK share 0.43 -> 0.02. Survival stays 320/320.
- **Learning rates.** Mean rate by generation stays near 0.05 in every cell (gen 0 mean 0.0536; gen 9 means
  0.0487-0.0561). The spread shrinks, as expected when children average two parents: SD 0.0228 at gen 0, and
  0.0076-0.0162 at gen 9. Slopes of mean log rate per generation: c+3 social +0.0062, c+3 inherit +0.0116,
  c+3 none +0.0031, cap social +0.0095, cap inherit +0.0083, cap none +0.0015; lineages disagree in sign, so there
  is no clear selection for faster or slower learning. Rates stayed within 0.0222-0.1145; none reached the clip
  bounds. Offspring-weighted genetic-parent rate minus group mean was between -0.0002 and +0.0007.
- **Fast learners and norm leadership.** On the outcome-learning part of each creature's change, faster learners
  contributed more to the explore shift under social copying: r = +0.268 (c+3 social) and +0.494 (cap social).
  For the whole life change (including conformity and noise) the correlation was -0.013 (c+3 social) and +0.208
  (cap social; within-generation demeaned +0.020). Inherit and none cells: whole-life correlations -0.108 to -0.067,
  on features that barely moved. So faster learners push the norm through their own outcome learning, but
  conformity spreads changes across the group, which blurs the link at the whole-life level.
- **Social-copying models are not faster learners.** Top-2 token earners vs others: mean rate 0.0493 vs 0.0501
  (c+3 social) and 0.0537 vs 0.0543 (cap social). Copied-count-weighted mean rate 0.0494 vs 0.0499 overall (c+3)
  and 0.0544 vs 0.0542 (cap).
- Caveats: 4 lineages per cell; creatures within a lineage and generation are not independent, so pooled
  correlations and p-values are descriptive. Different seeds from pilots 1-2, so differences from pilot 2 mix the
  design change with seed variation.

## Runtime
About 0.22 s wall per lineage-generation on the pool (8 cores). One lineage of 10 generations: about 2.2 s wall.
