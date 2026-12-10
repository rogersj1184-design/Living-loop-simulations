#!/usr/bin/env python3
"""Behavioural loop measurements, per creature, from recorded state X and actions u only (never from the settings).
X, U come from a PROBE run: the same creature (same loop) in a benign test chamber where nobody dies, so the measurement cannot
depend on whether the creature later survives in its real world. Only the world-push estimate uses the real run (its first 20 ticks)."""
import numpy as np
from lm_sim import T, K, TAUMAX, UMAX, PERT_T

CORR_MIN = 0.5      # a variable counts as 'under the loop' if, on ticks where it acts, action tracks sensed state with corr >= 0.5
MIN_FIRE = 5        # ... and it acted on at least 5 ticks
LAGS = TAUMAX       # search lags 0..30 ticks


def gmax_of_tau(tau):
    """Largest gain at which x_{t+1} = x_t - g x_{t-tau} is stable (exact; checked numerically)."""
    return 2 * np.sin(np.pi / (2 * (2 * np.asarray(tau, float) + 1)))


def measure(X, U, x0, dtime, dtime_world=None, X_world=None, U_world=None, x0_world=None, push_ticks=20):
    Tn, M, Kn = X.shape
    tt = np.arange(Tn)[:, None]
    mask = (tt <= np.minimum(dtime, Tn - 1)[None, :]).astype(np.float32)[:, :, None]      # (T,M,1)
    H = np.concatenate([np.repeat(x0[None].astype(np.float32), TAUMAX + 1, 0), X[:-1]], 0)  # H[TAUMAX+t-k] = state sensed at tick t with lag k
    fire = (U != 0).astype(np.float32) * mask
    nf = fire.sum(0)                                                                     # (M,K) firing ticks
    nu = -U
    best_c = np.full((M, Kn), -np.inf, np.float32); best_lag_c = None
    corr_by_lag = np.zeros((LAGS + 1, M), np.float32); corrs = []
    for k in range(LAGS + 1):
        S = H[TAUMAX - k: TAUMAX - k + Tn]
        w = fire; n = np.maximum(nf, 1)
        ms = (w * S).sum(0) / n; mu = (w * nu).sum(0) / n
        cs = ((w * (S - ms) * (nu - mu)).sum(0)); vs = (w * (S - ms) ** 2).sum(0); vu = (w * (nu - mu) ** 2).sum(0)
        c = np.where((nf >= MIN_FIRE) & (vs > 0) & (vu > 0), cs / np.sqrt(np.maximum(vs * vu, 1e-20)), 0.0)
        corrs.append(c.astype(np.float32))
        act = nf >= MIN_FIRE
        corr_by_lag[k] = np.where(act.sum(1) > 0, (c * act).sum(1) / np.maximum(act.sum(1), 1), 0.0)
    corrs = np.stack(corrs)                                   # (L,M,K)
    tau_hat = corr_by_lag.argmax(0)                           # creature-level latency (ticks)
    c_at = np.take_along_axis(corrs, tau_hat[None, :, None].repeat(Kn, 2), 0)[0]
    covered = (c_at >= CORR_MIN) & (nf >= MIN_FIRE)
    C = covered.mean(1)                                       # coverage: fraction of variables under the loop
    # gain: slope of -u on sensed state at tau_hat, firing & unclipped ticks
    S = np.stack([H[TAUMAX - tau_hat[i]: TAUMAX - tau_hat[i] + Tn, i] for i in range(M)], 1)   # (T,M,K)
    w = fire * (np.abs(U) < UMAX * 0.999)
    num = (w * nu * S).sum(0); den = (w * S * S).sum(0)
    w2 = fire; num2 = (w2 * nu * S).sum(0); den2 = (w2 * S * S).sum(0)
    gk = np.where(den > 1e-9, num / np.maximum(den, 1e-12), np.where(den2 > 1e-9, num2 / np.maximum(den2, 1e-12), 0.0))
    ncov = covered.sum(1)
    g_hat = np.where(ncov > 0, (gk * covered).sum(1) / np.maximum(ncov, 1), 0.0)
    nalive = mask.sum(0)[:, 0]
    duty = np.where(ncov > 0, (nf * covered).sum(1) / np.maximum(ncov * nalive, 1), 0.0)   # fraction of time a covered variable acts
    # world push: systematic part of the state change the creature did not cause, from the first `push_ticks` ticks of its REAL life
    # (or until death if earlier). This measures the world, not the loop.
    dXw = np.concatenate([X_world[:1] - x0_world[None], np.diff(X_world, axis=0)], 0)[:push_ticks] - U_world[:push_ticks]
    mw = (np.arange(push_ticks)[:, None] <= dtime_world[None, :]).astype(np.float32)[:, :, None]
    push = np.abs((mw * dXw).sum(0) / np.maximum(mw.sum(0), 1))   # (M,K)
    D_mean = push.mean(1); D_max = push.max(1)
    # information flow: Gaussian mutual information between sensed state and action at tau_hat (all alive ticks), bits, mean over variables
    wm = mask; n = np.maximum(wm.sum(0), 1)
    ms = (wm * S).sum(0) / n; mu = (wm * nu).sum(0) / n
    cs = (wm * (S - ms) * (nu - mu)).sum(0); vs = (wm * (S - ms) ** 2).sum(0); vu = (wm * (nu - mu) ** 2).sum(0)
    rho = np.where((vs > 0) & (vu > 0), cs / np.sqrt(np.maximum(vs * vu, 1e-20)), 0.0)
    MI = (-0.5 * np.log2(np.maximum(1 - np.clip(rho, -0.999, 0.999) ** 2, 1e-6))).mean(1)
    return dict(tau_hat=tau_hat.astype(float), g_hat=g_hat, duty=duty, C=C, D_mean=D_mean, D_max=D_max, MI=MI, nalive=nalive)
