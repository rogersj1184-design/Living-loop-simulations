"""Test 34 Pilot 1 runner - PILOT / EXPLORATORY. Usage: python t34_run_pilot1.py OUTDIR GENS SEEDS..."""
import sys, os, time, csv, json
import numpy as np
from multiprocessing import Pool
import t33_base as B
import t34_world as T

def _job(a):
    arm, seed, gens = a
    B.set_params(np.load(os.path.join(os.path.dirname(__file__), "B_1.npy")))
    B.P4 = True; B.BRAIN_TWO_PARENT = True
    t0 = time.time()
    w = T.T34World(seed, arm, gens=gens)
    recs = w.run()
    return recs, w.lineage, time.time() - t0

def write(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys); wr.writeheader(); wr.writerows(rows)

if __name__ == "__main__":
    outdir, gens = sys.argv[1], int(sys.argv[2])
    seeds = [int(x) for x in sys.argv[3:]]
    os.makedirs(outdir, exist_ok=True)
    tasks = [(arm, s, gens) for arm in T.ARMS for s in seeds]
    t0 = time.time()
    with Pool(min(len(tasks), 8)) as pool:
        res = pool.map(_job, tasks)
    wall = time.time() - t0
    write(f"{outdir}/pilot1_generations.csv", [r for x in res for r in x[0]])
    write(f"{outdir}/pilot1_creatures.csv", [r for x in res for r in x[1]])
    params = {k: getattr(T, k) for k in dir(T) if k.isupper()}
    params.update({k: getattr(B, k) for k in ("CURIO_K", "GEN_STEPS", "GROUP", "WIND_DRAIN", "N_ROCK", "N_STICK", "N_FOOD")})
    params.update(seeds=seeds, gens=gens, arms=list(T.ARMS), wall_seconds=round(wall, 1), label="PILOT / EXPLORATORY")
    json.dump(params, open(f"{outdir}/pilot1_params.json", "w"), indent=1, default=str)
    print(len(tasks), "pilot lineages x", gens, "generations in", round(wall, 1), "s wall")
