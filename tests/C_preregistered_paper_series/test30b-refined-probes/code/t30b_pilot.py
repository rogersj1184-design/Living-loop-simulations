"""Test 30b pilot: kind B (trained B_1), seeds 30001-30005, 3 conditions x 3 probes + no-cue arm of aptitude_prep."""
import csv, time
import numpy as np
import t30b_family as F
SEEDS = list(range(30001, 30006))
if __name__ == "__main__":
    p = np.load("../models/B_1.npy")
    t0 = time.time()
    rows = [F.run_t30_trial(c, pr, s, params=p) for pr in F.PROBES for c in F.CONDITIONS for s in SEEDS]
    rows += [F.run_t30_trial(c, "aptitude_prep", s, params=p, use_cue=False) for c in F.CONDITIONS for s in SEEDS]
    dt = time.time() - t0
    with open("../pilot/pilot_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "trials in", round(dt, 2), "s")
