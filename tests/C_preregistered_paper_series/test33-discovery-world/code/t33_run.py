"""Test 33 exploratory pilot runner.
Usage: cd code && /workspace/ll-venv/bin/python t33_run.py ../pilot pilot 15 33001 33002 33003 33004"""
import csv, sys, time
import numpy as np
from multiprocessing import Pool
import t33_world as W

def _init():
    W.set_params(np.load("../models/B_1.npy"))

def _job(a):
    cond, seed, gens = a
    w = W.World(seed, cond, gens=gens)
    recs = w.run()
    return recs, w.lineage, w.events, w.cascade_log

def write(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)

if __name__ == "__main__":
    outdir, tag, gens = sys.argv[1], sys.argv[2], int(sys.argv[3])
    seeds = [int(x) for x in sys.argv[4:]]
    tasks = [(c, s, gens) for c in W.CONDITIONS for s in seeds]
    t0 = time.time()
    with Pool(initializer=_init) as pool:
        res = pool.map(_job, tasks)
    dt = time.time() - t0
    write(f"{outdir}/{tag}_generations.csv", [r for a, _, _, _ in res for r in a])
    write(f"{outdir}/{tag}_creatures.csv", [r for _, b, _, _ in res for r in b])
    write(f"{outdir}/{tag}_events.csv", [r for _, _, c, _ in res for r in c])
    write(f"{outdir}/{tag}_cascade.csv", [r for _, _, _, d in res for r in d])
    print(len(tasks), "lineages x", gens, "generations in", round(dt, 1), "s wall")
