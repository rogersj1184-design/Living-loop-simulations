"""Test 32 runner. Pilot: seeds 32001-32004 (not confirmatory). Writes generation, creature and transmission rows.
Usage: cd code && /workspace/ll-venv/bin/python t32_run.py ../pilot pilot 32001 32002 32003 32004 [gens]
Confirmatory seeds are set in PLAN.md (draft, not locked); do not run them before approval."""
import csv, sys, time
import numpy as np
from multiprocessing import Pool
import t32_world as W

def _init():
    W.set_params(np.load("../models/B_1.npy"))

def _job(a):
    arch, tr, seed, gens = a
    return W.run_lineage(arch, tr, seed, gens=gens)

def write(path, rows):
    if not rows:
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

if __name__ == "__main__":
    outdir, tag = sys.argv[1], sys.argv[2]
    args = [int(x) for x in sys.argv[3:]]
    gens = 10
    if len(args) and args[-1] < 100:   # optional trailing generation count
        gens = args[-1]; args = args[:-1]
    seeds = args or [32001, 32002, 32003, 32004]
    tasks = [(a, t, s, gens) for a in W.ARCHITECTURES for t in W.TRANSMISSIONS for s in seeds]
    t0 = time.time()
    with Pool(initializer=_init) as pool:
        res = pool.map(_job, tasks)
    dt = time.time() - t0
    write(f"{outdir}/{tag}_generations.csv", [r for recs, _, _ in res for r in recs])
    write(f"{outdir}/{tag}_creatures.csv", [r for _, lin, _ in res for r in lin])
    write(f"{outdir}/{tag}_transmission.csv", [r for _, _, tl in res for r in tl])
    print(len(tasks), "lineages x", gens, "generations in", round(dt, 1), "s wall;",
          round(dt * 8 / max(1, len(tasks) * gens), 2), "s wall per lineage-generation on this pool")
