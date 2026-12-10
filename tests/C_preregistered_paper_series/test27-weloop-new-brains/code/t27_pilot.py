"""PILOT (exploratory): seeds 27901-27940 only. Train one A and one B (pilot ids 900), check SOLO / TWO_WAY pair survival."""
import sys, json, time, numpy as np
from multiprocessing import Pool
import t27_weloop as W, t27_train as T
SEEDS = list(range(27901, 27941))
def ev(a):
    brain, p, c, s = a; return W.run_pair(brain, p, c, s, "survivable")
if __name__ == "__main__":
    t = time.time(); out = {}
    with Pool(6) as pool:
        (wB, info), = pool.map(T.pretrain_B, [(900, 300)])
        print("B", info, flush=True); np.save("../pilot/pilotB.npy", wB)
        g, infoA = T.evolve(900, pool=pool, log=True); np.save("../pilot/pilotA.npy", g)
        for brain, p in (("A", g), ("B", wB)):
            for c in ("SOLO", "TWO_WAY"):
                rs = pool.map(ev, [(brain, p, c, s) for s in SEEDS])
                out[f"{brain}_{c}"] = dict(pair=sum(r["pair_survived"] for r in rs),
                                          indiv=sum(r["A_survived"] + r["B_survived"] for r in rs),
                                          gives=sum(r["A_gives"] + r["B_gives"] for r in rs), n=len(rs))
                print(brain, c, out[f"{brain}_{c}"], flush=True)
    out["secs"] = time.time() - t
    json.dump(out, open("../pilot/pilot.json", "w"), indent=1)
