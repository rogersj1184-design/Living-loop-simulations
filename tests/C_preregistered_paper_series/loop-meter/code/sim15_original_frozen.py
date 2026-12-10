#!/usr/bin/env python3
"""Test 15 - does 'alive' behaviour switch on sharply when the self-correcting loop closes?
K homeostatic variables per creature, setpoint 0, death if any |x|>1. Drift (environment) pushes each variable away; a feedback loop
senses error and corrects it. Closure dial c in [0,1] is varied separately along four axes. Open-loop controls are matched for action
complexity. Vectorised numpy: one cell = M creatures x K variables x T ticks."""
import json, time
from pathlib import Path
import numpy as np

K = 20; T = 400; M = 500; SIGMA = 0.02; UMAX = 0.15; XD = 1.0
G0 = 0.5; GMAX = 1.0; TAUMAX = 30; PERT_T = 200; PERT_AMP = 0.35; REC_T = 260; REC_BAND = 0.5
HARSH = {"mild": 0.03, "medium": 0.06, "harsh": 0.10}
ROOT = Path(__file__).resolve().parent.parent


def world(seed, d):
    r = np.random.default_rng([seed, 1])
    dk = d * np.exp(r.normal(0, 0.25, (M, K))) * r.choice([-1.0, 1.0], (M, K))      # per-creature, per-variable drift (signed)
    ph = r.uniform(0, 2 * np.pi, (M, K)); x0 = r.normal(0, 0.1, (M, K)); pert = PERT_AMP * r.choice([-1.0, 1.0], (M, K))
    noise = r.normal(0, SIGMA, (T, M, K)).astype(np.float32); fire_u = r.random((T, M, K)).astype(np.float32)
    return dict(dk=dk, ph=ph, x0=x0, pert=pert, noise=noise, fire=fire_u, d=d)


def drift_t(W, t): return W["dk"] * (1 + 0.5 * np.sin(2 * np.pi * t / 200 + W["ph"]))


def simulate(W, g=0.0, p=1.0, tau=0, ncov=K, mode="loop", replay=None, rms=None, record=False):
    x = W["x0"].copy(); dead = np.zeros(M, bool); dtime = np.full(M, float(T)); err = np.zeros(M)
    hist = [x.copy()] * (tau + 1); cov = np.zeros(K, bool); cov[:ncov] = True; acts = np.zeros((T, M, K), np.float32) if record else None
    xs_rec = None
    for t in range(T):
        if mode == "loop":
            sensed = hist[-(tau + 1)]; u = np.where((W["fire"][t] < p) & cov[None, :], -g * sensed, 0.0)
        elif mode == "yoked": u = replay[t]
        elif mode == "random": u = np.random.default_rng([int(W["d"] * 1e4), t]).normal(0, rms, (M, K))
        elif mode == "ff_mean": u = np.sign(W["dk"]) * W["d"] * (1 + 0.5 * np.sin(2 * np.pi * t / 200 + 0.0)) * 0.0 + np.sign(W["dk"]) * W["d"]   # knows sign and population-mean magnitude only
        elif mode == "ff_exact": u = drift_t(W, t)                                  # knows its own exact deterministic drift (not noise or the perturbation)
        else: u = 0.0
        u = np.clip(u, -UMAX, UMAX)
        if record: acts[t] = u
        x = x - drift_t(W, t) + W["noise"][t] + u
        if t == PERT_T: x = x + W["pert"]
        newdead = (~dead) & (np.abs(x).max(1) > XD); dtime[newdead] = t; dead |= newdead
        x = np.where(dead[:, None], np.clip(x, -XD, XD), x)
        err += np.where(dead, 1.0, np.sqrt((x ** 2).mean(1)))
        hist.append(x.copy()); hist = hist[-(TAUMAX + 2):]
        if t == PERT_T - 1: alive200 = ~dead.copy()
        if t == REC_T: rec = (~dead) & (np.abs(x).max(1) < REC_BAND)
    alive = ~dead; E = err / T
    L = (alive.astype(float) + rec.astype(float) + (1 - np.minimum(1.0, E / 0.5))) / 3.0
    out = dict(alive=alive.astype(float), surv=dtime / T, err=E, rec=rec.astype(float), live=L)
    return (out, acts) if record else out


def curve(axis, levels, W):
    res = []
    for c in levels:
        if axis == "gain": r = simulate(W, g=GMAX * c, p=1.0, tau=0, ncov=K)
        elif axis == "reliability": r = simulate(W, g=G0, p=c, tau=0, ncov=K)
        elif axis == "delay": r = simulate(W, g=G0, p=1.0, tau=int(round(TAUMAX * (1 - c))), ncov=K)
        elif axis == "coverage": r = simulate(W, g=G0, p=1.0, tau=0, ncov=int(round(K * c)))
        res.append(r)
    return {k: np.stack([r[k] for r in res]) for k in res[0]}      # [levels, M]


def levels_for(axis):
    if axis == "delay": return np.array([1 - j / TAUMAX for j in range(TAUMAX, -1, -1)])   # tau = 30..0, c = 0..1
    if axis == "coverage": return np.linspace(0, 1, K + 1)
    return np.linspace(0, 1, 41)


if __name__ == "__main__":
    t0 = time.time(); out = {}; SEED = 15001
    for hn, d in HARSH.items():
        W = world(SEED, d)
        for axis in ("gain", "reliability", "delay", "coverage"):
            cu = curve(axis, levels_for(axis), W)
            for k, v in cu.items(): out[f"{hn}/{axis}/{k}"] = v.astype(np.float32)
            out[f"{hn}/{axis}/levels"] = levels_for(axis)
        # controls
        ref, acts = simulate(W, g=G0, p=1.0, tau=0, ncov=K, record=True)
        W2 = world(SEED + 1, d)                                                       # yoked: actions recorded from another creature set in an independent environment
        _, acts2 = simulate(W2, g=G0, p=1.0, tau=0, ncov=K, record=True)
        rms = float(np.sqrt((acts2 ** 2).mean()))
        for nm, kw in (("closed_ref", dict(g=G0, p=1.0)), ("open_none", dict(mode="none")), ("yoked", dict(mode="yoked", replay=acts2)), ("random", dict(mode="random", rms=rms)),
                       ("ff_mean", dict(mode="ff_mean")), ("ff_exact", dict(mode="ff_exact"))):
            r = simulate(W, **kw)
            for k, v in r.items(): out[f"{hn}/ctrl_{nm}/{k}"] = v.astype(np.float32)
        out[f"{hn}/ctrl_action_rms"] = np.array([rms, float(np.sqrt((acts ** 2).mean()))])
        print(hn, f"{time.time()-t0:.0f}s", flush=True)
    np.savez_compressed(ROOT / "raw15.npz", **out); print(f"done {time.time()-t0:.0f}s")
