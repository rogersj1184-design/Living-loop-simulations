"""Training of the new brains in this building world (same GA / TD procedure as Tests 26-27).
usage: python nb_train.py <pilot|confirm>
Brain A: 3 independent GA runs (ids 1-3), 40 generations, pop 32, 3 worlds per genome, elitism 8, sd 0.08;
         champion = best of final top 8 on 12 extra training worlds. Fitness = life_steps / LIFE + survived.
Brain B: 3 independent learners (chains 1-3), 300 training lives, step 0.02 then 0.01 for the last 30%.
Training seeds: A 5,000,000 + TESTOFF + run*100,000 + gen*100 + k ; B 6,000,000 + TESTOFF + chain*10,000 + i.
Pilot individuals use run/chain id 900."""
import sys, json, time
import numpy as np
from multiprocessing import Pool
import nb_brains as NB, nb_runner as R, t26_brains as TB
from world_cfg import CFG

TESTOFF = CFG["testoff"]
FULL = TB.pillars_for("FULL")
WORKERS = 8


def train_world_kw(kind="A"):
    # Test 25 port: Brain A is evolved in the hard world. Brain B trained in the hard world never learned to eat
    # (pilot: 0/100 survival in its last 100 training lives, 0/40 on pilot seeds), so Brain B is trained in the
    # easy world (= Test 24 world, no hardships) and then tested in every world. Decided on pilot FULL survival only.
    if not CFG.get("hard"):
        return {}
    return dict(hard_world="hard" if kind == "A" else "easy")


def run_keep(kind, params, seed, **kw):
    """Run one life and return (result, creature) so learned weights can be read."""
    holder = {}
    cls = NB.make_cls(kind, params, FULL, **kw)

    class _K(cls):
        def __init__(self, d, rng):
            super().__init__(d, rng); holder["c"] = self
    orig = NB.make_cls
    NB.make_cls = lambda *a, **k: _K
    try:
        r = R.run_trial(kind, params, FULL, seed, **train_world_kw(kind))
    finally:
        NB.make_cls = orig
    return r, holder["c"]


def fit_A(args):
    g, seed = args
    r = R.run_trial("A", g, FULL, seed, **train_world_kw("A"))
    return r["life_steps"] / NB.LIFE + 1.0 * r["survived"]


def evolve(run_id, gens=40, pop=32, K=3, elite=8, sigma=0.08, pool=None, log=None):
    rng = np.random.default_rng(5_000_000 + TESTOFF + run_id)
    P = rng.normal(0, 0.1, (pop, NB.GENOME_LEN))
    hist = []
    for gen in range(gens):
        seeds = [5_000_000 + TESTOFF + run_id * 100_000 + gen * 100 + k for k in range(K)]
        f = np.array(pool.map(fit_A, [(P[i], s) for i in range(pop) for s in seeds], chunksize=4)).reshape(pop, K).mean(1)
        order = np.argsort(-f)
        hist.append(dict(gen=gen, best=float(f[order[0]]), mean=float(f.mean())))
        if log: print("A", run_id, gen, round(f[order[0]], 3), round(f.mean(), 3), flush=True)
        parents = P[order[:elite * 2]]
        newP = [P[i].copy() for i in order[:elite]]
        while len(newP) < pop:
            a, b = parents[rng.integers(len(parents))], parents[rng.integers(len(parents))]
            mask = rng.random(NB.GENOME_LEN) < 0.5
            newP.append(np.where(mask, a, b) + rng.normal(0, sigma, NB.GENOME_LEN))
        P = np.array(newP)
    seeds = [5_000_000 + TESTOFF + run_id * 100_000 + 90_000 + k for k in range(12)]
    cand = P[:elite]
    f = np.array(pool.map(fit_A, [(cand[i], s) for i in range(elite) for s in seeds], chunksize=4)).reshape(elite, 12).mean(1)
    best = int(np.argmax(f))
    return cand[best], dict(history=hist, champion_fitness=float(f[best]))


def pretrain_B(chain, n_lives=300):
    w = np.zeros((NB.N_CLS, NB.NF))
    surv = []
    for i in range(n_lives):
        seed = 6_000_000 + TESTOFF + chain * 10_000 + i
        alpha = 0.02 if i < int(n_lives * 0.7) else 0.01
        r, c = run_keep("B", w, seed, alpha=alpha)
        w = c.w
        surv.append(r["survived"])
    return w, dict(train_survival_last100=float(np.mean(surv[-100:])), n_lives=n_lives)


if __name__ == "__main__":
    mode = sys.argv[1]
    out = "../pilot" if mode == "pilot" else "../models"
    ids = [900] if mode == "pilot" else [1, 2, 3]
    t0 = time.time(); log = {}
    with Pool(WORKERS) as pool:
        resB = pool.map(pretrain_B, ids)
        for chain, (w, info) in zip(ids, resB):
            np.save(f"{out}/" + ("pilotB.npy" if mode == "pilot" else f"B_{chain}.npy"), w)
            log[f"B_{chain}"] = info; print("B", chain, info, flush=True)
        for rid in ids:
            t = time.time()
            g, info = evolve(rid, pool=pool, log=True)
            np.save(f"{out}/" + ("pilotA.npy" if mode == "pilot" else f"A_{rid}.npy"), g)
            info["secs"] = time.time() - t; log[f"A_{rid}"] = info
            print("A", rid, info["champion_fitness"], round(info["secs"]), flush=True)
    json.dump(log, open(f"{out}/training_log{'_pilot' if mode == 'pilot' else ''}.json", "w"), indent=1)
    print("train secs", round(time.time() - t0))
