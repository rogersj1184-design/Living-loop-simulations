"""Pilot runner with rule switches.
Usage: python t33_run_p4.py OUTDIR TAG GENS SEEDS... [--p4] [--brain2p] [--conds a,b]"""
import csv, sys, time
import numpy as np
from multiprocessing import Pool
import t33_world as W

def _init(p4, b2):
    W.set_params(np.load("../models/B_1.npy"))
    W.P4 = p4; W.BRAIN_TWO_PARENT = b2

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
    args = sys.argv[1:]
    p4 = "--p4" in args; b2 = "--brain2p" in args
    conds = list(W.CONDITIONS)
    if "--conds" in args:
        i = args.index("--conds"); conds = args[i + 1].split(","); del args[i:i + 2]
    args = [a for a in args if not a.startswith("--")]
    outdir, tag, gens = args[0], args[1], int(args[2])
    seeds = [int(x) for x in args[3:]]
    tasks = [(c, s, gens) for c in conds for s in seeds]
    t0 = time.time()
    with Pool(initializer=_init, initargs=(p4, b2)) as pool:
        res = pool.map(_job, tasks)
    dt = time.time() - t0
    write(f"{outdir}/{tag}_generations.csv", [r for a, _, _, _ in res for r in a])
    write(f"{outdir}/{tag}_creatures.csv", [r for _, b, _, _ in res for r in b])
    write(f"{outdir}/{tag}_events.csv", [r for _, _, c, _ in res for r in c])
    write(f"{outdir}/{tag}_cascade.csv", [r for _, _, _, d in res for r in d])
    print(len(tasks), "lineages x", gens, "generations in", round(dt, 1), "s wall; P4", p4, "BRAIN_TWO_PARENT", b2)
