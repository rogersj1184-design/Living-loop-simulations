"""Test 30b full run: kind B (trained B_1), seeds 10000-10059, 3 conditions x 3 probes + no-cue arm of aptitude_prep."""
import csv, time
import numpy as np
from multiprocessing import Pool
from t30b_family import CONDITIONS, PROBES, run_t30_trial
P = None
def _init(p):
    global P; P = p
def _w(a):
    c, pr, s, cue = a
    return run_t30_trial(c, pr, s, params=P, use_cue=cue)
if __name__ == "__main__":
    seeds = list(range(10000, 10060))
    tasks = [(c, pr, s, True) for pr in PROBES for c in CONDITIONS for s in seeds]
    tasks += [(c, "aptitude_prep", s, False) for c in CONDITIONS for s in seeds]
    t = time.time()
    with Pool(initializer=_init, initargs=(np.load("../models/B_1.npy"),)) as pool:
        rows = pool.map(_w, tasks, chunksize=4)
    with open("../data/t30b_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "rows in", round(time.time() - t, 1), "s")
