"""EXPLORATORY diagnostic (not pre-registered): what did the foresight term actually say?
Re-runs FULL seeds 6001-6020 x 3 temperaments with a logging wrapper (same results; logging only)."""
import json, numpy as np, run_t21 as R, living_loop_t21 as L
orig = L.Creature.build_foresight
def logged(self, tiles):
    v = orig(self, tiles)
    if self.phase == "life": self._fs.append(v)
    return v
L.Creature.build_foresight = logged
oi = L.Creature.__init__
def init(self, *a, **k): oi(self, *a, **k); self._fs = []
L.Creature.__init__ = init
out = []
for p, (cu, ca, so) in R.PROFILES.items():
    for s in range(6001, 6021):
        d = L.Dials(p, cu, ca, so, feelings=True, use_self_model=True)
        c_holder = {}
        orig_cls = L.Creature
        class C(orig_cls):
            def __init__(self, *a, **k): super().__init__(*a, **k); c_holder["c"] = self
        R.run_trial(d, s, C)
        fs = np.array(c_holder["c"]._fs)
        out.append(dict(mean=float(fs.mean()), pos=float((fs > 0).mean()), p90=float(np.percentile(fs, 90)), mx=float(fs.max())))
m = {k: float(np.mean([o[k] for o in out])) for k in out[0]}
print("foresight term (in viability units, x via_w=1.1 in score) over life steps, FULL, 60 trials:", m)
json.dump(dict(summary=m, trials=out), open("../results/diag_foresight_EXPLORATORY.json", "w"), indent=1)
