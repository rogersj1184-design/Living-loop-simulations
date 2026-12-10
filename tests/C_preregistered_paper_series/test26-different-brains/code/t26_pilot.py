"""PILOT (not confirmatory): does each new brain survive reasonably with all pillars? Seeds 26001-26040 only."""
import sys, json, time, numpy as np
from multiprocessing import Pool
import t26_brains as B, t26_train as T
PILOT_SEEDS = list(range(26001, 26041))
FULLP = B.pillars_for("FULL")

def evalA(args):
    g, cond, s = args
    r, c = B.run_trial("A", g, B.pillars_for(cond), s); return int(bool(r["survived_life"])), r["life_steps"]
def evalB(args):
    w, cond, s = args
    r, c = B.run_trial("B", w, B.pillars_for(cond), s); return int(bool(r["survived_life"])), r["life_steps"]

if __name__ == "__main__":
    which = sys.argv[1]; gens = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    t = time.time(); out = {}
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 6) as pool:
        if which == "A":
            g, info = T.evolve(900, FULLP, gens=gens, pool=pool, log=True)
            np.save("../pilot/pilotA_genome.npy", g)
            for cond in ["FULL", "OPEN", "NO_ENERGY_SENSE", "NO_MEMORY"]:
                res = pool.map(evalA, [(g, cond, s) for s in PILOT_SEEDS])
                out[cond] = [sum(r[0] for r in res), len(res), float(np.mean([r[1] for r in res]))]
                print(cond, out[cond], flush=True)
        else:
            n = int(sys.argv[3]) if len(sys.argv) > 3 else 300
            res = pool.map(T.pretrain_B, [(900 + i, FULLP, n) for i in range(2)])
            for i, (w, info) in enumerate(res):
                np.save(f"../pilot/pilotB_w{i}.npy", w); print(info)
                for cond in ["FULL", "OPEN", "NO_ENERGY_SENSE", "NO_MEMORY"]:
                    r2 = pool.map(evalB, [(w, cond, s) for s in PILOT_SEEDS])
                    out[f"{i}_{cond}"] = [sum(r[0] for r in r2), len(r2), float(np.mean([r[1] for r in r2]))]
                    print(i, cond, out[f"{i}_{cond}"], flush=True)
    out["secs"] = time.time() - t
    json.dump(out, open(f"../pilot/pilot_{which}.json", "w"), indent=1); print(out)
