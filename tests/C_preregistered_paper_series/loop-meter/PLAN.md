# Loop meter (Loop Closure Index, LCI): pre-registered validation plan
Written Thu Dec 10, 2026 (PT), after the exploratory fitting and BEFORE any validation data existed. SHA-256 of this file is in PLAN.sha256.
Part of "A Loop of Loops" (James Earl Rogers IV). Question: can one number for how closed a creature's sense-to-act loop is predict whether it survives?

## Simulator
The Dec 1-2, 2026 loop-threshold test (Living Loop Test 15, /workspace/living-loop/15_Loop_Closure, sim15.py): 20 body variables per creature, death if any
leaves |x| <= 1 within 400 ticks; the world pushes each variable (drift + noise + one shove at tick 200); a feedback loop senses and corrects.
code/lm_sim.py is the same model with the four loop settings combinable: gain g, firing reliability p, delay tau, coverage (number of variables under the loop).
Rerunning Test 15's sweeps with it reproduces Test 15's survival exactly (checked cell by cell).

## How the loop is measured (behaviour only, never the settings) - code/lm_measures.py
Each creature is also run in a benign "probe chamber" (no drift, same noise, nobody dies) and measured from its recorded states and actions only:
- latency tau_hat: lag (0-30 ticks) at which its actions best track its sensed state;
- coverage C: fraction of its 20 variables whose actions track their own sensed state (corr >= 0.5 on ticks it acts, >= 5 acts);
- gain g_hat: slope of action on sensed state; duty: fraction of time a covered variable acts; g_eff = g_hat x duty;
- world push D: the largest systematic push on any variable over the first 20 ticks of its real life (what the world does, not the loop);
- information flow MI: Gaussian mutual information (bits) between sensed state and action at tau_hat (comparison measure).
Because the probe never kills, the measurement cannot leak the outcome.

## The frozen LCI (results/lci_frozen.json; form "M_max"; fitted on fitting data only)
LCI = Strength x Coverage^q x Timeliness, each in [0,1]
- Strength = max(0, 1 - D / g_eff): the share of the safe range the loop keeps free against the world's push (D/g_eff is the steady offset the push leaves).
- Coverage^q with q = exp(4.826) = 124.8: effectively all-or-nothing; one uncovered variable nearly zeroes the index.
- Timeliness = 1 / (1 + rho^r), rho = g_eff / gmax(tau_hat), gmax(tau) = 2 sin(pi / (2(2 tau + 1))) (largest stable gain at that delay), r = exp(-0.899) = 0.407.
- Calibration map: P(survive) = sigmoid(-9.3995 + 21.4053 x LCI).
Fitting data: Test 15 single-axis sweeps rerun (world seed 15001, mild d=0.03 and medium d=0.06, 268 configurations x 500) + 80 exploratory mixed configurations
(world seed 26001, 300 each). 158,000 creatures. Training AUC 0.953; training knee LCI50 = 0.44 (10-90% rise 0.34 to 0.54).
Exploratory history (honest): first version measured the loop from the creature's own life, which leaks death (short lives look loop-less); replaced by the probe.
Hill-type strength forms fitted the training data better (AIC lower by about 12,000) but their parameters ran to the search bounds (no stable formula), so the
simpler margin form with no parameters at bounds was frozen. Coverage wanted an all-or-nothing exponent in every form.

## Validation data (code/build_validate.py; run only after this file is hashed)
Fresh world seed 27001 (never used), three worlds: mild d=0.03, medium d=0.06 and a HELD-OUT harshness d=0.045 with no fitting data.
100 new mixed configurations per world (rng seed 27002): g ~ U(0,1), p ~ U(0.3,1), tau in 0..6, coverage 20 with prob 0.6 else 14..19; each differs from the default
loop on >= 2 settings, so none is a Test 15 single-axis configuration. 300 creatures each: 90,000 creatures, 300 configurations.
Outcome: alive at tick 400 (primary); fraction of the 400 ticks survived (for Spearman).
Uncertainty: cluster bootstrap over configurations, B = 1000, seed 31337.

## Pre-registered predictions (primary)
- P1 (prediction): validation AUC of LCI for survival >= 0.85, with bootstrap 95% CI lower bound >= 0.80.
- P2 (ordering): Spearman of configuration-mean LCI vs configuration survival rate >= 0.70; creature-level Spearman of LCI vs fraction of life survived >= 0.50.
- P3 (calibration of the frozen map): expected calibration error (10 fixed bins of predicted probability) <= 0.05 and calibration slope between 0.8 and 1.25.
- P4 (beats single components): AUC(LCI) - AUC(component) > 0 for each of Strength, Coverage, Timeliness and information flow (MI), each with bootstrap 95% CI
  entirely above 0 and Holm-adjusted one-sided bootstrap p < 0.05 across these four.
- P5 (knee): fit P(survive) = lo + (hi - lo) sigmoid((LCI - LCI50)/s) to the validation creatures; report LCI50 (the knee), LCI10 (take-off) and LCI90 with 95% CIs.
  Prediction: LCI50 lies in 0.34-0.54 (training value 0.44 +- 0.10). Shape call fixed in advance: 10-90% width <= 0.25 LCI units = "knee (switch-like)";
  > 0.50 = "ramp (dial-like)"; in between = "steep dial".
- Overall verdict: CONFIRMED if P1, P2 (both parts) and P4 (all four) hold; PARTLY if P1 holds but P2 or P4 fails; NOT CONFIRMED if P1 fails. P3 and P5 are reported
  on their own lines whatever happens.

## Secondary (labelled secondary, not part of the verdict)
- Same metrics within each world separately, including the held-out d=0.045 world.
- Creatures with full measured coverage only (does the index still rank creatures when coverage cannot help?).
- Raw single measures (g_hat, duty, -tau_hat) as extra comparators.
- Controls with no real loop (no action, yoked replay of another creature's actions, random actions of the same size), 3 x 3 x 300 creatures:
  predicted median LCI < 0.05 and survival 0.
- Optional cross-world check on Tests 21-24 agents: only if it can be done cheaply; otherwise reported as not done.
