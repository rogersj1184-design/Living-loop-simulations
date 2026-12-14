"""Test 30 PILOT v3 (smoke test): kind B (trained B_1), 5 seeds (30001-30005) x 3 conditions x 3 probes,
plus the no-cue arm of aptitude_prep = 60 trials. Usage: python t30_pilot.py"""
import csv, json, time
import numpy as np
import t30_family as F

SEEDS = list(range(30001, 30006))

if __name__ == "__main__":
    params = np.load("../models/B_1.npy")
    t0 = time.time()
    rows = [F.run_t30_trial(c, p, s, params=params) for p in F.PROBES for c in F.CONDITIONS for s in SEEDS]
    rows += [F.run_t30_trial(c, "aptitude_prep", s, params=params, use_cue=False) for c in F.CONDITIONS for s in SEEDS]
    dt = time.time() - t0
    with open("../pilot/pilot_v3_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    keys = ["life_steps", "survived_life", "look_count", "cue_sensed_steps", "mean_pre_test_arousal", "rest_share_cue",
            "move_share_cue", "post_test_mean_battery", "eat_recovery_steps", "eat_recovered", "reached_flip",
            "synthetic_replay_count", "novel_total_uses", "novel_per_look", "novel_per_100"]
    for p in F.PROBES + ("aptitude_prep",):
        for arm in (("cued", "uncued") if p == "aptitude_prep" else ("cued",)):
            if p == "aptitude_prep" and arm == "cued" and any(r["probe"] == p and r["arm"] == "uncued" for r in rows) and False:
                pass
            for c in F.CONDITIONS:
                x = [r for r in rows if r["probe"] == p and r["condition"] == c and r["arm"] == arm]
                if not x or (p != "aptitude_prep" and arm == "uncued"):
                    continue
                print(f"{p:15s} {arm:6s} {c:16s}", {k: round(float(np.mean([r[k] for r in x])), 3) for k in keys})
    print(f"{len(rows)} trials in {dt:.2f} s ({dt/len(rows):.3f} s/trial)")
    json.dump(dict(seeds=SEEDS, seconds=dt, n=len(rows)), open("../pilot/pilot_v3.json", "w"), indent=1)
