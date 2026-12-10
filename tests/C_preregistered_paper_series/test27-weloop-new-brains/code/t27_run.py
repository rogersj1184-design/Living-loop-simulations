"""Test 27 confirmatory run: 'train' (3 A evolutions + 3 B pair-learners, paired TWO_WAY world, all channels on),
then 'test' (7 Test 18 conditions per brain; changing world seeds 27001-27300, static world 27001-27150)."""
import sys, json, time, csv
import numpy as np
from multiprocessing import Pool
import t27_weloop as W, t27_train as T

SEEDS = list(range(27001, 27301))
STATIC_SEEDS = SEEDS[:150]
RUNS = [1, 2, 3]
WORKERS = 6


def train_all():
    info = {}
    with Pool(WORKERS) as pool:
        res = pool.map(T.pretrain_B, [(r, 300) for r in RUNS], chunksize=1)
        for r, (w, i) in zip(RUNS, res):
            np.save(f"../models/B_{r}.npy", w); info[f"B_{r}"] = i; print("B", r, i, flush=True)
        for r in RUNS:
            t = time.time(); g, i = T.evolve(r, pool=pool); i["secs"] = time.time() - t
            np.save(f"../models/A_{r}.npy", g); info[f"A_{r}"] = i; print("A", r, i["champion_fitness"], round(i["secs"]), flush=True)
    json.dump(info, open("../models/training_log.json", "w"), indent=1)


def one(job):
    brain, model, cond, seed, world = job
    row = W.run_pair(brain, np.load(f"../models/{model}.npy"), cond, seed, world)
    return dict(brain=brain, model=model, **row)


def test_all():
    J = []
    for brain in ("A", "B"):
        for world, seeds in (("survivable", SEEDS), ("hard", STATIC_SEEDS)):
            for cond in W.COND:
                for i, s in enumerate(seeds):
                    J.append((brain, f"{brain}_{RUNS[i % 3]}", cond, s, world))
    with Pool(WORKERS) as pool:
        out = pool.map(one, J, chunksize=4)
    keys = list(out[0])
    with open("../data/raw_pairs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(out)
    print(len(out), "pair trials", flush=True)


if __name__ == "__main__":
    t = time.time()
    json.dump(dict(changing_world_seeds="27001-27300", static_world_seeds="27001-27150", individuals=RUNS,
                   seed_to_individual="seed index i -> individual RUNS[i % 3], same in every condition",
                   rng="life world rng(seed); creature A rng([seed,1]); B rng([seed,2]); scramble rng([seed,3]) (as Test 18)",
                   training_seeds_A="7,000,000 + run*100,000 + gen*100 + k (champion pick +90,000)",
                   training_seeds_B="8,000,000 + chain*10,000 + i", pilot_seeds="27901-27940, smoke seed 27999",
                   constants=dict(LOW=W.LOW, HORIZON=W.HORIZON, GIVE_COST=W.GIVE_COST, GIVE_EFF=W.GIVE_EFF,
                                  V_RATE=W.V_RATE, MAP_RANGE=W.MAP_RANGE, DELAY=W.DELAY, RESERVE=W.RESERVE)),
              open("../data/seeds.json", "w"), indent=1)
    if sys.argv[1] in ("train", "all"):
        train_all()
    if sys.argv[1] in ("test", "all"):
        test_all()
    print("secs", round(time.time() - t))
