"""Runner for Living Loop Confirmatory Test 36 (CONFIRMATORY).
Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag.
"""
import csv, hashlib, json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t33_base as B
import t36_world as P


def _job(args):
    arm, seed, gens = args
    b1 = np.load(os.path.join(HERE, "B_1.npy"))
    B.set_params(P.pad_b1_params(b1))
    B.P4 = True
    B.BRAIN_TWO_PARENT = True
    t0 = time.time()
    w = P.T36World(seed, arm, gens=gens)
    recs = w.run()
    return recs, w.lineage, time.time() - t0


def write_csv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    outdir, gens = sys.argv[1], int(sys.argv[2])
    seeds = [int(x) for x in sys.argv[3:]]
    os.makedirs(outdir, exist_ok=True)
    tasks = [(arm, s, gens) for arm in P.ARMS for s in seeds]
    t0 = time.time()
    with Pool(min(len(tasks), 8)) as pool:
        res = pool.map(_job, tasks)
    wall = time.time() - t0
    write_csv(f"{outdir}/confirmatory_generations.csv", [r for x in res for r in x[0]])
    write_csv(f"{outdir}/confirmatory_creatures.csv", [r for x in res for r in x[1]])
    params = {k: getattr(P, k) for k in (
        "N_VILLAGES", "PER_VILLAGE", "CENTER", "VILLAGE_RING_R", "VILLAGE_CENTERS",
        "VILLAGE_RADIUS", "BOUNTY_RADIUS", "HOME_FOOD_PER_VILLAGE", "BOUNTY_FOOD", "WILD_FOOD",
        "TAG_INIT_SD", "TAG_MUT_SD", "TAG_OUTSIDER_THRESH", "MATE_SCALE",
        "CREATURE_SIGHT", "SOCIAL_RANGE", "WINDOW", "SEQ_LEN", "K_RECALL",
        "GAIN_SOCIAL", "GAIN_FORAGE", "BIAS_CLIP", "SEQ_BONUS_SOCIAL", "SEQ_BONUS_FORAGE",
        "MIN_MATCH", "RECENT_STRUCK", "BUF_CAP", "MATCH_MAX_DIST", "NF_OTHER", "NF_CTX",
        "FOOD_CHARGES", "FOOD_COOLDOWN", "CONTACT_DMG", "CONTACT_COST", "EARLY_END", "LATE_START",
    )}
    params.update({k: getattr(B, k) for k in (
        "CURIO_K", "GEN_STEPS", "GROUP", "WIND_DRAIN",
        "N_ROCK", "N_STICK", "N_FOOD", "N_NUT_P3", "N_HEAT", "N_COLD", "N_SLOPE",
        "LEAN_FOOD_TILES", "SIZE",
    )})
    params.update(
        seeds=seeds, gens=gens, arms=list(P.ARMS), wall_seconds=round(wall, 1),
        label="CONFIRMATORY (pre-registered)",
        raiders=False,
        t36_world_sha256=hashlib.sha256(open(os.path.join(HERE, "t36_world.py"), "rb").read()).hexdigest(),
    )
    json.dump(params, open(f"{outdir}/confirmatory_params.json", "w"), indent=1, default=str)
    print(len(tasks), "confirmatory lineages x", gens, "generations in", round(wall, 1), "s wall")
