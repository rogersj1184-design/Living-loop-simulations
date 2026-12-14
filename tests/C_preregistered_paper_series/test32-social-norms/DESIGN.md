# Test 32 design - social norms in a shared leisure world

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, pilot; Gem, design reviewer.

**Status.** Design + small pilot done (Dec 14, 2026). PLAN.md is a DRAFT: not hashed, not locked. The confirmatory
run has NOT been done and waits for James's approval.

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

## Open question for James (before locking PLAN.md)
Should token rules change because of what happens, not only by drift? As built, a norm can only drift, so new
norms are unlikely to be invented. One option: a giver slowly raises its weight on a feature when giving for that
feature is followed by the giver itself receiving tokens (a simple social learning rule). That would let norms be
shaped by outcomes, but it adds a mechanism and should be decided and piloted before pre-registration.

## Runtime
About 0.22 s wall per lineage-generation on the pool (8 cores). One lineage of 10 generations: about 2.2 s wall.
