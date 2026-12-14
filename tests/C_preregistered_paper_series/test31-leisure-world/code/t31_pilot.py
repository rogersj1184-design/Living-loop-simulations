"""Test 31 calibration pilot: seeds 31001-31004, 4 abundance levels x 2 reward modes x 3 conditions.
Not confirmatory. Writes ../pilot/pilot_trials.csv."""
import csv, time, sys
import numpy as np
from multiprocessing import Pool
import t31_family as F
SEEDS = [int(s) for s in sys.argv[1:]] or list(range(31001, 31005))
P = None
def _init(p):
    global P; P = p
def _w(a):
    return F.run_t31_trial(a[0], a[1], a[2], a[3], P)
if __name__ == "__main__":
    tasks = [(c, lv, m, s) for lv in F.LEVELS for m in F.MODES for c in F.CONDITIONS for s in SEEDS]
    t = time.time()
    with Pool(initializer=_init, initargs=(np.load("../models/B_1.npy"),)) as pool:
        rows = pool.map(_w, tasks)
    dt = time.time() - t
    with open("../pilot/pilot_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "trials in", round(dt, 1), "s wall;", round(sum(1 for _ in rows) * 0.29, 1), "s CPU approx")
