#!/usr/bin/env python3
"""EXPLORATORY: choose and fit the Loop Closure Index (LCI) on the fitting data only (train_t15 + train_mix). Never touches validation data.
All inputs are behavioural measurements (lm_measures.py): g_hat, duty, tau_hat, C from the probe run; D (world push) from the first 20 real ticks.

LCI = Strength x Coverage^q x Timeliness, each factor in [0,1]:
  g_eff      = g_hat * duty                       (how hard the loop pushes back, averaged over time)
  Strength   = Hill form: a^h/(a^h+a0^h), a = g_eff/D        OR   margin form: max(0, 1 - D/g_eff)
               (D/g_eff = steady offset the world's push leaves, as a fraction of the survivable range |x| <= 1)
  Coverage   = C^q, C = fraction of the creature's variables whose actions track its own sensed state
  Timeliness = 1/(1 + rho^r), rho = g_eff / gmax(tau_hat), gmax(tau) = 2 sin(pi / (2(2 tau + 1))) = largest stable gain at delay tau
               (0.5 exactly at the limit where the loop starts shaking itself apart)
Calibration: P(survive) = sigmoid(b0 + b1 * LCI).
Candidate forms (fixed before fitting): H_max, H_mean, H_noworld, M_max, M_mean. Rule: lowest training AIC; if two are within 10 AIC units, the one with fewer parameters."""
import sys, json, numpy as np
from pathlib import Path
from scipy.optimize import minimize
from lm_measures import gmax_of_tau
from lm_stats import auc, logloss, sig
D = Path(__file__).resolve().parent.parent / "data"; R = Path(__file__).resolve().parent.parent / "results"
FORMS = {"H_max": ("hill", "D_max"), "H_mean": ("hill", "D_mean"), "H_noworld": ("hill", None), "M_max": ("margin", "D_max"), "M_mean": ("margin", "D_mean")}


def load(names):
    off = 0; out = {}
    for n in names:
        d = dict(np.load(D / n)); d["cell"] = d["cell"] + off; off = d["cell"].max() + 1
        for k, v in d.items(): out.setdefault(k, []).append(v)
    return {k: np.concatenate(v).astype(float) for k, v in out.items()}


def components(m, form, theta):
    kind, Dkey = FORMS[form]
    ge = np.maximum(m["g_hat"], 0) * m["duty"]
    if kind == "hill":
        a = ge / (np.maximum(m[Dkey], 1e-4) if Dkey else 1.0); a0 = np.exp(theta[0]); h = np.exp(theta[1])
        S = a ** h / (a ** h + a0 ** h)
        q, r = np.exp(theta[2]), np.exp(theta[3])
    else:
        S = np.clip(1 - m[Dkey] / np.maximum(ge, 1e-9), 0, 1)
        q, r = np.exp(theta[0]), np.exp(theta[1])
    rho = ge / gmax_of_tau(m["tau_hat"])
    Cq = m["C"] ** q; Tm = 1 / (1 + rho ** r)
    return dict(Strength=S, Coverage=m["C"], CoverageFactor=Cq, Timeliness=Tm, LCI=S * Cq * Tm)


def npar(form): return 6 if FORMS[form][0] == "hill" else 4


def fit(m, form, y):
    hill = FORMS[form][0] == "hill"
    if hill:
        ge = np.maximum(m["g_hat"], 0) * m["duty"]; Dk = FORMS[form][1]; a = ge / (np.maximum(m[Dk], 1e-4) if Dk else 1.0)
        starts = [[np.log(np.median(a[a > 0])), 1.0, q, 0.0, -6, 20] for q in (1.0, 3.0)]
        bnd = [(-8, 8), (-2, 3), (-4, 7), (-4, 3), (-40, 40), (0, 300)]
    else:
        starts = [[q, 0.0, -6, 20] for q in (1.0, 3.0)]; bnd = [(-4, 7), (-4, 3), (-40, 40), (0, 300)]
    def nll(th): return logloss(sig(th[-2] + th[-1] * components(m, form, th)["LCI"]), y)
    best = None
    for s in starts:
        r = minimize(nll, np.array(s, float), method="L-BFGS-B", bounds=bnd, options=dict(maxiter=400))
        if best is None or r.fun < best.fun: best = r
    at_bound = [i for i, (v, (lo, hi)) in enumerate(zip(best.x, bnd)) if abs(v - lo) < 1e-3 or abs(v - hi) < 1e-3]
    return best, at_bound


if __name__ == "__main__":
    m = load(["train_t15.npz", "train_mix.npz"]); y = m["alive"]; n = len(y)
    for form in sys.argv[1:]:
        res, ab = fit(m, form, y); c = components(m, form, res.x)
        rep = dict(form=form, logloss=float(res.fun), AIC=float(2 * npar(form) + 2 * n * res.fun), AUC=float(auc(c["LCI"], y)), theta=res.x.tolist(), params_at_bound=ab,
                   AUC_components={k: float(auc(v, y)) for k, v in c.items()}, n=n)
        print(json.dumps(rep)); json.dump(rep, open(R / f"explore_{form}.json", "w"), indent=1)
