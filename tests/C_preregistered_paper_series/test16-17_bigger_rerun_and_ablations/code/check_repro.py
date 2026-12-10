"""With all new switches on, living_loop_t17 must reproduce Study 2 trial-for-trial (old seeds only)."""
import json, living_loop_t17 as L
raw = json.load(open("../../prereg_v2/study2_raw.json"))
P = {"Scout": (0.90, 0.20, 0.25), "Guardian": (0.20, 0.90, 0.25), "Buddy": (0.40, 0.40, 0.90)}
A = {"FULL": {}, "OPEN": {"closed_loop": False}, "NO_FEEL": {"feelings": False}, "NO_SELF": {"use_self_model": False},
     "NO_REPLAY": {"replay": False}, "NO_MEMORY": {"memory": False}}
n = bad = 0
for r in raw:
    if r["cond"] in A and r["seed"] % 6 == 1:
        cu, ca, so = P[r["profile"]]; kw = dict(feelings=True, use_self_model=True); kw.update(A[r["cond"]])
        o = L.run_one(L.Dials(r["profile"], cu, ca, so, **kw), r["seed"], r["world"])
        n += 1; bad += (o["life_steps"] != r["life_steps"]) or (o["survived_life"] != r["survived"])
print(f"repro: {n} Study 2 trials re-run, {bad} mismatches")
