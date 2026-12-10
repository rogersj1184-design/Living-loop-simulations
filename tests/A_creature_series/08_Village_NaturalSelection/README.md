# 08 — The Village (Test 08): natural selection, optional reproduction, inheritance level × loop

**Status:** protocol written BEFORE the final run. Outcomes: RESULTS.md. Code: `code/village.py` (+ frozen `living_loop.py`, `self_model.py`, `offspring.py` for the seed-merge functions).

## The rule (James)
**The only built-in objective is keeping the creature's own system looping (homeostasis: energy, integrity, temperature, avoid damage).** In the village there is:
- **no external fitness function, no experimenter choosing parents, no reward for reproducing**;
- reproduction is only a *possible behaviour*, gated by **maturity, energy, cooldown, a nearby willing mate, and an inherited "reproductive drive" dial**;
- **selection is purely natural**: whichever lineages persist do so by surviving and choosing to breed. (Test 07 used experimenter-chosen parents by design; this test does not.)

## World and creatures
One shared 12×12 world with 12 founders (same creature as Tests 05–07: sense → predict → feel → act → update, Scout dials 0.90/0.20/0.25, feelings on, self-model off). 3,000 ticks. Creatures can share cells; they interact only by competing for food and by mating.
- **Food** = 8 patches of 10 bites each; eating takes one bite; a depleted patch vanishes and a new one appears at a random empty cell 20 ticks later (so there is a carrying capacity). 4 heat, 4 cold, 4 hazard tiles; 2% shove chance per step.
- **World changes every 500 ticks** (ticks 500, 1000, …, 2500): a brand-new random layout (food, hazards, heat, cold). Creatures keep their positions. Inherited place maps go stale.
- Death is only by the body's own failure (battery, damage, temperature). No maximum age, no culling.
- Founders: womb (180 steps) + 150 steps of solo apprenticeship in layout 0 (so they hold a learned predictor and a map), identical across conditions for a given seed, then placed in the village. Founders' **reproductive drives are spread evenly from 0.03 to 0.97 (shuffled)**, so some are near 0.

## Reproduction (an optional choice, weighed against own survival)
A creature is *eligible* if age ≥ 80 steps, ≥ 100 ticks since its last birth, and battery ≥ 0.55. An eligible creature is *willing* on a tick with probability 0.30 × drive × clip((battery − 0.5)/0.4, 0, 1) × (1 − damage): hungry or damaged creatures rarely choose to breed; a drive near 0 almost never does. **A birth happens only if two willing creatures are within 2 cells (mutual willingness).** Each parent pays 0.22 battery; the child is born with 0.44 (the two payments), at a parent's cell. Population is capped at 60 (births pause above that). Nobody is forced to breed; the creature's action choice has no term that rewards breeding.

## Inheritance level (pre-specified factor) — what the child receives at conception
Taken from the parents' **current state at the moment of conception** (not end of life), merged from both parents, with mutation (weights/dials sd = 7% of scale):
1. **FULL-SNAPSHOT:** predictor weights (+ surviving hidden units), **complete place memory** (no loss), **recent episodic buffer** (each parent's last 30 experiences, used for sleep replay), current drive dials incl. the reproductive drive.
2. **TRAITS-ONLY:** the merged + mutated dials/drives (curiosity, caution, sociability, reproductive drive); fresh random weights, empty memory.
3. **NONE:** blank: fresh random weights, empty memory, default Scout dials, and a *new random* reproductive drive (U(0.03, 0.97)) — i.e. the drive is not heritable at this level.
4. **MIX (competition):** founders are 4 FULL, 4 TRAITS, 4 NONE; a child gets the level of a randomly chosen "lead" parent (the other parent contributes only to the extent that level uses both parents). The population share of each level over time shows which level's lineages dominate.
Children have a critical period (learning rate 0.08 for their first 60 steps) in loop villages.

## Loop vs no-loop (crossed with the above)
- **LOOP:** everyone learns throughout life (predictor updates, sleep replay, place-memory updates).
- **OPEN (no-loop):** every creature, founders included, senses and acts but **never updates after birth** (predictor frozen, no replay, no place-memory or visit updates; it uses its inherited memory plus what is adjacent now). Same seeds, same founders, same layouts, same reproduction rules.
Conditions: {FULL, TRAITS, NONE, MIX} × {LOOP, OPEN} = 8 designs × **15 villages (seeds 3001, 3024, …)** = 120 villages.

## Metrics
Population size (every 25 ticks; mean over the run; extinctions); **newborn survival** = fraction of births that reach age 100; time-to-competence of newborns (age at 3rd food; cap 200); **recovery** after each world change = population at +200 ticks ÷ population at the change (undefined if extinct); **reproductive drive** of the living population over time; **never-reproduced fraction** = mature creatures (age ≥ 80 ever) with zero offspring; **lineage persistence** = ancestry share of the founders (each creature's ancestry vector = mean of its parents'; population share = mean over the living): low-drive founders (lowest 4 drives) vs high-drive founders (highest 4); MIX: share of living creatures at each inheritance level.

## Pre-specified tests (unit = village, n = 15; Holm within each family)
Mann–Whitney on per-village values for between-design comparisons; paired Wilcoxon for within-village comparisons. Villages that went extinct before a quantity can be defined are excluded from that test (the counts are reported); mean population over the run counts extinct time as 0.
- **Family V1 (inheritance level, pure LOOP villages):**
  - *at birth:* newborn survival-to-100 in "settled" periods (births ≥ 150 ticks after a change): FULL vs NONE, FULL vs TRAITS, TRAITS vs NONE (3);
  - *after world change:* newborn survival-to-100 in "fresh" periods (births < 150 ticks after a change, stale inherited map): the same 3 contrasts (3);
  - *population:* mean population: the same 3 contrasts (3).
- **Family V2 (MIX dominance):** in MIX-LOOP and in MIX-OPEN, share of living creatures at the end of the run of FULL, and of NONE, versus 1/3 (Wilcoxon signed-rank against 1/3) (4).
- **Family V3 (loop vs no-loop):** for each of FULL, TRAITS, NONE, MIX: mean population over the run, newborn survival-to-100, recovery ratio (12 tests).
- **Family V4 (reproductive drive):** for the heritable-drive designs (FULL-LOOP, FULL-OPEN, TRAITS-LOOP, TRAITS-OPEN): mean drive of the living population at the end vs the founders' mean (paired Wilcoxon over villages) (4); and low-drive vs high-drive founder lineages' ancestry share at the end, within each of the 6 pure designs (paired Wilcoxon) (6).
Everything else (never-reproduced fractions, drive time series, per-level breakdowns) is descriptive.

## Design tuning (stated)
The first village settings (4 food patches, 8 hazards) drove every village extinct within ~200 ticks. In a pilot on **separate seeds (9501+29k)** with FULL-LOOP villages I raised food to 8 patches × 10 bites, regrowth 20 ticks, and cut hazards to 4 so that FULL-LOOP populations persisted. I did not tune on NONE or OPEN outcomes (I looked at them in the pilot after fixing the settings: NONE-LOOP declined to 1–4 creatures and OPEN villages went extinct in ~400–1,500 ticks — not tuned).

## Caveats to keep in mind
Creatures do not seek mates (they meet by wandering/foraging), a creature's "choice" is the drive-and-energy rule above, not a learned decision, and there is no aging, so turnover comes from starvation, damage and temperature only. Results are for this simulator only.
