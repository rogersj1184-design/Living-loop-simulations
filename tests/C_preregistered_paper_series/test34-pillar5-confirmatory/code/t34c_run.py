"""Test 34 Pillar 5 v2 CONFIRMATORY runner.
Identical to the Pilot 3 runner except: output file names (confirmatory_*) and the label.
World/brain/Pillar 5 code (t34p3_world.py etc.) is byte-for-byte identical to Pilot 3."""
import os, sys, csv, json, time, hashlib
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t33_base as B
import t34_world as T
import t34p3_world as P


def _job(a):
    arm, seed, gens = a
    b1 = np.load(os.path.join(HERE, "B_1.npy"))
    B.set_params(P.pad_b1_params(b1))
    B.P4 = True
    B.BRAIN_TWO_PARENT = True
    t0 = time.time()
    w = P.P3World(seed, arm, gens=gens)
    recs = w.run()
    return recs, w.lineage, time.time() - t0


def write(path, rows):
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
    write(f"{outdir}/confirmatory_generations.csv", [r for x in res for r in x[0]])
    write(f"{outdir}/confirmatory_creatures.csv", [r for x in res for r in x[1]])
    params = {k: getattr(T, k) for k in dir(T) if k.isupper()}
    params.update({k: getattr(P, k) for k in (
        "CREATURE_SIGHT", "THREAT_RANGE", "WINDOW", "SEQ_LEN", "K_RECALL", "GAIN_THREAT", "GAIN_FORAGE", "BIAS_CLIP", "SEQ_BONUS_THREAT", "SEQ_BONUS_FORAGE", "MIN_MATCH",
        "RECENT_STRUCK", "BUF_CAP", "MATCH_MAX_DIST", "NF_PRED", "NF_CTX"
    )})
    params.update({k: getattr(B, k) for k in ("CURIO_K", "GEN_STEPS", "GROUP", "WIND_DRAIN", "N_ROCK", "N_STICK", "N_FOOD")})
    params.update(
        seeds=seeds, gens=gens, arms=list(P.ARMS), wall_seconds=round(wall, 1),
        label="CONFIRMATORY (pre-registered)",
        base_t34_world_sha256=hashlib.sha256(open(os.path.join(HERE, "t34_world.py"), "rb").read()).hexdigest(),
    )
    json.dump(params, open(f"{outdir}/confirmatory_params.json", "w"), indent=1, default=str)
    print(len(tasks), "confirmatory lineages x", gens, "generations in", round(wall, 1), "s wall")
