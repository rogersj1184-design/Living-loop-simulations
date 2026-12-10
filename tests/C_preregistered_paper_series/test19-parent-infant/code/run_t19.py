import csv, json, time
from multiprocessing import Pool
import parent_infant as T
SEEDS = list(range(4001, 4061)); LEVELS = [i / 7 for i in range(8)]
def jobs():
    J = []
    for s in LEVELS:
        for c in ("ALONE", "KIN"):
            J += [(c, p, sd, s, 300) for p in T.PROFILES for sd in SEEDS]
    for s in (0.0, 2 / 7):
        for c in ("UNCOUPLED", "NOKIN", "KIN_SCRAMBLED", "KIN_DELAYED", "KIN_NOSELF"):
            J += [(c, p, sd, s, 300) for p in T.PROFILES for sd in SEEDS]
    for M in (150, 600):
        for c in ("ALONE", "KIN"):
            J += [(c, p, sd, 2 / 7, M) for p in T.PROFILES for sd in SEEDS]
    return J
def run(j):
    c, p, sd, s, M = j; return T.run_family(c, p, sd, s, M)
if __name__ == "__main__":
    t = time.time(); J = jobs()
    json.dump({"seeds": SEEDS, "levels": LEVELS, "conditions": {k: dict(zip(["parent", "parent_includes_infant", "sense",
               "parent_self_model", "KIN"], v)) for k, v in T.COND.items()}, "M_default": 300, "M_sweep": [150, 300, 600],
               "rng": "world rng(seed); parent [seed,1]; infant [seed,2]; scramble [seed,3]; infant impairment [seed,4]"},
              open("../data/seeds.json", "w"), indent=1)
    with Pool(6) as p: out = p.map(run, J, chunksize=4)
    with open("../data/raw_families.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "family trials in", round(time.time() - t), "s")
