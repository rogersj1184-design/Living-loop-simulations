"""Test 30 full run: kind B with trained B_1, seeds 10000-10059, 3 conditions x 3 probes, plus the no-cue arm
of aptitude_prep (paired by seed). Writes ../data/t30_results.csv."""
import csv, os, time
import numpy as np
from multiprocessing import Pool
from t30_family import CONDITIONS, PROBES, run_t30_trial

PARAMS = None


def _worker(args):
    cond, probe, seed, cue = args
    return run_t30_trial(cond, probe, seed, world="survivable", kind="B", params=PARAMS, use_cue=cue)


def _init(params):
    global PARAMS
    PARAMS = params


if __name__ == "__main__":
    params = np.load("../models/B_1.npy")
    seeds = list(range(10000, 10060))
    tasks = [(c, p, s, True) for p in PROBES for c in CONDITIONS for s in seeds]
    tasks += [(c, "aptitude_prep", s, False) for c in CONDITIONS for s in seeds]
    t = time.time()
    with Pool(initializer=_init, initargs=(params,)) as pool:
        results = pool.map(_worker, tasks, chunksize=4)
    os.makedirs("../data", exist_ok=True)
    with open("../data/t30_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys())); w.writeheader(); w.writerows(results)
    print(f"Wrote {len(results)} rows to ../data/t30_results.csv in {time.time() - t:.1f} s")
