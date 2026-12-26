"""Runner for Living Loop Test 37 Pilot (PILOT / EXPLORATORY).
Predictive Foresight / Internal Low-Energy Warning ("Stomach Growl")
on the exact locked Test 36 Multi-Village Central Bounty World.
"""
import csv, hashlib, json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t33_base as B
import t36_world as P36
import t37_world as P37


def write_csv(path, rows):
    if not rows:
        return
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(rows)


def _job(args):
    arm, seed, gens, per_seed_dir = args
    b1 = np.load(os.path.join(HERE, "B_1.npy"))
    B.set_params(P36.pad_b1_params(b1))
    B.P4 = True
    B.BRAIN_TWO_PARENT = True
    t0 = time.time()
    w = P37.T37World(seed, arm, gens=gens)
    recs = w.run()
    dt = time.time() - t0
    os.makedirs(per_seed_dir, exist_ok=True)
    write_csv(os.path.join(per_seed_dir, f"gen_{arm}_s{seed}.csv"), recs)
    write_csv(os.path.join(per_seed_dir, f"creatures_{arm}_s{seed}.csv"), w.lineage)
    print(f"[done] arm={arm} seed={seed} gens={gens} wall={dt:.1f}s", flush=True)
    return recs, w.lineage, dt


if __name__ == "__main__":
    outdir, gens = sys.argv[1], int(sys.argv[2])
    seeds = [int(x) for x in sys.argv[3:]]
    os.makedirs(outdir, exist_ok=True)
    per_seed_dir = os.path.join(outdir, "per_seed")
    tasks = [(arm, s, gens, per_seed_dir) for arm in P37.ARMS for s in seeds]
    t0 = time.time()
    with Pool(min(len(tasks), 8)) as pool:
        res = pool.map(_job, tasks)
    wall = time.time() - t0
    write_csv(os.path.join(outdir, "pilot_generations.csv"), [r for x in res for r in x[0]])
    write_csv(os.path.join(outdir, "pilot_creatures.csv"), [r for x in res for r in x[1]])
    params = {k: getattr(P37, k) for k in (
        "DRAIN_INIT", "DRAIN_EMA_ALPHA", "DRAIN_FLOOR",
        "WARN_BAT_MAX", "WARN_BAT_MIN", "WARN_TTE",
        "H_ROLL", "GAMMA_ROLL", "K_ROLL", "ROLL_MAX_DIST", "ROLL_MIN_MATCH",
        "FORESIGHT_GAIN", "FORESIGHT_CLIP",
    )}
    params.update({k: getattr(P36, k) for k in (
        "N_VILLAGES", "PER_VILLAGE", "CENTER", "VILLAGE_RING_R", "VILLAGE_CENTERS",
        "VILLAGE_RADIUS", "BOUNTY_RADIUS", "HOME_FOOD_PER_VILLAGE", "BOUNTY_FOOD", "WILD_FOOD",
        "CREATURE_SIGHT", "SOCIAL_RANGE", "WINDOW", "SEQ_LEN", "K_RECALL",
        "GAIN_SOCIAL", "GAIN_FORAGE", "BIAS_CLIP", "SEQ_BONUS_SOCIAL", "SEQ_BONUS_FORAGE",
        "MIN_MATCH", "RECENT_STRUCK", "BUF_CAP", "MATCH_MAX_DIST", "NF_OTHER", "NF_CTX",
        "FOOD_CHARGES", "FOOD_COOLDOWN", "CONTACT_DMG", "CONTACT_COST",
    )})
    params.update({k: getattr(B, k) for k in (
        "CURIO_K", "GEN_STEPS", "GROUP", "WIND_DRAIN",
        "N_ROCK", "N_STICK", "N_FOOD", "N_NUT_P3", "N_HEAT", "N_COLD", "N_SLOPE",
        "LEAN_FOOD_TILES", "SIZE",
    )})
    params.update(
        seeds=seeds, gens=gens, arms=list(P37.ARMS), wall_seconds=round(wall, 1),
        label="PILOT / EXPLORATORY (pre-registered)",
        raiders=False,
        t36_world_sha256=hashlib.sha256(open(os.path.join(HERE, "t36_world.py"), "rb").read()).hexdigest(),
        t37_world_sha256=hashlib.sha256(open(os.path.join(HERE, "t37_world.py"), "rb").read()).hexdigest(),
    )
    with open(os.path.join(outdir, "pilot_params.json"), "w") as f:
        json.dump(params, f, indent=1, default=str)
    print(f"ALL DONE: {len(tasks)} pilot lineages x {gens} generations in {wall:.1f}s wall", flush=True)
