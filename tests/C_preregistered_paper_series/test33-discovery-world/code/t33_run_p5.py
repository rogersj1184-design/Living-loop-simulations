"""Pilot 5 runner (exploratory). Pilot 4 rules plus pilot 5 switches.
Usage: python t33_run_p5.py OUTDIR GENS SEEDS...
Arms: p4base (pilot 4 rules), mandatory (5a), remove (5b), techtree (5c), all3 (a+b+c)."""
import sys, os, time
import numpy as np
from multiprocessing import Pool
import t33_world as W
from t33_run_p4 import write

ARMS = {"p4base": {}, "mandatory": {"MANDATORY_CHILD": True}, "remove": {"REMOVE_INVENTOR": True},
        "techtree": {"TECH_TREE": True}, "all3": {"MANDATORY_CHILD": True, "REMOVE_INVENTOR": True, "TECH_TREE": True}}

def _job(a):
    arm, seed, gens = a
    for k in ("MANDATORY_CHILD", "REMOVE_INVENTOR", "TECH_TREE"):
        setattr(W, k, False)
    W.set_params(np.load("../models/B_1.npy"))
    W.P4 = True; W.BRAIN_TWO_PARENT = True
    for k, v in ARMS[arm].items():
        setattr(W, k, v)
    w = W.World(seed, "full", gens=gens)
    recs = w.run()
    for rows in (recs, w.lineage, w.events, w.cascade_log):
        for r in rows:
            r["arm"] = arm
    return recs, w.lineage, w.events, w.cascade_log

if __name__ == "__main__":
    outdir, gens = sys.argv[1], int(sys.argv[2])
    seeds = [int(x) for x in sys.argv[3:]]
    os.makedirs(outdir, exist_ok=True)
    tasks = [(arm, s, gens) for arm in ARMS for s in seeds]
    t0 = time.time()
    with Pool() as pool:
        res = pool.map(_job, tasks)
    for i, name in enumerate(["generations", "creatures", "events", "cascade"]):
        write(f"{outdir}/pilot5_{name}.csv", [r for x in res for r in x[i]])
    print(len(tasks), "lineages x", gens, "generations in", round(time.time() - t0, 1), "s wall")
