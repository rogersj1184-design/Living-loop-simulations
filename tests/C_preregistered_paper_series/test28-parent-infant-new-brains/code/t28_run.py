"""Test 28 confirmatory run (no training: Test 27 individuals reused)."""
import csv, json, time
import numpy as np
from multiprocessing import Pool
import t28_family as F

SEEDS_240 = list(range(28001, 28081))   # 80 seeds x 3 individuals = 240 families (s = 2/7 cells)
SEEDS_180 = SEEDS_240[:60]              # 60 seeds x 3 individuals = 180 families (all other cells)
INDIV = [1, 2, 3]
LEVELS = [i / 7 for i in range(8)]


def cells():
    C = []
    for s in LEVELS:
        for c in ("ALONE", "KIN"):
            C.append((c, s, 300))
    for s in (0.0, 2 / 7):
        for c in ("UNCOUPLED", "NOKIN", "KIN_SCRAMBLED", "KIN_DELAYED", "KIN_NOSELF"):
            C.append((c, s, 300))
    for M in (150, 600):
        for c in ("ALONE", "KIN"):
            C.append((c, 2 / 7, M))
    C += [("ALONE_NOSELF", 2 / 7, 300), ("ALONE_NOSELF", 1.0, 300), ("KIN_BOTH_NOSELF", 2 / 7, 300)]
    return C


def one(j):
    b, k, c, sd, s, M = j
    return dict(brain=b, model=f"{b}_{k}", **F.run_family(b, np.load(f"../models/{b}_{k}.npy"), c, sd, s, M))


if __name__ == "__main__":
    t = time.time(); J = []
    for b in "AB":
        for c, s, M in cells():
            seeds = SEEDS_240 if (abs(s - 2 / 7) < 1e-9 and M == 300) else SEEDS_180
            J += [(b, k, c, sd, s, M) for sd in seeds for k in INDIV]
    json.dump(dict(seeds_240="28001-28080 (s = 2/7, M = 300 cells)", seeds_180="28001-28060 (all other cells)",
                   individuals="each seed run once by each of the 3 individuals (models/A_k, B_k = Test 27 models)",
                   rng="world rng(seed); parent [seed,1]; infant [seed,2]; scramble [seed,3]; impairment [seed,4] (as Test 19)",
                   cells=[(c, round(s, 4), M) for c, s, M in cells()], pilot="28901-28920"), open("../data/seeds.json", "w"), indent=1)
    with Pool(6) as p:
        out = p.map(one, J, chunksize=4)
    with open("../data/raw_families.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "family trials in", round(time.time() - t), "s")
