"""Training / evolution of the new brains (all pillars on = primary; one pillar absent = secondary)."""
import sys, json, time
import numpy as np
from multiprocessing import Pool
import t26_brains as B

LIFE_TOTAL = 180 + 800


def fit_A(args):
    g, pillars, seed = args
    r, c = B.run_trial("A", g, pillars, seed)
    return c.steps / LIFE_TOTAL + 1.0 * bool(r["survived_life"])


def evolve(run_id, pillars, gens=40, pop=32, K=3, elite=8, sigma=0.08, pool=None, log=None):
    """Truncation-selection GA with elitism; common random worlds within a generation."""
    rng = np.random.default_rng(4_000_000 + run_id)
    P = rng.normal(0, 0.1, (pop, B.GENOME_LEN))
    hist = []
    for gen in range(gens):
        seeds = [4_000_000 + run_id * 100_000 + gen * 100 + k for k in range(K)]
        jobs = [(P[i], pillars, s) for i in range(pop) for s in seeds]
        f = np.array(pool.map(fit_A, jobs, chunksize=4)).reshape(pop, K).mean(1)
        order = np.argsort(-f)
        hist.append(dict(gen=gen, best=float(f[order[0]]), mean=float(f.mean()),
                         surv_best=None))
        if log: print(run_id, gen, round(f[order[0]], 3), round(f.mean(), 3), flush=True)
        parents = P[order[:elite * 2]]
        newP = [P[i].copy() for i in order[:elite]]
        while len(newP) < pop:
            a, b = parents[rng.integers(len(parents))], parents[rng.integers(len(parents))]
            mask = rng.random(B.GENOME_LEN) < 0.5
            child = np.where(mask, a, b) + rng.normal(0, sigma, B.GENOME_LEN)
            newP.append(child)
        P = np.array(newP)
    # pick champion among final top 8 on 12 fresh training worlds
    seeds = [4_000_000 + run_id * 100_000 + 90_000 + k for k in range(12)]
    cand = P[:elite]
    jobs = [(cand[i], pillars, s) for i in range(elite) for s in seeds]
    f = np.array(pool.map(fit_A, jobs, chunksize=4)).reshape(elite, 12).mean(1)
    best = int(np.argmax(f))
    return cand[best], dict(history=hist, champion_fitness=float(f[best]))


def pretrain_B(args):
    """Species learning: one weight vector carried across n training lives (each womb+life)."""
    chain, pillars, n_lives = args
    w = np.zeros((4, B.NF))
    surv = []
    for i in range(n_lives):
        seed = 3_000_000 + chain * 10_000 + i
        alpha = 0.02 if i < int(n_lives * 0.7) else 0.01   # simple step-size decay
        if pillars["loop"]:
            r, c = B.run_trial("B", w, pillars, seed, alpha=alpha)
            w = c.w
        else:  # loop open within life: log the life, learn from it afterwards (between lives)
            cls_kw = dict(alpha=alpha, learn_now=False)
            r, c = B.run_trial("B", w, pillars, seed, **cls_kw)
            for item in c.offline:
                c._td(*item, lr=alpha)
            w = c.w
        surv.append(int(bool(r["survived_life"])))
    return w, dict(train_survival_last100=float(np.mean(surv[-100:])), n_lives=n_lives)
