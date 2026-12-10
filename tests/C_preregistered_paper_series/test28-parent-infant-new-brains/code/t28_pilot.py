"""PILOT (exploratory): seeds 28901-28920 x 3 individuals = 60 families per cell; ALONE and KIN at s = 2/7 and s = 0."""
import json, numpy as np
from multiprocessing import Pool
import t28_family as F
def run(j):
    b, m, c, sd, s = j; return dict(b=b, c=c, **F.run_family(b, np.load(f"../models/{m}.npy"), c, sd, s))
if __name__ == "__main__":
    J = [(b, f"{b}_{k}", c, sd, s) for b in "AB" for c in ("ALONE", "KIN") for s in (0.0, 2 / 7) for sd in range(28901, 28921) for k in (1, 2, 3)]
    with Pool(6) as p: out = p.map(run, J, chunksize=4)
    res = {}
    for b in "AB":
        for c in ("ALONE", "KIN"):
            for s in (0.0, 2 / 7):
                x = [r for r in out if r["b"] == b and r["c"] == c and abs(r["s"] - round(s, 4)) < 1e-6]
                res[f"{b} {c} s={s:.3f}"] = [sum(r["infant_mature"] for r in x), len(x), sum(int(r["gives"] or 0) for r in x)]
    for k, v in res.items(): print(k, v)
    json.dump(res, open("../pilot/pilot.json", "w"), indent=1)
