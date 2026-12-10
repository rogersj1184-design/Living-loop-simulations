#!/usr/bin/env python3
"""Loop meter: generalised Test 15 simulator (Dec 1-2, 2026 loop-threshold test; frozen original in sim15_original_frozen.py).
Same world and dynamics; the four loop settings (gain g, firing reliability p, delay tau, coverage ncov) can be combined,
and the run records each creature's state X and actions u so the loop can be measured from behaviour."""
import numpy as np

K = 20; T = 400; SIGMA = 0.02; UMAX = 0.15; XD = 1.0
G0 = 0.5; GMAX = 1.0; TAUMAX = 30; PERT_T = 200; PERT_AMP = 0.35; REC_T = 260; REC_BAND = 0.5


def world(seed, d, M):
    r = np.random.default_rng([seed, 1])
    dk = d * np.exp(r.normal(0, 0.25, (M, K))) * r.choice([-1.0, 1.0], (M, K))
    ph = r.uniform(0, 2 * np.pi, (M, K)); x0 = r.normal(0, 0.1, (M, K)); pert = PERT_AMP * r.choice([-1.0, 1.0], (M, K))
    noise = r.normal(0, SIGMA, (T, M, K)).astype(np.float32); fire_u = r.random((T, M, K)).astype(np.float32)
    return dict(dk=dk, ph=ph, x0=x0, pert=pert, noise=noise, fire=fire_u, d=d, M=M)


def drift_t(W, t): return W["dk"] * (1 + 0.5 * np.sin(2 * np.pi * t / 200 + W["ph"]))


def simulate(W, g=0.0, p=1.0, tau=0, ncov=K, mode="loop", replay=None, rms=None, xd=XD):
    """Identical update rule to sim15.simulate; always records X (state at end of each tick) and u (action at each tick)."""
    M = W["M"]
    x = W["x0"].copy(); dead = np.zeros(M, bool); dtime = np.full(M, float(T))
    hist = [x.copy()] * (tau + 1); cov = np.zeros(K, bool); cov[:ncov] = True
    X = np.zeros((T, M, K), np.float32); U = np.zeros((T, M, K), np.float32)
    for t in range(T):
        if mode == "loop":
            sensed = hist[-(tau + 1)]; u = np.where((W["fire"][t] < p) & cov[None, :], -g * sensed, 0.0)
        elif mode == "yoked": u = replay[t]
        elif mode == "random": u = np.random.default_rng([int(W["d"] * 1e4), t]).normal(0, rms, (M, K))
        else: u = np.zeros((M, K))
        u = np.clip(u, -UMAX, UMAX); U[t] = u
        x = x - drift_t(W, t) + W["noise"][t] + u
        if t == PERT_T: x = x + W["pert"]
        newdead = (~dead) & (np.abs(x).max(1) > xd); dtime[newdead] = t; dead |= newdead
        x = np.where(dead[:, None], np.clip(x, -xd, xd), x)
        X[t] = x
        hist.append(x.copy()); hist = hist[-(TAUMAX + 2):]
    return dict(alive=(~dead).astype(float), surv=dtime / T, dtime=dtime), X, U


def probe_world(seed, M):
    """Benign test chamber for measuring the loop: no drift, same noise level, one poke at tick 200; nobody can die (xd huge).
    Its own random numbers (seed offset), so the measurement never sees the real world's draws."""
    return world(seed + 100000, 0.0, M)
