# Living Loop — Test 15 Results

James Earl Rogers IV

1 December 2026 (analysis completed 16:46 Pacific Time)

This section reports Test 15, a pre-registered simulation study of whether “alive” behaviour switches on sharply when a self-correcting loop closes, and of what a running self-model (self-tracking) adds to that loop. The complete analysis was finished at 16:46 Pacific Time on 1 December 2026. The pre-registration, code, raw outputs, and figures are in the [Test 15 folder](../15_Loop_Closure/). Every number below is taken from those files. No figures were invented or rounded beyond the precision already reported there.

**Placement.** This section is written as a ready-to-insert Results chapter for the living-loop thesis. It is the empirical follow-up to Test A (“Nearly closed loops”) in *Living Loop — Comparison with Existing Theories*. It was not inserted into the current BioSystems submission draft, *Life as a Loop — Manuscript v2 (with pre-registered Study 2)*, because that manuscript already has a complete Results section for Studies 1 and 2, which use a different grid-world creature. Test 15 uses a separate 20-variable homeostatic control model. Merging it into the submission draft would require rewriting the abstract, methods, figure numbering, and discussion; that should be a later, deliberate edit.

**Refined claim.** In this model, life does not switch on at mere closure. It switches on when a self-correcting loop is strong and fast enough to keep pace with what its world throws at it.

---

## Methods summary

The design, decision rule, and control-theory predictions were written down in the Test 15 README before the main run (Part B was pre-registered separately, before that run). One smoke test of the medium-harshness gain curve was seen before the Part A README and is noted there; that cell is therefore not an independent test of the predicted gain threshold.

Each cell of the experiment used 500 creatures, each with *K* = 20 internal variables *x<sub>k</sub>* (set point 0), run for 400 ticks. A creature died when any |*x<sub>k</sub>*| exceeded 1. Every tick, the environment pushed each variable with a signed drift *d<sub>k</sub>*(*t*) = *d* × lognormal(0.25) × (1 + 0.5 sin(2π*t*/200 + phase)), plus noise of standard deviation 0.02. At tick 200, every variable was displaced by ±0.35. The loop sensed *x<sub>k</sub>* (possibly stale) and applied a correction *u<sub>k</sub>* = −*g* *x<sub>k</sub>*(*t* − *τ*) when the link fired (probability *p* per variable per tick), only for covered variables, subject to an actuator limit |*u*| ≤ 0.15. The nominal fully closed loop was *g* = 0.5, *p* = 1, *τ* = 0, with all 20 variables covered.

A closure dial *c* in [0, 1] was varied separately on four axes, with the other axes held at their nominal values: (1) gain, *g* = 1.0*c*, 41 levels; (2) reliability, *p* = *c*, 41 levels; (3) delay, *τ* = round(30(1 − *c*)) ticks, 31 levels (*c* = 1 means no staleness); (4) coverage, the fraction of the 20 variables under the loop, 21 levels. Each axis was run at three pre-registered harshness levels: drift scale *d* = 0.03 (mild), 0.06 (medium), and 0.10 (harsh). The same random world (drifts, noise, and firing draws) was used at every *c* within a harshness level. A single seed family (15001) was used for the main run.

Open-loop controls, matched for action complexity, were run at each harshness: YOKED (replay, tick by tick and variable by variable, of closed-loop corrections from an independent environment); RANDOM (zero-mean random actions with the same root-mean-square size as the closed loop); FF-MEAN (pre-programmed feed-forward that cancelled the population-mean drift magnitude with the correct sign); FF-EXACT (rich feed-forward that knew each creature’s exact deterministic drift, but not the noise or the perturbation); and NONE (no action). The reference was the nominal closed loop.

Outcomes, first computed per creature and then averaged, were: the fraction alive at tick 400; survival time divided by 400; homeostatic error *E*, the mean over ticks of RMS(*x*), with dead creatures scored as 1.0 from death onward; recovery, the share still alive and with all |*x<sub>k</sub>*| < 0.5 at tick 260; and a liveliness index *L*, the mean of three indicators (alive at the end, recovered, and 1 − min(1, *E*/0.5)). The primary outcome for the sharp-versus-smooth call was *L*; fraction alive was the second.

For each (axis, harshness, outcome) curve *y*(*c*), three models were fit by least squares weighted by point standard errors: a line, a logistic, and a step with a free threshold. The 10–90% rise width of the logistic is *w* = 4.394/*k*, in units of the full dial range. Transition location *c*<sub>0</sub> and *w* were given 95% bootstrap confidence intervals from 300 resamples of creatures (the same indices at every level). The pre-registered calls were: **SHARP** if BIC(linear) − BIC(logistic) ≥ 10 and the upper 95% bound of *w* was ≤ 0.10; **STEEP BUT CONTINUOUS** if that BIC gap was ≥ 10 and the point estimate of *w* was ≤ 0.35, but the call was not SHARP; **SMOOTH** otherwise. The claim “sharp switch” was to be counted as supported if SHARP was the call for *L* on at least 3 of 4 axes at medium harshness and on at least 8 of the 12 axis × harshness curves; partly supported if STEEP-or-SHARP on at least 8 of 12; and rejected otherwise.

Control-theory predictions, written from the model equations, placed the transition where loop authority *Γ* = *g*·*p* exceeds *Γ*\* = 3.7*d*, so *c*\* = 0.11 / 0.22 / 0.37 on the gain axis and 0.22 / 0.44 / 0.74 on the reliability axis (mild / medium / harsh). The delay-axis prediction was *c*\* = 0.92, independent of harshness. Coverage was predicted to be all-or-nothing for survival-type outcomes (*c*\* = 1). An observed *c*<sub>0</sub> within ±0.10 of the prediction counted as “as predicted.” On gain and reliability, *c*<sub>0</sub> was required to increase from mild to harsh; on delay, it was not. A matched control “reached life” if its *L* was at least half that of the nominal closed loop.

Part B asked what changes if the creature keeps a running estimate of its own drift and uses it to anticipate. Self-tracking updated a drift estimate *d̂<sub>k</sub>* from the creature’s own state change and an efference copy of its own action, and added a feed-forward term *u*<sub>ff</sub> = *β* *d̂* to the action (the same 0.15 actuator limit applied to loop plus anticipation together). Loop levels were open (*g* = 0), mid (*g* = 3.7*d*, the predicted gain-axis threshold), and closed (*g* = 0.5). The 2 × 2 used loop {open, closed} × self-tracking {off, on from conception}. Onset ages were 5%, 15%, 30%, and 60% of the 400-tick lifespan (ticks 20, 60, 120, and 240), versus off and versus from conception, at each loop level and harshness. A tracking-strength dial *β* from 0 to 1 (41 levels) tested whether self-tracking alone showed a sharp on/off effect. Part B used 2,000 creature-level bootstrap resamples, with the same indices in every cell. The self-tracker is an idealised drift estimator; it is not evidence about real self-awareness.

---

## Results, Part A: the closure threshold

### Pre-registered verdict

The pre-registered verdict is that the “sharp switch” claim is **partly supported**. On the liveliness index *L*, the call was SHARP on 2 of 4 axes at medium harshness and on 4 of 12 axis × harshness cells, and SHARP-or-STEEP on 8 of 12. The remaining four cells, all at harsh drift (*d* = 0.10), were flat at zero: nothing lived at any closure level, including the nominal full loop (*L* = 0.00). The decision rule therefore labelled them SMOOTH, but they are not smooth transitions. They have no transition at all. The actuator limit (0.15) is below the peak drift (about 0.24), so the harsh level is unlivable by design. That is a design flaw of that level, reported as such, not a finding about loops.

### The shape depends on the axis

At mild and medium harshness, delay and coverage behaved as cliffs; gain and reliability behaved as steep sigmoids (Table 1; Figure 1).

- **Delay was SHARP.** For *L*, *w* = 0.036 at both mild and medium harshness, with *c*<sub>0</sub> = 0.887 (a delay of about 3.4 ticks), which is the delay at which the loop becomes unstable. Fraction alive was also SHARP (*w* = 0.023 at both levels; *c*<sub>0</sub> = 0.875).
- **Coverage was SHARP.** For *L*, *w* = 0.002 at both mild and medium, with *c*<sub>0</sub> = 0.975. Every one of the 20 variables had to be under the loop, or the uncovered variable drifted out. This is a structural all-or-nothing threshold, not a fitted curiosity.
- **Gain was STEEP BUT CONTINUOUS** for *L* (*w* = 0.118 mild, 0.132 medium; *c*<sub>0</sub> = 0.113 and 0.225). Fraction alive on the gain axis was sharper (*w* = 0.032 mild, 0.066 medium) and was called SHARP, because *L* also contains graded error and recovery components that keep improving after survival switches on.
- **Reliability was STEEP BUT CONTINUOUS** for both *L* and fraction alive (*L*: *w* = 0.188 mild, 0.167 medium; *c*<sub>0</sub> = 0.525 and 0.887).

The stricter honest summary is this: survival switches on sharply with loop gain, but the whole bundle of “alive” outcomes rises as a steep sigmoid over about 0.1–0.2 of the dial (gain about 0.05 to 0.17 at mild drift), not as a single step. A loop can be fully “closed” at a gain of 0.05–0.1 and still leave nothing alive. Closure is not the switch.

**Table 1.** Transition fits for the liveliness index *L* (primary) and fraction alive at the end (second). Logistic *c*<sub>0</sub> and 10–90% width *w* are shown with 95% creature-level bootstrap confidence intervals. Rise is the fitted logistic high minus low. Source: `results.md`.

| Harshness | Axis | Outcome | Call | Logistic *c*<sub>0</sub> [95% CI] | Width *w* [95% CI] | Rise |
|---|---|---|---|---|---|---|
| Mild | Gain | *L* | STEEP-CONTINUOUS | 0.113 [0.113, 0.113] | 0.118 [0.118, 0.118] | 1.00 |
| Mild | Reliability | *L* | STEEP-CONTINUOUS | 0.525 [0.525, 0.537] | 0.188 [0.188, 0.211] | 0.94 |
| Mild | Delay | *L* | SHARP | 0.887 [0.887, 0.887] | 0.036 [0.036, 0.041] | 0.95 |
| Mild | Coverage | *L* | SHARP | 0.975 [0.975, 0.988] | 0.002 [0.002, 0.003] | 0.95 |
| Medium | Gain | *L* | STEEP-CONTINUOUS | 0.225 [0.213, 0.225] | 0.132 [0.118, 0.132] | 0.82 |
| Medium | Reliability | *L* | STEEP-CONTINUOUS | 0.887 [0.887, 0.900] | 0.167 [0.167, 0.188] | 0.80 |
| Medium | Delay | *L* | SHARP | 0.887 [0.887, 0.887] | 0.036 [0.032, 0.041] | 0.79 |
| Medium | Coverage | *L* | SHARP | 0.975 [0.975, 0.988] | 0.002 [0.002, 0.004] | 0.79 |
| Harsh | All four axes | *L* | SMOOTH (flat at zero) | — | — | 0.00 |
| Mild | Gain | Alive | SHARP | 0.088 [0.088, 0.088] | 0.032 [0.029, 0.032] | 1.00 |
| Mild | Reliability | Alive | STEEP-CONTINUOUS | 0.512 [0.512, 0.525] | 0.167 [0.157, 0.188] | 1.00 |
| Mild | Delay | Alive | SHARP | 0.875 [0.875, 0.875] | 0.023 [0.023, 0.023] | 1.00 |
| Mild | Coverage | Alive | SHARP | 0.975 [0.975, 0.975] | 0.002 [0.002, 0.002] | 1.00 |
| Medium | Gain | Alive | SHARP | 0.175 [0.175, 0.188] | 0.066 [0.058, 0.078] | 0.88 |
| Medium | Reliability | Alive | STEEP-CONTINUOUS | 0.887 [0.881, 0.900] | 0.167 [0.167, 0.188] | 0.89 |
| Medium | Delay | Alive | SHARP | 0.875 [0.875, 0.875] | 0.023 [0.020, 0.026] | 0.87 |
| Medium | Coverage | Alive | SHARP | 0.975 [0.975, 0.988] | 0.002 [0.002, 0.004] | 0.88 |
| Harsh | All four axes | Alive | SMOOTH (flat at zero) | — | — | 0.00 |

*Note.* Harsh *c*<sub>0</sub> and *w* estimates are omitted from the table because they come from logistic fits to flat-zero curves (reported *c*<sub>0</sub> = −0.050, *w* = 2.197) and do not describe a transition. BIC differences of linear versus logistic were very large on the livable curves (thousands to hundreds of thousands) because the point standard errors are tiny; those deltas are not informative about effect size. The width and location estimates are the useful outputs. Widths are in units of the dial range and depend on how each dial was scaled.

**Figure 1.** Liveliness (*L*), fraction alive, recovery, and error as functions of the closure dial *c*, for each axis and harshness. Chart file: [15_curves.png](../15_Loop_Closure/charts/15_curves.png).

### The threshold is not “the loop exists”; it is where loop authority matches the world

The gain-axis threshold moved with drift as control theory predicts (Table 2; Figure 2). On the two pre-registered livable levels, observed *c*<sub>0</sub> for *L* was 0.113 at *d* = 0.03 and 0.225 at *d* = 0.06, against predicted values of 0.11 and 0.22, both within the ±0.10 tolerance. The delay-axis threshold did not move with harshness (*c*<sub>0</sub> = 0.887 at both mild and medium), as predicted. Coverage stayed at *c*<sub>0</sub> = 0.975 at both livable levels, also as predicted.

A post-hoc (not pre-registered) gain-axis sweep at five drift levels confirmed the same pattern on the livable range: *c*<sub>0</sub> = 0.113 (*d* = 0.03), 0.175 (0.045), 0.225 (0.06), and 0.338 (0.08; rise only 0.11, barely livable). At *d* = 0.10 the rise was 0.00. A linear fit of *c*<sub>0</sub> on *d* over the livable levels was *c*<sub>0</sub> = 4.43*d* − 0.026, against the pre-registered slope of 3.7*d*.

Cross-axis consistency in loop authority *Γ* = *g*·*p* **failed** for reliability. Predicted reliability thresholds were 0.22 (mild) and 0.44 (medium); observed *c*<sub>0</sub> was 0.525 and 0.887, about twice the predicted authority (ratio of authority at threshold, reliability/gain: 2.33 mild, 1.97 medium, versus the pre-registered consistent range of 0.75–1.33). Intermittent firing needed about twice the authority that a steady loop needed in this model, so *g*·*p* is not the invariant. A possible reason, untested, is that the 0.15 actuator limit saturates catch-up corrections after missed firings.

**Table 2.** Control-theory predictions versus observed transition location on *L* (logistic *c*<sub>0</sub>). Tolerance ±0.10. Source: `results.md`.

| Harshness | Axis | Predicted *c*\* | Observed *c*<sub>0</sub> [95% CI] | As predicted? |
|---|---|---|---|---|
| Mild | Gain | 0.11 | 0.113 [0.113, 0.113] | Yes |
| Mild | Reliability | 0.22 | 0.525 [0.525, 0.537] | No |
| Mild | Delay | 0.92 | 0.887 [0.887, 0.887] | Yes |
| Mild | Coverage | 1.00 | 0.975 [0.975, 0.988] | Yes |
| Medium | Gain | 0.22 | 0.225 [0.213, 0.225] | Yes |
| Medium | Reliability | 0.44 | 0.887 [0.887, 0.900] | No |
| Medium | Delay | 0.92 | 0.887 [0.887, 0.887] | Yes |
| Medium | Coverage | 1.00 | 0.975 [0.975, 0.988] | Yes |
| Harsh | All four axes | 0.37 / 0.74 / 0.92 / 1.00 | No transition (flat at zero) | No (level unlivable) |

### Complexity alone does not explain it

Open-loop controls matched for action complexity did not reach life at mild or medium harshness (Table 3; Figure 2). YOKED, RANDOM, NONE, and FF-MEAN all gave *L* = 0.000, against a closed-loop *L* of 0.952 (mild; 1.000 alive) and 0.789 (medium; 0.876 alive). FF-EXACT, which knew each creature’s exact deterministic drift but not the noise or the perturbation, reached only *L* = 0.062 mild (0.112 alive) and *L* = 0.056 medium (0.098 alive). No control met the pre-registered “reaches life” bar of *L* ≥ 0.5 × closed-loop *L*. Contingent correction, not action volume or pre-programmed complexity, is what mattered.

**Table 3.** Open-loop controls versus the nominal closed loop. Source: `results.md`.

| Harshness | Condition | Liveliness *L* | Alive | Error *E* | Recovered |
|---|---|---|---|---|---|
| Mild | Closed reference | 0.952 | 1.000 | 0.072 | 1.000 |
| Mild | Yoked | 0.000 | 0.000 | 0.981 | 0.000 |
| Mild | Random | 0.000 | 0.000 | 0.975 | 0.000 |
| Mild | FF-MEAN | 0.000 | 0.000 | 0.937 | 0.000 |
| Mild | FF-EXACT | 0.062 | 0.112 | 0.520 | 0.000 |
| Mild | Open (none) | 0.000 | 0.000 | 0.973 | 0.000 |
| Medium | Closed reference | 0.789 | 0.876 | 0.215 | 0.856 |
| Medium | Yoked | 0.000 | 0.000 | 0.990 | 0.000 |
| Medium | Random | 0.000 | 0.000 | 0.988 | 0.000 |
| Medium | FF-MEAN | 0.000 | 0.000 | 0.969 | 0.000 |
| Medium | FF-EXACT | 0.056 | 0.098 | 0.542 | 0.000 |
| Medium | Open (none) | 0.000 | 0.000 | 0.987 | 0.000 |
| Harsh | Closed reference | 0.000 | 0.000 | 0.957 | 0.000 |
| Harsh | All five controls | 0.000 | 0.000 | 0.941–0.994 | 0.000 |

**Figure 2.** Left: liveliness of the closed loop versus open-loop controls. Right: how the *L* threshold *c*<sub>0</sub> moves with pre-registered drift *d*. The drop at *d* = 0.10 is the unlivable harsh level, not a downward shift of a real threshold. Chart file: [15_controls_and_thresholds.png](../15_Loop_Closure/charts/15_controls_and_thresholds.png).

### Post-hoc: how much of the gain-axis width is population heterogeneity?

This analysis was not pre-registered. At medium harshness (*d* = 0.06), the lognormal standard deviation of per-variable drift multipliers was varied (Table 4). With identical per-creature drift (sd = 0), the fraction-alive width was 0.023, nearly a step; at sd = 0.1, 0.25, and 0.5 it was 0.032, 0.066, and 0.118. For *L*, the width stayed about 0.12 even with no heterogeneity (0.118 at sd = 0; 0.132 at the pre-registered sd of 0.25), because error and recovery vary continuously. The individual survival threshold is sharp; a population of varied creatures smears it into a steep curve.

**Table 4.** Post-hoc gain-axis width versus population heterogeneity (medium harshness). Source: `results_posthoc_het.md`.

| Drift heterogeneity sd | Alive *c*<sub>0</sub> | Alive width *w* | *L* *c*<sub>0</sub> | *L* width *w* |
|---|---|---|---|---|
| 0.0 | 0.138 | 0.023 | 0.175 | 0.118 |
| 0.1 | 0.150 | 0.032 | 0.188 | 0.132 |
| 0.25 | 0.175 | 0.066 | 0.225 | 0.132 |
| 0.5 | 0.213 | 0.118 | 0.263 | 0.211 |

---

## Results, Part B: self-tracking and the 2 × 2 factorial

### The 2 × 2: loop × self-tracking

Cell means and bootstrap effects are in Tables 5 and 6 and in Figure 3. At mild drift, the main effect of the loop on *L* was +0.817 [+0.807, +0.826], the main effect of self-tracking was +0.166 [+0.156, +0.175], and the interaction was −0.269 [−0.289, −0.251]: tracking added little once the loop already corrected (sub-additive, as predicted). At medium drift, the loop effect was +0.839 [+0.815, +0.863], the tracking effect was +0.050 [+0.044, +0.057], and the interaction was **+0.100 [+0.087, +0.114]**: tracking alone was useless, but it added about +0.10 on top of a closed loop (homeostatic error fell from 0.215 to 0.095). At harsh drift, *L* was zero in every cell.

Self-tracking with an open loop (“models itself but cannot correct”) only partly rescued life, and only when the world was gentle. In the anticipating reading (the self-model drove feed-forward, with reactive feedback off), *L* was 0.300 at mild drift (0.66 alive, but only 0.03 recovered), against 0.952 for the closed loop without tracking. At medium drift that cell was *L* = 0.000. The read-only reading (the model existed but was not wired to action) was identical to open/off by construction (maximum absolute difference in *L* = 0.0000). Self-modelling without any way to act changed nothing. With a way to act, it helped only in a gentle world, and it never replaced the closed loop.

Pre-registered Part B predictions: “both main effects positive at every harshness” was true at mild and medium and void at harsh; “interaction negative” was true at mild and **false at medium (+0.100)**; “tracking alone partly rescues” was true at mild and false at medium.

**Table 5.** 2 × 2 cell means: *L* / fraction alive / error *E* / recovered. Source: `results_partB.md`.

| Harshness | Open, off | Open, tracking | Closed, off | Closed, tracking |
|---|---|---|---|---|
| Mild | 0.000 / 0.00 / 0.973 / 0.00 | 0.300 / 0.66 / 0.462 / 0.03 | 0.952 / 1.00 / 0.072 / 1.00 | 0.983 / 1.00 / 0.026 / 1.00 |
| Medium | 0.000 / 0.00 / 0.987 / 0.00 | 0.000 / 0.00 / 0.972 / 0.00 | 0.789 / 0.88 / 0.215 / 0.86 | 0.889 / 0.91 / 0.095 / 0.91 |
| Harsh | 0.000 / 0.00 / 0.993 / 0.00 | 0.000 / 0.00 / 0.990 / 0.00 | 0.000 / 0.00 / 0.957 / 0.00 | 0.000 / 0.00 / 0.949 / 0.00 |

**Table 6.** Main effects and interaction on *L* (creature-level bootstrap, 2,000 resamples; 95% CIs). An effect was counted as present if its CI excluded 0. Source: `results_partB.md`.

| Harshness | Loop main effect | Tracking main effect | Interaction (tracking effect when closed, minus tracking effect when open) |
|---|---|---|---|
| Mild | +0.817 [+0.807, +0.826] | +0.166 [+0.156, +0.175] | −0.269 [−0.289, −0.251] |
| Medium | +0.839 [+0.815, +0.863] | +0.050 [+0.044, +0.057] | +0.100 [+0.087, +0.114] |
| Harsh | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.001] |

### Onset: there is no critical period beyond survivorship

Benefit declined gradually with later onset, and a late switch-on still helped (Table 7; Figure 3). At mid loop and mild drift, *L* was 0.516 without tracking and 0.965 from conception, then 0.957, 0.940, 0.910, and 0.801 for onset at 5%, 15%, 30%, and 60% of life. In the cohort still alive at tick 240 (*n* = 464), the corresponding values were 0.556 off and 0.965, 0.957, 0.940, 0.914, and 0.863. At mid loop and medium drift, *L* was 0.433 off and 0.875 from conception, then 0.846, 0.809, 0.766, and 0.646 (cohort *n* = 384: 0.563 off, then 0.967, 0.959, 0.941, 0.915, and 0.841). At a fully closed loop the ceiling was already high, so later onset still helped, just less (mild: 0.952 off to 0.983 from conception and 0.964 at 60%; medium: 0.789 to 0.889 and 0.816).

The one apparently sharp onset effect is not a critical window. At an open loop and mild drift, *L* was 0.300 from conception, but any later onset gave 0.000, because creatures without help died at a median of tick 15, before any later onset could turn on. There were no open-loop survivors at tick 240 to form a cohort. At medium and harsh drift, open-loop *L* was 0.000 at every onset, including from conception.

**Table 7.** Mean *L* by onset age [fraction alive / recovered]. “Cohort” is the set of creatures alive at tick 240 in the no-tracking cell of the same loop level. Source: `results_partB.md`.

| Harshness | Loop | Off | Conception (t = 0) | 5% (t = 20) | 15% (t = 60) | 30% (t = 120) | 60% (t = 240) |
|---|---|---|---|---|---|---|---|
| Mild | Open (all) | 0.000 [0.00/0.00] | 0.300 [0.66/0.03] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] | 0.000 [0.00/0.00] |
| Mild | Mid (all) | 0.516 [0.93/0.25] | 0.965 [1.00/1.00] | 0.957 [1.00/1.00] | 0.940 [1.00/1.00] | 0.910 [1.00/1.00] | 0.801 [0.93/0.93] |
| Mild | Mid (cohort, *n* = 464) | 0.556 [1.00/0.27] | 0.965 [1.00/1.00] | 0.957 [1.00/1.00] | 0.940 [1.00/1.00] | 0.914 [1.00/1.00] | 0.863 [1.00/1.00] |
| Mild | Full (all; cohort *n* = 500, identical) | 0.952 [1.00/1.00] | 0.983 [1.00/1.00] | 0.981 [1.00/1.00] | 0.978 [1.00/1.00] | 0.973 [1.00/1.00] | 0.964 [1.00/1.00] |
| Medium | Open (all) | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Medium | Mid (all) | 0.433 [0.75/0.24] | 0.875 [0.91/0.90] | 0.846 [0.88/0.88] | 0.809 [0.86/0.86] | 0.766 [0.84/0.84] | 0.646 [0.77/0.72] |
| Medium | Mid (cohort, *n* = 384) | 0.563 [0.98/0.32] | 0.967 [1.00/1.00] | 0.959 [1.00/1.00] | 0.941 [1.00/1.00] | 0.915 [1.00/1.00] | 0.841 [1.00/0.93] |
| Medium | Full (all) | 0.789 [0.88/0.86] | 0.889 [0.91/0.91] | 0.885 [0.91/0.91] | 0.867 [0.90/0.89] | 0.853 [0.89/0.89] | 0.816 [0.88/0.86] |
| Medium | Full (cohort, *n* = 442) | 0.893 [0.99/0.97] | 0.976 [1.00/0.99] | 0.972 [1.00/0.99] | 0.965 [1.00/0.99] | 0.954 [1.00/0.99] | 0.923 [1.00/0.97] |
| Harsh | Open, mid, and full | 0.000 in every onset cell; no tick-240 survivors |  |  |  |  |  |

### Is self-tracking a sharper on/off than loop closure?

Only where it carries the whole load, and even then the rescue is partial (Table 8). On the tracking-strength dial with an open loop at mild drift, the call was SHARP (*w* = 0.029 [0.016, 0.036], rising only at full strength around *β* = 1.0), against a loop-gain width of 0.118. Tracking was sharper by the pre-registered confidence-interval rule, but *L* reached only 0.300 at full strength (the fitted logistic asymptote of 0.60 is an extrapolation). At the mid loop the tracking dial was SMOOTH (*w* = 0.968; benefit was roughly proportional to strength). At the closed loop there was almost no room (rise 0.05). At medium drift with an open loop there was no effect at all (flat, rise 0.00). There is no general sharp on/off for self-tracking. The on/off look at an open loop is a threshold of “cancel enough of the drift to survive 400 ticks.”

**Table 8.** Sharpness of each factor alone, on *L*. FLAT means rise < 0.05 (no transition). Source: `results_partB.md`.

| Harshness | What is varied | Loop context | Call | *c*<sub>0</sub> [CI] | Width *w* [95% CI] | Rise |
|---|---|---|---|---|---|---|
| Mild | Loop gain alone (Part A, tracking off) | — | STEEP-CONTINUOUS | 0.113 [0.113, 0.113] | 0.118 [0.118, 0.118] | 1.00 |
| Mild | Tracking strength *β* | Open | SHARP | 1.000 [0.988, 1.025] | 0.029 [0.016, 0.036] | 0.60 |
| Mild | Tracking strength *β* | Mid | SMOOTH | −0.050 [−0.050, −0.050] | 0.968 [0.968, 0.968] | 0.90 |
| Mild | Tracking strength *β* | Full | SMOOTH | 0.250 [0.250, 0.250] | 1.375 [1.375, 1.375] | 0.05 |
| Medium | Loop gain alone (Part A, tracking off) | — | STEEP-CONTINUOUS | 0.225 [0.213, 0.225] | 0.132 [0.118, 0.132] | 0.82 |
| Medium | Tracking strength *β* | Open | FLAT (no effect) | — | — | 0.00 |
| Medium | Tracking strength *β* | Mid | SMOOTH | −0.050 [−0.050, −0.038] | 1.223 [1.088, 1.375] | 0.95 |
| Medium | Tracking strength *β* | Full | SMOOTH | 0.300 [−0.050, 0.475] | 1.546 [0.861, 2.197] | 0.17 |
| Harsh | Loop gain, tracking strength, and onset | All | FLAT (no effect) | — | — | 0.00 |

**Figure 3.** Top: 2 × 2 means of *L* at each harshness. Bottom: tracking-strength dial (solid) and onset-age sweep (dashed) at open, mid, and full loop levels. Chart file: [15B_selftracking.png](../15_Loop_Closure/charts/15B_selftracking.png).

---

## Limitations

This is a toy model with fixed parameters set before the run. One smoke test of the medium gain curve was seen before the Part A README and is noted there. There was one world draw per harshness, with common random numbers across dial levels. Bootstrap confidence intervals resample creatures only, so they are narrow (often at grid resolution) and say nothing about world-to-world variation.

The pre-registered harsh level is unlivable because of the actuator limit, so claims about how the threshold moves with harshness rest on the mild and medium levels plus two post-hoc drift levels. The extra harshness sweep and the heterogeneity check were not pre-registered. The SMOOTH calls for the harsh cells are flat curves, not smooth transitions.

The reliability axis did not obey the predicted *g*·*p* scaling. The explanation offered above is untested.

The self-tracker is an idealised disturbance observer built from the creature’s own state sensing and actions. It should not be read as evidence about real self-awareness. Because it uses state sensing, the “open loop + tracking” cell is not strictly feedback-free.

Nothing in this study speaks to consciousness, and nothing here shows that a loop *is* life in any substrate other than this model. The loop was built in by design. The results show that, in this model, survival depends on whether a self-correcting loop can keep pace with its world, not on closure as a mere on/off flag, and not on activity or complexity without contingent correction. Replication in a different setup — in particular a simple chemical reaction model, as outlined in *Living Loop — Comparison with Existing Theories*, Test E — is the next step that could make the claim much harder to dismiss as an artefact of these creatures.

---

## What this does for the thesis

Test 15 was designed as Test A in the comparison document: if persistence rose smoothly with the closure dial, the claim of a threshold for life would be in trouble. The result is more precise than a simple yes or no. “Alive” behaviour does not rise as a smooth ramp, and it does not switch on as one universal step at the moment the loop closes. Survival collapses within a narrow band once the loop loses authority relative to the world: sharply for delay and coverage, steeply but continuously for gain and reliability. The location of that switch is set by loop-versus-world matching, so there is no fixed “closure level” at which life appears. Open-loop systems matched on activity or complexity scored about zero. Self-tracking helps a loop that already works, especially in a tougher livable world, but it cannot rescue a creature that cannot correct, and there is no critical window for turning it on.

The claim that best fits these results is therefore not “life begins when the loop closes.” It is: **life switches on when a self-correcting loop can keep pace with its world.**

---

## Source files

Pre-registration: `README.md`. Narrative report: `REPORT.md`. Auto-generated tables: `results.md` (Part A), `results_partB.md` (Part B and the post-hoc drift sweep), `results_posthoc_het.md`. Machine-readable Part A fits: `stats15.json`. Raw arrays: `raw15.npz`, `raw15_st.npz`, `raw15_extra.npz`. Code: `code/sim15.py`, `sim15_st.py`, `sim15_extra.py`, `analysis15.py`, `analysis15_st.py`, `posthoc_het.py`. Charts: `charts/15_curves.png`, `15_controls_and_thresholds.png`, `15B_selftracking.png`. All of these are in [Test 15 — Loop Closure](../15_Loop_Closure/).
