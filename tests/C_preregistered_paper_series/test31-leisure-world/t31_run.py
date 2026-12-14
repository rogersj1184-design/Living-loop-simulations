"""Test 31 confirmatory run, exactly as PLAN.md (seeds 20000-20059, 3 conditions x 4 levels x 2 modes = 1,440 trials)."""
import csv, time, hashlib
import numpy as np
from multiprocessing import Pool
import t31_family as F
P = None
def _init(p):
    global P; P = p
def _w(a):
    return F.run_t31_trial(a[0], a[1], a[2], a[3], P)
if __name__ == "__main__":
    h = hashlib.sha256(open("../PLAN.md", "rb").read()).hexdigest()
    assert h == "50b4fe9c6650e7b64fa2ae5ca1d176b955491a21c847d517de88cb90af4c9321", h
    seeds = list(range(20000, 20060))
    tasks = [(c, lv, m, s) for m in F.MODES for lv in F.LEVELS for c in F.CONDITIONS for s in seeds]
    t = time.time()
    with Pool(initializer=_init, initargs=(np.load("../models/B_1.npy"),)) as pool:
        rows = pool.map(_w, tasks, chunksize=4)
    dt = time.time() - t
    with open("../data/t31_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "trials in", round(dt, 1), "s wall; PLAN hash verified", h)
