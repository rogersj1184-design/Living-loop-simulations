# Test 14 - A thousand generations of "faint hunch" inheritance (PRE-REGISTRATION, written before the main runs)

James's theory: everything is "in there"; what each generation does and uses either REINFORCES the inherited information or lets it DEGRADE. A thousand-plus generations are needed for it to show. This is a stripped-down, non-spatial, vectorised numpy world so 1000+ generations x many lineages cost minutes of CPU (pilot: 6 lineages x 6 conditions x 700 generations = 34 s).

## World (fixed hidden rule, slow drift, occasional rule change)
- Each step an agent meets one of 6 objects and picks one of 6 actions. ONE hidden pair (object*, action*) pays reward R, **delayed by 3 steps** (like planting) with probability 0.8. Nothing else pays. Life = 60 steps. Population 64, discrete generations, 1200 generations (main run).
- Slow drift: R random-walks (sd 0.02/gen, bounded 0.6-1.4). Occasional rule change: at generation 300 and then every 200-350 generations the hidden pair is replaced by a different random pair (about 4 changes per 1200 generations). Each lineage index has its own rule/drift schedule; the same index has the same schedule in every condition (paired design).
- Learning loop (all conditions): a newborn starts with Q = 0 and learns within its life by a delta rule when a delayed reward arrives, crediting the pair taken 3 steps earlier (weight 1) and, blurred, 1, 2 and 4 steps earlier (weight 0.25). Choice = softmax(2.5 * (Q + H)), where H (6x6) is the inherited hunch. Only H is inherited; Q is never passed on directly.
- Parents: all conditions except USE-NOSEL pick the two parents of each child with probability proportional to lifetime reward (+0.05 floor); USE-NOSEL picks uniformly (no selection).

## Conditions (20 lineages x 64 agents each)
| code | how newborn hunch H is built |
|---|---|
| USE (a) | Use-it-or-lose-it hunch. Per parent and per (object, action) entry: u = tanh(max(Q_end,0)) * min(1, uses/3) (the parent's own experienced use x felt benefit). X = (1 - 0.06*(1-u)) * H_parent + 0.08 * u * Q_end. Child H = mean of both parents' X + noise N(0,0.02), clipped to +-3. Used and benefiting entries are kept and reinforced; unused entries decay by 6%/generation. |
| PLAIN (b) | Plain faint blend, no use gating: X = 0.94 * H_parent + 0.08 * Q_end for every entry; same averaging, noise, clip. |
| NONE (c) | No inheritance: H = 0 forever (learning only). |
| GENETIC (d) | Heritable innate H under natural selection: per entry the child takes the value from one random parent (crossover), with prob 0.05 per entry a mutation N(0,0.4); NO experience input at all (Q_end is never used). |
| SHUFFLED (e) | Newborn hunch built exactly as USE but taken from an UNRELATED lineage (the USE lineage with index+1, which lives under a different rule history). Same strength distribution, wrong information (except by chance). |
| USE-NOSEL | USE but with random (not reward-weighted) parent choice: pure experience-driven inheritance with no selection, to separate (a) from selection. |
Replicate lineages: 20 per condition. A second **slow-transmission robustness set** (eta 0.02, delta 0.015, 2000 generations, 20 lineages, same schedule rules) is run to see what changes when the hunch is fainter and takes longer to build.

## Measures (per generation, mean over the 64 newborns of a lineage)
- **Hunch strength** S = H[object*, action*] - mean of the other 5 actions' H on that object. Also mean |H| on all other entries (clutter / interference).
- **First-moments (born-knowing) performance** P = probability that a newborn with Q = 0 (before any learning) picks action* when it meets object*. Chance = 1/6 = 0.167. This is the clean "born knowing" test.
- **Time to first reward** (step of the first delayed reward received; 60 if none) and share of agents that get at least one reward. Mean lifetime reward (fitness).
- **Rule change**: P_old (probability on the previous rule's pair) and S_old; fade time = generations after the change until P_old falls to the midpoint between its pre-change level (mean over the 50 generations before the change) and chance; rebuild time = generations until P on the NEW rule reaches the midpoint between chance and the same pre-change level (censored at 150). Only defined when the pre-change level exceeds 0.30.

## Pre-specified tests (paired by lineage index, Wilcoxon signed-rank, Holm within family)
- A. Born-knowing P over generations 200-299 (before the first change): USE vs NONE, USE vs PLAIN, USE vs GENETIC, USE vs SHUFFLED, USE vs USE-NOSEL, GENETIC vs NONE (6).
- B. Time to first reward over generations 200-299, the same 6 comparisons.
- C. Whole-run mean lifetime reward: USE vs NONE, USE vs SHUFFLED, USE vs GENETIC, USE vs PLAIN (4).
- D. First rule change (generation 300): fade time and rebuild time, USE vs PLAIN and USE vs GENETIC (2 per measure).
- F. Does hunch strength keep growing? Per-lineage slope of S over generations 100-299 vs 0 (Wilcoxon one-sample) for USE, PLAIN, GENETIC (3).
- Exploratory (labelled): P and S at checkpoints, per-epoch plateau and rebuild time across successive rule changes (does the hunch rebuild faster in later epochs?), clutter, the slow-transmission set, share of agents rewarded.
Key question labels: "experience-driven inheritance" = USE and USE-NOSEL vs NONE and SHUFFLED; "plain selection" = GENETIC; (a) vs (d) = USE vs GENETIC, USE-NOSEL vs GENETIC.

## Honest-reporting notes
This is a toy model. The USE and PLAIN conditions inherit learned values by construction (Lamarckian transmission), so "it works" there only means the model's transmission rule is coherent; the informative parts are how it compares with selection (GENETIC), whether the wrong hunch hurts (SHUFFLED), and how fast things fade/rebuild. Parameters (eta, delta, beta, selection floor) were set after a 6-lineage, 700-generation pilot on seeds 99001; the main run uses seed 14001. Code: code/sim14.py, code/analysis14.py.
