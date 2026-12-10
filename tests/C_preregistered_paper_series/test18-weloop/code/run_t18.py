import csv, json, time
from multiprocessing import Pool
import weloop as W
SEEDS = list(range(3001, 3061))
def jobs():
    return [(c, p, s, w) for w in ("survivable", "hard") for c in W.COND for p in W.PROFILES for s in SEEDS]
def run(j):
    return W.run_pair(*j)
if __name__ == "__main__":
    t = time.time(); J = jobs()
    json.dump({"seeds": SEEDS, "conditions": {k: dict(zip(["A_includes", "B_includes", "sense", "self_model"], v))
               for k, v in W.COND.items()}, "profiles": W.PROFILES,
               "constants": dict(LOW=W.LOW, HORIZON=W.HORIZON, GIVE_COST=W.GIVE_COST, GIVE_EFF=W.GIVE_EFF,
                                 V_RATE=W.V_RATE, MAP_RANGE=W.MAP_RANGE, DELAY=W.DELAY),
               "rng": "life world rng(seed); creature A rng([seed,1]); B rng([seed,2]); scramble rng([seed,3])"},
              open("../data/seeds.json", "w"), indent=1)
    with Pool(6) as p: out = p.map(run, J, chunksize=4)
    with open("../data/raw_pairs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "pair trials in", round(time.time() - t), "s")
