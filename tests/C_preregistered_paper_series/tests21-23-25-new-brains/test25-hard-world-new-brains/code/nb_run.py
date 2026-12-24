"""Confirmatory run for the new-brains replication of this building-world test.
usage: python nb_run.py   -> ../data/raw_trials.csv"""
import csv, json, time, sys
import numpy as np
from multiprocessing import Pool
import nb_brains as NB, nb_runner as R, t26_brains as TB
from world_cfg import CFG

TEST = CFG["test"]
WORKERS = 8
if TEST == "t21":
    CONDS = ["FULL", "NO_SELF", "NO_PREDICT", "NO_FEEL", "NO_DAMAGE_SENSE", "NO_REPLAY", "NO_REPAIR",
             "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE", "NO_BODY_SENSE", "FULL_NOBUILD"]
    SEEDS = list(range(51101, 51341)); REPS = [None]
    WORLDS = [None]
elif TEST == "t22":
    CONDS = ["FULL", "NO_PREDICT", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "FULL_NOBUILD", "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE"]
    SEEDS = list(range(52101, 52341)); REPS = [None]
    WORLDS = [None]
elif TEST == "t23":
    CONDS = ["FULL", "NO_PREDICT", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "FULL_NOBUILD", "NO_AMBITION", "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE"]
    SEEDS = list(range(53101, 53341)); REPS = [None]
    WORLDS = [None]
elif TEST == "t25":
    CONDS = ["FULL", "NO_SELF"]
    SEEDS = list(range(55101, 55251)); REPS = [1, 2, 3]
    WORLDS = ["easy", "hard", "hard_severe", "hard_nobody", "hard_nolag", "hard_noseason"]


def pillars(cond):
    return TB.pillars_for("FULL" if cond in ("FULL_NOBUILD", "NO_AMBITION", "NO_BODY_SENSE") else cond)


def one(job):
    b, world, cond, k, seed = job
    p = np.load(f"../models/{b}_{k}.npy")
    kw = dict(build=(cond != "FULL_NOBUILD"))
    if cond == "NO_AMBITION":
        kw["ambition"] = False
    if world is not None:
        kw["hard_world"] = world
    r = R.run_trial(b, p, pillars(cond), seed, sense_temp=(cond != "NO_BODY_SENSE"), **kw)
    r.update(brain=b, world=world or "building", cond=cond, individual=k, seed=seed)
    return r


if __name__ == "__main__":
    t0 = time.time()
    J = []
    for b in "AB":
        for world in WORLDS:
            for cond in CONDS:
                for i, s in enumerate(SEEDS):
                    for rep in REPS:
                        k = rep if rep is not None else 1 + i % 3
                        J.append((b, world, cond, k, s))
    with Pool(WORKERS) as pool:
        out = pool.map(one, J, chunksize=8)
    keys = ["brain", "world", "cond", "individual", "seed"] + [k for k in out[0] if k not in ("brain", "world", "cond", "individual", "seed")]
    with open("../data/raw_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(out)
    json.dump(dict(test=TEST, seeds=[SEEDS[0], SEEDS[-1]], individuals="seed index i -> individual 1 + i % 3" if REPS == [None]
                   else "each seed run once by each of the 3 individuals", conditions=CONDS, worlds=WORLDS,
                   training_seeds_A="5,000,000 + %d + run*100,000 + gen*100 + k (champion pick +90,000)" % CFG["testoff"],
                   training_seeds_B="6,000,000 + %d + chain*10,000 + i" % CFG["testoff"],
                   pilot_seeds=CFG["pilot"]), open("../data/seeds.json", "w"), indent=1)
    print(len(out), "trials", round(time.time() - t0), "s")
