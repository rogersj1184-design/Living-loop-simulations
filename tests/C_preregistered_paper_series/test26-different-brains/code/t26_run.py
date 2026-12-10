"""Test 26 confirmatory run. Stage 'train': evolve/pretrain all brains (primary + secondary).
Stage 'test': run all trials on the confirmatory seeds. Writes ../models and ../data."""
import sys, json, time, csv
import numpy as np
from multiprocessing import Pool
import t26_brains as B, t26_train as T
import living_loop_t17 as L, living_loop_v2 as L2, baselines as BL

SEEDS = list(range(26101, 26341))           # 240 fresh confirmatory seeds (pilot used 26001-26040)
PRIMARY_RUNS = [1, 2, 3]                     # independent evolution runs / training chains, all pillars on
SECONDARY = {cond: 10 + i for i, cond in enumerate(c for c in B.COND if c != "FULL")}  # one per absent pillar
N_LIVES_B = 300
WORKERS = 6


def train_all():
    out = {}
    with Pool(WORKERS) as pool:
        # Brain B chains are sequential inside, so run them as parallel jobs
        jobsB = [(f"B_primary_{r}", r, B.pillars_for("FULL")) for r in PRIMARY_RUNS] + \
                [(f"B_secondary_{c}", rid, B.pillars_for(c)) for c, rid in SECONDARY.items()]
        resB = pool.map(T.pretrain_B, [(rid, p, N_LIVES_B) for _, rid, p in jobsB], chunksize=1)
        for (name, _, _), (w, info) in zip(jobsB, resB):
            np.save(f"../models/{name}.npy", w); out[name] = info; print(name, info, flush=True)
        jobsA = [(f"A_primary_{r}", r, B.pillars_for("FULL")) for r in PRIMARY_RUNS] + \
                [(f"A_secondary_{c}", rid, B.pillars_for(c)) for c, rid in SECONDARY.items()]
        for name, rid, p in jobsA:
            t = time.time()
            g, info = T.evolve(rid, p, pool=pool)
            np.save(f"../models/{name}.npy", g); info["secs"] = time.time() - t
            out[name] = info; print(name, info["champion_fitness"], round(info["secs"]), flush=True)
    json.dump(out, open("../models/training_log.json", "w"), indent=1)


def one(job):
    brain, group, cond, model, seed = job
    if brain == "REACTIVE":
        d = L2.Dials("REACTIVE", 0.5, 0.5, 0.5, feelings=False, closed_loop=False, use_self_model=False)
        r = L2.run_one(d, seed, "survivable", agent_cls=BL.Reactive)
        steps = None
    else:
        params = np.load(f"../models/{model}.npy")
        r, c = B.run_trial(brain, params, B.pillars_for(cond), seed)
    return dict(brain=brain, group=group, cond=cond, model=model, seed=seed,
                survived=int(bool(r["survived_life"])), life_steps=r["life_steps"], death=r["death"],
                eats=r["eats"], sleeps=r["sleeps"], unique_cells=r["unique_cells"],
                mean_battery=round(r["mean_battery"], 4))


def test_all():
    J = []
    for brain in ("A", "B"):
        for cond in B.COND:
            for i, s in enumerate(SEEDS):
                J.append((brain, "primary", cond, f"{brain}_primary_{PRIMARY_RUNS[i % 3]}", s))
        for cond in SECONDARY:
            for s in SEEDS:
                J.append((brain, "secondary", cond, f"{brain}_secondary_{cond}", s))
        # secondary reference: primary FULL is the comparison (trained with everything, nothing removed)
    J += [("REACTIVE", "baseline", "REACTIVE", "-", s) for s in SEEDS]
    with Pool(WORKERS) as pool:
        out = pool.map(one, J, chunksize=8)
    with open("../data/raw_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "trials")


if __name__ == "__main__":
    t = time.time()
    json.dump(dict(confirmatory_seeds=SEEDS, primary_runs=PRIMARY_RUNS, secondary_run_ids=SECONDARY,
                   training_seeds_B="3,000,000 + chain*10,000 + i (i < 300)",
                   training_seeds_A="4,000,000 + run*100,000 + gen*100 + k; champion pick 4,000,000 + run*100,000 + 90,000 + k",
                   pilot_seeds="26001-26040 (pilot only, never reused)"), open("../data/seeds.json", "w"), indent=1)
    if sys.argv[1] in ("train", "all"):
        train_all()
    if sys.argv[1] in ("test", "all"):
        test_all()
    print("secs", round(time.time() - t))
