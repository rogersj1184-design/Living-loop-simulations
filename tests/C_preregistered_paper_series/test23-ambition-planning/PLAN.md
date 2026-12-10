# Test 23 — Ambition and committed planning — PRE-REGISTERED PLAN
Written Dec 10, 2026 (PT) before any analysed run; SHA-256 in PLAN.sha256, hashed before the main run.
Fair follow-up to Test 22, fixing its two limits: (1) the comfort signal gave no value to energy above 0.45;
(2) the planner only added a small per-step bonus that drowned in action noise.

## Hypothesis
With a comfort signal that values surplus and reserves ("ambition"), and a planner that commits to multi-step
plans, foresight (prediction pillar) and a projected self (self-model pillar) will improve survival and/or thriving.

## Simulator
living_loop_t23.py is generated from Test 22's living_loop_t22.py by make_t23_sim.py (asserted exact-text edits).
Kept from Test 22 unchanged: food stores, paths, shelter (all constants), changing "survivable" world, temperaments,
the learned place-transition world model, the self-model's sawtooth energy projection.
**Life length: 800 steps** (pre-registered change). At 1,200 steps Test 22 survival was 9-19% in every condition
(floor effect, low power); at 800 the Test 21 full loop survived ~42%.

## Change 1 — ambition (one form, applied to every condition except NO_AMBITION)
The battery term of the comfort signal (viability) becomes a concave, saturating utility of total energy
E = battery + 0.5 × (energy banked in stores):
    u(E) = (1 − e^(−E/0.35)) / (1 − e^(−1/0.35)),  E capped at 1.5;  comfort = 0.5·u(E) + 0.25·temp_ok + 0.25·dmg_ok.
Why this form: exponential utility is the standard constant-absolute-risk-aversion form (diminishing returns, never flat).
u(0.45) = 0.77 and its slope stays positive above 0.45 (0.84 at 0.45, 0.26 at 1.0), so surplus and the 0.5 thriving line
carry value. Banked energy counts at half weight because it must be fetched (a store is not in the body). Unchanged from
Test 22: temperature and damage terms. The same signal drives feelings (valence), one-step action scoring (with the stored
amount after a DEPOSIT/WITHDRAW added from the given rule when prediction is in use) and the planner.
NO_AMBITION uses the Test 17-22 viability (battery term flat above 0.45, reserves worth 0).

## Change 2 — committed planner (the prediction pillar in use)
No per-step planner bonus anymore. Every 10 steps, if no plan is active, the creature is not below its hunger reserve and
is not on a hazard, it evaluates candidate plans and commits to the one with the highest positive net value:
- SHELTER or PATH at each of the 6 cells it expects to occupy most (discounted occupancy from the world-model rollout):
  walk there, build up to level 1 (up to 4 acts).
- BANK at the nearest remembered food: walk there; up to 3 rounds of (eat until battery ≥ 0.9, max 3 eats; then DEPOSIT).
- WITHDRAW at the nearest store holding > 0.05: walk there; up to 2 withdrawals.
Value = discounted future gains × chance of being there (world model) × marginal comfort of energy at that time (projected
self: ½·u'(E[t]) with ambition; Test 22 slope without), minus travel cost (distance × learned step cost) and act costs valued
at the current margin. BANK is worth 0.5·amount·marginal comfort at the plan's end (reserve value; 0 without ambition);
WITHDRAW is worth (1−0.5)·amount·marginal comfort on arrival (all of it without ambition).
Execution: walk by shortest route over the remembered map (avoiding walls/hazards), then act. Ends when complete; re-plans
(abandons) when: energy emergency (battery below the hunger reserve, except WITHDRAW or a BANK already at the food), standing
on a hazard, plan older than 60 steps, site unreachable, the food at a BANK site has moved, or the plan's value, re-evaluated
every 10 steps before any act at the site, collapses to ≤ 0.
Plans need a remembered map: OPEN and NO_MEMORY creatures cannot plan.
**Prediction off (NO_PLANNER):** no plans; Test 17/21 one-step scoring with the "nothing changes" forecast, but WITH ambition.
**Self-model off (NO_SELF):** the planner gets no projected self (energy assumed to stay at its current level; step cost
fixed at 0.020), and the self-model's Test 17 action adjustments are also off.
Horizon H = 100 steps, discount 0.98 (as Test 22).

## Conditions (Scout / Guardian / Buddy; seeds 8001-8060; 180 trials each; REACTIVE 60)
FULL (ambition + committed planner, H=100); NO_PLANNER; NO_SELF; NO_FEEL; NO_DAMAGE_SENSE; FULL_NOBUILD (ambition, no
investment acts, so no plans); NO_AMBITION (Test 22 utility, committed planner kept); REACTIVE; reference essentials OPEN,
NO_MEMORY, NO_ENERGY_SENSE; horizon sweep H10, H50, H200 (FULL = H100).

## Measures (as Test 22)
Survival (alive at life step 800). Thriving: comfort fraction = steps with battery ≥ 0.50, damage < 0.20, |temp−0.5| ≤ 0.12,
over 800; thriving = fraction ≥ 0.50 (independent of the creature's own utility). Builds, deposits, withdrawals;
plans adopted/completed/abandoned (by reason); utilization (% life on shelter, % moves onto path, withdrawn/deposited);
energy banked (mean and end).

## Analysis
Wilson 95% CIs, pooled over temperaments.
- **Primary (Holm over 12):** Fisher, FULL vs NO_PLANNER, NO_SELF, NO_FEEL, NO_DAMAGE_SENSE, FULL_NOBUILD, NO_AMBITION on survival and thriving.
- **Secondary (Holm over 10):** MWU comfort fraction FULL vs the same six (6); investment acts (shelter+path+deposit) FULL vs
  NO_PLANNER and NO_SELF (2); mean energy banked FULL vs NO_PLANNER and NO_SELF (2).
- **Horizon (Holm over 2):** Cochran-Armitage trend over H = 10, 50, 100, 200 (log10 scores), survival and thriving.
- **Reference (Holm over 4):** Fisher survival, FULL vs OPEN, NO_MEMORY, NO_ENERGY_SENSE, REACTIVE.
- **Verdict:** "MATTERS" = primary Holm p < 0.05 with the ablation worse (MAJOR finding for the planner or self-model);
  "hint" = only secondary comfort differs; ablation better reported as such; else "no detectable effect".

## Compute and scaling rule
Budget ~25 min. Smoke run seeds 9971-9972 (EXPLORATORY: timing/crash only; a few single-seed mechanism checks on 9971-9972
were also run while writing the code and are not analysed). If projected > 22 min: 40 seeds; if still > 22: 30 seeds.
No tuning after any outcome; any bug fix is documented and the full run repeated.
