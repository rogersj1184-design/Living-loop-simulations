# Test 10b — Robustness grid: STEAL + DEFEND (pre-registered BEFORE the grid run)

**Why this exists.** The main Test 10 (README.md / RESULTS.md) had GIVE / PUNISH / IGNORE only — there was **no steal or defend action** there. James worried the conclusions might hinge on parameter choices, so this add-on builds a STEAL+DEFEND condition (new, minimal) and sweeps its two key parameters. It is an extension, not a re-analysis of the main run. Code: `code/village10x.py` (a copy of `village10.py` with the extra actions; the main-run code is untouched, and the extension reproduces the main SOC-LOOP run exactly when the extension is off — checked).

## Added capabilities (condition SD = social ON + punish ON + STEAL + DEFEND, loop; SD-OPEN = same, no-loop)
* **STEAL** from a creature within 2 tiles: thief pays a 0.01 attempt cost; victim loses 0.10 energy; thief keeps **k × 0.10** (the rest is lost). `k` = steal profitability.
* **DEFEND**: pay **d** energy to raise a shield for 10 ticks; steals against a shielded creature fail (thief still pays 0.01; victim loses nothing). `d` = defense cost.
* Two more inherited, mutable dials (founders spread 0.03–0.97): **greed** (propensity to steal; also lower when the creature is well fed and when the target is kin) and **vigilance** (propensity to defend; more when the neighbour has low standing). All seven dials are inherited exactly like the first five (parent average + sd 0.07).
* The loop learns from outcomes as before: a steal is credited its kept energy minus its cost and debited if the victim later hits back (punish/steal) within 150 ticks; a defend is credited 0.10 each time it blocks a steal. Gives/punish learning unchanged. No-loop creatures learn and remember nothing.
* No scripted types, no scripted resentment, no scripted retaliation.

## Grid
k (kept fraction) ∈ {0.40, 0.65, 0.90} × d (defense cost) ∈ {0.01, 0.03, 0.06} = 9 cells × **8 villages** (same seeds as the first 8 main-run seeds: 5001+41i, i<8) × {loop, open} = 144 villages. Reference conditions for the same 8 seeds come from the main run (OFF-LOOP, SOC-LOOP). Nothing was tuned after a smoke test.

## Behavioural types (read from actions, never from dials; windows of the previous 500 ticks at ticks 500…3000 every 250, living with age ≥ 50)
1. **Exploiter**: ≥ 3 steals and steals ≥ gives.  2. **Occasional thief**: ≥ 3 steals but fewer than gives.  3. **Defender**: ≥ 3 defends (and not 1/2).  4. **Punisher**: ≥ 3 punishes (and none above).  5. **Giver**: ≥ 4 gives (none above).  6. **Loner**: everything else.

## Pre-registered phase-map rules (SD-LOOP, pooled over the cell's 8 villages, mean type shares over the late snapshots 2000–3000 and early snapshots 500–1250)
* **EXPLOITERS DOMINATE**: exploiters + occasional thieves ≥ 50% of the living.
* **GIVERS/DEFENDERS DOMINATE**: exploiters + occasional thieves < 15% **and** givers + defenders ≥ 50%.
* **MIX**: anything else with the village not collapsed (thieves 15–50%, or no single group ≥ 50%).
* **COLLAPSE**: more than half the cell's loop villages extinct before tick 3000.
* A cell is "stable" if the early and late labels match.
* **Diversity**: normalised Shannon entropy H/ln 6 of the six-type mix (pooled), early vs late. **Polymorphic** if late H ≥ 0.35 and ≥ 0.7 × early H; otherwise **collapsing to one type**. Also report the biggest single type's late share.

## Do the main conclusions hold in a cell? (criteria fixed now; Holm across the 9 cells within each criterion)
* **C1 sharing/stealing does not change the village**: paired Wilcoxon SD-LOOP vs OFF-LOOP mean population is not significant (Holm p ≥ 0.05). (If significant, report the direction; it would *contradict* the main "barely changes anything".)
* **C2 the loop still matters**: SD-LOOP mean population > SD-OPEN, Holm p < 0.05.
* **C3 no anti-social punishment**: pooled across the cell's loop villages, share of punishes aimed at generous creatures minus neighbour baseline ≤ +0.05 (and at least 10 punishes). Exploratory (no test).
* **C4 one cooperative type dominates (giver share ≥ 50% in late snapshots, thieves < 15%)** is the main-run pattern; report where it does and does not hold.
A conclusion "holds across the grid" if it holds in ≥ 7 of 9 cells; "only at specific settings" if it holds in ≤ 4; otherwise "most but not all".
