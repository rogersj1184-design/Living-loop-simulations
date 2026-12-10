"""Training in the PAIRED world with all channels available (TWO_WAY, live sense, self-model on), changing world."""
import numpy as np
import t26_brains as NB
import t27_weloop as W
LIFE_TOTAL = 180 + 800


def fit_A(args):
    g, seed = args
    r = W.run_pair("A", g, "TWO_WAY", seed, "survivable")
    return np.mean([r[f"{t}_steps"] / LIFE_TOTAL + r[f"{t}_survived"] for t in "AB"])


def evolve(run_id, gens=40, pop=32, K=3, elite=8, sigma=0.08, pool=None, log=False):
    """Same GA as Test 26; fitness = mean over the two pair members (both carry the genome)."""
    rng = np.random.default_rng(7_000_000 + run_id)
    P = rng.normal(0, 0.1, (pop, NB.GENOME_LEN))
    hist = []
    for gen in range(gens):
        seeds = [7_000_000 + run_id * 100_000 + gen * 100 + k for k in range(K)]
        f = np.array(pool.map(fit_A, [(P[i], s) for i in range(pop) for s in seeds], chunksize=2)).reshape(pop, K).mean(1)
        order = np.argsort(-f)
        hist.append(dict(gen=gen, best=float(f[order[0]]), mean=float(f.mean())))
        if log: print(run_id, gen, round(f[order[0]], 3), round(f.mean(), 3), flush=True)
        parents = P[order[:elite * 2]]
        newP = [P[i].copy() for i in order[:elite]]
        while len(newP) < pop:
            a, b = parents[rng.integers(len(parents))], parents[rng.integers(len(parents))]
            newP.append(np.where(rng.random(NB.GENOME_LEN) < 0.5, a, b) + rng.normal(0, sigma, NB.GENOME_LEN))
        P = np.array(newP)
    seeds = [7_000_000 + run_id * 100_000 + 90_000 + k for k in range(12)]
    cand = P[:elite]
    f = np.array(pool.map(fit_A, [(cand[i], s) for i in range(elite) for s in seeds], chunksize=2)).reshape(elite, 12).mean(1)
    best = int(np.argmax(f))
    return cand[best], dict(history=hist, champion_fitness=float(f[best]))


def pretrain_B(args):
    """Species learning in pairs: both members start each life from the shared weights w and learn online;
    after the life w = average of the two learned weight sets. 300 pair-lives, step size 0.02 then 0.01."""
    chain, n_lives = args
    w = np.zeros((4, NB.NF)); surv = []
    for i in range(n_lives):
        alpha = 0.02 if i < int(n_lives * 0.7) else 0.01
        r, A, B = W.run_pair("B", w, "TWO_WAY", 8_000_000 + chain * 10_000 + i, "survivable", alpha=alpha,
                             return_creatures=True)
        w = (A.w + B.w) / 2
        surv.append((r["A_survived"] + r["B_survived"]) / 2)
    return w, dict(train_indiv_survival_last100=float(np.mean(surv[-100:])), n_lives=n_lives)
