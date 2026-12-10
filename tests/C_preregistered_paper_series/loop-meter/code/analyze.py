#!/usr/bin/env python3
"""Apply the FROZEN LCI (results/lci_frozen.json) to a dataset and compute every pre-registered metric.
Usage: analyze.py <data.npz> <out.json> [B]"""
import sys, json, numpy as np
from pathlib import Path
from scipy.optimize import minimize
from scipy.stats import spearmanr
from fit_lci import components
from lm_stats import auc, logloss, sig
ROOT = Path(__file__).resolve().parent.parent
FZ = json.load(open(ROOT / "results" / "lci_frozen.json"))
BINS = np.linspace(0, 1, 101)


def scores(m):
    th = np.array(FZ["theta"]); c = components(m, FZ["form"], th)
    return dict(LCI=c["LCI"], Strength=c["Strength"], Coverage=c["Coverage"], Timeliness=c["Timeliness"], InfoFlow_MI=m["MI"],
                raw_gain=m["g_hat"], raw_duty=m["duty"], raw_neg_latency=-m["tau_hat"])


PRIMARY_COMPARATORS = ["Strength", "Coverage", "Timeliness", "InfoFlow_MI"]


def fit4pl(cnt, alv, x):
    def nll(th):
        lo, hi = sig(th[0]), sig(th[1]); x50, s = th[2], np.exp(th[3])
        p = np.clip(lo + (hi - lo) * sig((x - x50) / s), 1e-6, 1 - 1e-6)
        return -(alv * np.log(p) + (cnt - alv) * np.log(1 - p)).sum()
    best = None
    for x50 in (0.05, 0.15, 0.3, 0.5, 0.7):
        r = minimize(nll, [-4, 4, x50, np.log(0.05)], method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-6, fatol=1e-6))
        if best is None or r.fun < best.fun: best = r
    lo, hi = sig(best.x[0]), sig(best.x[1]); x50, s = best.x[2], np.exp(best.x[3]); k = np.log(9)
    return dict(lo=lo, hi=hi, LCI50=x50, LCI10=x50 - k * s, LCI90=x50 + k * s, width10_90=2 * k * s)


def calib(p, y):
    lp = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
    r = minimize(lambda th: logloss(sig(th[0] + th[1] * lp), y), [0, 1], method="Nelder-Mead")
    idx = np.minimum((p * 10).astype(int), 9); ece = 0.0; tab = []
    for b in range(10):
        s = idx == b
        if s.any(): ece += s.mean() * abs(p[s].mean() - y[s].mean()); tab.append([b / 10, int(s.sum()), float(p[s].mean()), float(y[s].mean())])
    return dict(cal_intercept=float(r.x[0]), cal_slope=float(r.x[1]), ECE=float(ece), brier=float(np.mean((p - y) ** 2)), bins=tab)


def analyze(m, B=1000, seed=31337):
    y = m["alive"]; surv = m["surv"]; cell = m["cell"].astype(int); sc = scores(m)
    cells = np.unique(cell); nC = len(cells); cidx = np.searchsorted(cells, cell)
    th = np.array(FZ["theta"]); p = sig(th[-2] + th[-1] * sc["LCI"])
    out = dict(n_creatures=int(len(y)), n_configs=int(nC), survival_rate=float(y.mean()))
    out["AUC"] = {k: float(auc(v, y)) for k, v in sc.items()}
    out["spearman_creature_LCI_vs_survtime"] = float(spearmanr(sc["LCI"], surv)[0])
    cm_L = np.bincount(cidx, sc["LCI"]) / np.bincount(cidx); cm_y = np.bincount(cidx, y) / np.bincount(cidx)
    out["spearman_config_meanLCI_vs_survrate"] = float(spearmanr(cm_L, cm_y)[0])
    out["spearman_config_single"] = {k: float(spearmanr(np.bincount(cidx, v) / np.bincount(cidx), cm_y)[0]) for k, v in sc.items() if k != "LCI"}
    out["calibration"] = calib(p, y); out["logloss"] = float(logloss(p, y))
    # knee: fit on per-cluster histograms over 100 LCI bins
    bi = np.clip(np.digitize(sc["LCI"], BINS) - 1, 0, 99); xc = (BINS[:-1] + BINS[1:]) / 2
    Hc = np.zeros((nC, 100)); Ha = np.zeros((nC, 100))
    np.add.at(Hc, (cidx, bi), 1); np.add.at(Ha, (cidx, bi), y)
    out["knee"] = fit4pl(Hc.sum(0), Ha.sum(0), xc)
    # cluster bootstrap
    rng = np.random.default_rng(seed); members = [np.where(cidx == c)[0] for c in range(nC)]
    bs = {k: [] for k in ["AUC_LCI", "spear_cfg"] + [f"dAUC_{c}" for c in sc if c != "LCI"] + ["LCI50", "LCI10", "LCI90", "width"]}
    for b in range(B):
        pick = rng.integers(0, nC, nC); ii = np.concatenate([members[c] for c in pick]); yy = y[ii]
        aL = auc(sc["LCI"][ii], yy); bs["AUC_LCI"].append(aL)
        for c in sc:
            if c != "LCI": bs[f"dAUC_{c}"].append(aL - auc(sc[c][ii], yy))
        bs["spear_cfg"].append(spearmanr(cm_L[pick], cm_y[pick])[0])
        w = np.bincount(pick, minlength=nC).astype(float)
        kf = fit4pl(w @ Hc, w @ Ha, xc); bs["LCI50"].append(kf["LCI50"]); bs["LCI10"].append(kf["LCI10"]); bs["LCI90"].append(kf["LCI90"]); bs["width"].append(kf["width10_90"])
    ci = lambda v: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]
    out["CI95"] = {k: ci(v) for k, v in bs.items()}
    # one-sided bootstrap p for LCI > comparator, Holm over the primary family
    praw = {c: float((np.sum(np.array(bs[f"dAUC_{c}"]) <= 0) + 1) / (B + 1)) for c in PRIMARY_COMPARATORS}
    order = sorted(praw, key=praw.get); holm = {}; run = 0
    for i, c in enumerate(order): run = max(run, min(1, praw[c] * (len(order) - i))); holm[c] = run
    out["beats_components"] = {c: dict(dAUC=out["AUC"]["LCI"] - out["AUC"][c], CI95=out["CI95"][f"dAUC_{c}"], p_raw=praw[c], p_holm=holm[c]) for c in PRIMARY_COMPARATORS}
    # secondary: creatures with full measured coverage only
    s = sc["Coverage"] >= 1.0
    out["secondary_full_coverage_only"] = dict(n=int(s.sum()), surv=float(y[s].mean()), AUC={k: float(auc(v[s], y[s])) for k, v in sc.items()})
    return out, sc, p


if __name__ == "__main__":
    from fit_lci import load
    m = load([sys.argv[1]]); B = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    out, _, _ = analyze(m, B); json.dump(out, open(sys.argv[2], "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("CI95",)}, indent=0)[:3000]); print(out["CI95"])
