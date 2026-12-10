"""EXPLORATORY diagnostic (not pre-registered; run after the main analysis): how big were the planner's
values compared with the rest of the action scores, and how often did the planner favour investing?
Re-runs FULL, seeds 7001-7020 x 3 temperaments, with logging only."""
import json, numpy as np, run_t22 as R, living_loop_t22 as L
log = {"plan": [], "gap": []}
orig = L.Creature.choose_action
def wrapped(self, tiles, companion):
    a = orig(self, tiles, companion)
    if self.phase == "life":
        log["plan"].append(self._last_plan[7:11].copy())
    return a
L.Creature.choose_action = wrapped
for p, (cu, ca, so) in R.PROFILES.items():
    for s in range(7001, 7021):
        R.run_trial(L.Dials(p, cu, ca, so, feelings=True, use_self_model=True), s)
P = np.array(log["plan"]) * 1.1   # via_w-scaled contribution to the score
names = ["SHELTER", "PATH", "DEPOSIT", "WITHDRAW"]
res = {n: dict(mean=float(P[:, i].mean()), frac_pos=float((P[:, i] > 0).mean()), frac_gt_0p1=float((P[:, i] > 0.1).mean()),
               p99=float(np.percentile(P[:, i], 99)), max=float(P[:, i].max())) for i, n in enumerate(names)}
res["n_steps"] = int(len(P)); res["note"] = "values are via_w-scaled score contributions; for scale, the softmax temperature in choose_action is 0.12-0.35 (score gaps were not logged)"
print(json.dumps(res, indent=1)); json.dump(res, open("../results/diag_planner_EXPLORATORY.json", "w"), indent=1)
