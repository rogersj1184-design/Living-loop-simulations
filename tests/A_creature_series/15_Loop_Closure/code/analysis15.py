#!/usr/bin/env python3
import json, warnings
from pathlib import Path
import numpy as np
from scipy.optimize import curve_fit
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent.parent
D = np.load(H / "raw15.npz"); B = 300; M = 500
HN = ["mild", "medium", "harsh"]; AX = ["gain", "reliability", "delay", "coverage"]; OUT = ["live", "alive", "surv", "err", "rec"]
DVAL = {"mild": 0.03, "medium": 0.06, "harsh": 0.10}
L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
def logi(c, lo, hi, c0, k): return lo + (hi - lo) / (1 + np.exp(-np.clip(k * (c - c0), -50, 50)))
KG = np.exp(np.linspace(np.log(2), np.log(2000), 60)); C0G = np.linspace(-0.05, 1.05, 89)
def fit_logi_grid(c, y, w):
    w2 = w ** 2; best = (np.inf, None)
    S = 1 / (1 + np.exp(-np.clip(KG[:, None, None] * (c[None, None, :] - C0G[None, :, None]), -50, 50)))      # [k, c0, n]
    a1 = (w2 * (1 - S) ** 2).sum(-1); a2 = (w2 * (1 - S) * S).sum(-1); a3 = (w2 * S ** 2).sum(-1)
    b1 = (w2 * (1 - S) * y).sum(-1); b2 = (w2 * S * y).sum(-1); det = a1 * a3 - a2 ** 2 + 1e-12
    lo = (b1 * a3 - b2 * a2) / det; hi = (a1 * b2 - a2 * b1) / det
    fit = lo[..., None] * (1 - S) + hi[..., None] * S; chi = (w2 * (y - fit) ** 2).sum(-1)
    ik, ic = np.unravel_index(np.argmin(chi), chi.shape)
    return (float(chi[ik, ic]), np.array([lo[ik, ic], hi[ik, ic], C0G[ic], KG[ik]]))
def fit_all(c, y, se):
    n = len(c); w = 1 / se; res = {}
    A = np.vstack([np.ones(n), c]).T * w[:, None]; coef = np.linalg.lstsq(A, y * w, rcond=None)[0]
    chi_lin = float((((y - (coef[0] + coef[1] * c)) * w) ** 2).sum()); res["lin"] = dict(chi=chi_lin, k=2, par=coef)
    best = None
    for j in range(1, n):
        a = np.average(y[:j], weights=w[:j] ** 2); b = np.average(y[j:], weights=w[j:] ** 2)
        chi = float((((y - np.where(np.arange(n) < j, a, b)) * w) ** 2).sum())
        if best is None or chi < best[0]: best = (chi, 0.5 * (c[j - 1] + c[j]), a, b)
    res["step"] = dict(chi=best[0], k=3, c0=best[1], par=best[2:])
    bl = fit_logi_grid(c, y, w)
    res["logi"] = dict(chi=bl[0], k=4, par=bl[1], c0=float(bl[1][2]), kk=float(bl[1][3]), w=float(4.394 / bl[1][3]))
    for m in res.values(): m["bic"] = m["chi"] + m["k"] * np.log(n); m["aic"] = m["chi"] + 2 * m["k"]
    return res
def se_of(y2): return np.maximum(y2.std(1) / np.sqrt(M), 0.002)
def classify(dbic, wlo, whi, w):
    if dbic >= 10 and whi <= 0.10: return "SHARP"
    if dbic >= 10 and w <= 0.35: return "STEEP-CONTINUOUS"
    return "SMOOTH"
rng = np.random.default_rng(15)
summ = {}; boot = {}
for hn in HN:
    for ax in AX:
        c = D[f"{hn}/{ax}/levels"].astype(float)
        for o in OUT:
            Y = D[f"{hn}/{ax}/{o}"].astype(float); y = Y.mean(1); se = se_of(Y); f = fit_all(c, y, se)
            rec = dict(c0=f["logi"]["c0"], w=f["logi"]["w"], step_c0=f["step"]["c0"], dbic_lin_logi=f["lin"]["bic"] - f["logi"]["bic"], dbic_lin_step=f["lin"]["bic"] - f["step"]["bic"],
                       dbic_step_logi=f["step"]["bic"] - f["logi"]["bic"], daic_lin_logi=f["lin"]["aic"] - f["logi"]["aic"], lo=float(f["logi"]["par"][0]), hi=float(f["logi"]["par"][1]), span=float(abs(f["logi"]["par"][1] - f["logi"]["par"][0])))
            if o in ("live", "alive"):
                c0s, ws, sc = [], [], []
                for b in range(B):
                    idx = rng.integers(0, M, M); fb = fit_all(c, Y[:, idx].mean(1), se); c0s.append(fb["logi"]["c0"]); ws.append(fb["logi"]["w"]); sc.append(fb["step"]["c0"])
                rec.update(c0_ci=[float(np.percentile(c0s, 2.5)), float(np.percentile(c0s, 97.5))], w_ci=[float(np.percentile(ws, 2.5)), float(np.percentile(ws, 97.5))], step_ci=[float(np.percentile(sc, 2.5)), float(np.percentile(sc, 97.5))])
                boot[(hn, ax, o)] = np.array(c0s)
                rec["call"] = classify(rec["dbic_lin_logi"], rec["w_ci"][0], rec["w_ci"][1], rec["w"])
            summ[f"{hn}/{ax}/{o}"] = rec
            if o in ('live','alive'): print('fit',hn,ax,o,flush=True)
json.dump(summ, open(H / "stats15.json", "w"), indent=1)
P("# Test 15 results (auto-generated)\n")
for o, nm in (("live", "LIVELINESS INDEX (primary)"), ("alive", "FRACTION ALIVE AT END (second)")):
    P(f"## {nm}: transition fits per axis and harshness")
    P("| harshness | axis | call | logistic c0 [95% CI] | 10-90% width w [95% CI] | step c0 [CI] | dBIC lin-logistic | dBIC step-logistic (>0: logistic better) | rise (hi-lo) |"); P("|---" * 9 + "|")
    for hn in HN:
        for ax in AX:
            r = summ[f"{hn}/{ax}/{o}"]
            P(f"| {hn} | {ax} | {r['call']} | {r['c0']:.3f} [{r['c0_ci'][0]:.3f}, {r['c0_ci'][1]:.3f}] | {r['w']:.3f} [{r['w_ci'][0]:.3f}, {r['w_ci'][1]:.3f}] | {r['step_c0']:.3f} [{r['step_ci'][0]:.3f}, {r['step_ci'][1]:.3f}] | {r['dbic_lin_logi']:.0f} | {r['dbic_step_logi']:.0f} | {r['span']:.2f} |")
    P("")
P("## Other outcomes (point fits only): call by the same rule using point width, no CI")
P("| harshness | axis | outcome | c0 | w | dBIC lin-logistic |"); P("|---" * 6 + "|")
for hn in HN:
    for ax in AX:
        for o in ("surv", "err", "rec"):
            r = summ[f"{hn}/{ax}/{o}"]; P(f"| {hn} | {ax} | {o} | {r['c0']:.3f} | {r['w']:.3f} | {r['dbic_lin_logi']:.0f} |")
# verdict
calls = {(hn, ax): summ[f"{hn}/{ax}/live"]["call"] for hn in HN for ax in AX}
sharp_med = sum(calls[("medium", ax)] == "SHARP" for ax in AX); sharp_all = sum(v == "SHARP" for v in calls.values()); steep_all = sum(v in ("SHARP", "STEEP-CONTINUOUS") for v in calls.values())
verdict = "SUPPORTED" if (sharp_med >= 3 and sharp_all >= 8) else ("PARTLY" if steep_all >= 8 else "REJECTED")
P(f"\n## Pre-registered verdict rule on L: SHARP on {sharp_med}/4 axes at medium harshness, {sharp_all}/12 overall, SHARP-or-STEEP {steep_all}/12 -> claim {verdict}")
P("Calls on L: " + "; ".join(f"{hn}/{ax}: {v}" for (hn, ax), v in calls.items()))
# predictions
pred = {"gain": {"mild": 0.11, "medium": 0.22, "harsh": 0.37}, "reliability": {"mild": 0.22, "medium": 0.44, "harsh": 0.74}, "delay": {h: 0.92 for h in HN}, "coverage": {h: 1.0 for h in HN}}
P("\n## Control-theory predictions vs observed transition (L; logistic c0 and step c0; tolerance +-0.10)")
P("| harshness | axis | predicted c* | observed logistic c0 [CI] | step c0 | as predicted? |"); P("|---" * 6 + "|")
for hn in HN:
    for ax in AX:
        r = summ[f"{hn}/{ax}/live"]; ok = abs(r["c0"] - pred[ax][hn]) <= 0.10
        P(f"| {hn} | {ax} | {pred[ax][hn]:.2f} | {r['c0']:.3f} [{r['c0_ci'][0]:.3f}, {r['c0_ci'][1]:.3f}] | {r['step_c0']:.3f} | {'yes' if ok else 'NO'} |")
P("\n## Does the threshold move with harshness? (L; bootstrap c0(harsh) - c0(mild))")
for ax in AX:
    dd = boot[("harsh", ax, "live")] - boot[("mild", ax, "live")]; P(f"- {ax}: c0 mild {summ[f'mild/{ax}/live']['c0']:.3f}, medium {summ[f'medium/{ax}/live']['c0']:.3f}, harsh {summ[f'harsh/{ax}/live']['c0']:.3f}; diff harsh-mild {np.mean(dd):+.3f} [{np.percentile(dd,2.5):+.3f}, {np.percentile(dd,97.5):+.3f}]")
P("\n## Cross-axis consistency in loop authority Gamma = g*p (gain axis Gamma0 = c0; reliability axis Gamma0 = 0.5*c0)")
for hn in HN:
    g = summ[f"{hn}/gain/live"]["c0"]; r = 0.5 * summ[f"{hn}/reliability/live"]["c0"]
    bg = boot[(hn, "gain", "live")]; br = 0.5 * boot[(hn, "reliability", "live")]; rat = br / np.maximum(bg, 1e-3)
    P(f"- {hn}: Gamma0 gain {g:.3f}, reliability {r:.3f}, ratio {r/g:.2f} [95% {np.percentile(rat,2.5):.2f}, {np.percentile(rat,97.5):.2f}] (consistent if 0.75-1.33); predicted Gamma* = 3.7d = {3.7*DVAL[hn]:.3f}")
# controls
P("\n## Open-loop controls (matched for action complexity) vs the nominal closed loop")
P("| harshness | condition | liveliness L | alive | error E | recovered | action rms |"); P("|---" * 7 + "|")
for hn in HN:
    rm = D[f"{hn}/ctrl_action_rms"]
    for nm in ("closed_ref", "yoked", "random", "ff_mean", "ff_exact", "open_none"):
        r = {o: float(D[f"{hn}/ctrl_{nm}/{o}"].mean()) for o in OUT}
        P(f"| {hn} | {nm} | {r['live']:.3f} | {r['alive']:.3f} | {r['err']:.3f} | {r['rec']:.3f} | {rm[1] if nm in ('closed_ref',) else (rm[0] if nm in ('yoked','random') else float('nan')):.3f} |")
for hn in HN:
    ref = D[f"{hn}/ctrl_closed_ref/live"].mean()
    P(f"- {hn}: controls reaching life (L >= 0.5 x closed loop {ref:.2f}): " + (", ".join(nm for nm in ("yoked", "random", "ff_mean", "ff_exact", "open_none") if D[f"{hn}/ctrl_{nm}/live"].mean() >= 0.5 * ref) or "none"))
(H / "results.md").write_text("\n".join(L))
# charts
out = H / "charts"; out.mkdir(exist_ok=True)
fig, ax_ = plt.subplots(3, 4, figsize=(17, 10))
for i, hn in enumerate(HN):
    for j, ax in enumerate(AX):
        a = ax_[i, j]; c = D[f"{hn}/{ax}/levels"]
        for o, col in (("live", "k"), ("alive", "tab:green"), ("rec", "tab:orange"), ("err", "tab:red")):
            Y = D[f"{hn}/{ax}/{o}"].mean(1); a.plot(c, Y, color=col, label=o, lw=1.4)
        r = summ[f"{hn}/{ax}/live"]; cc = np.linspace(0, 1, 400)
        # refit logistic params for overlay
        f = fit_all(c.astype(float), D[f"{hn}/{ax}/live"].mean(1).astype(float), se_of(D[f"{hn}/{ax}/live"].astype(float))); a.plot(cc, logi(cc, *f["logi"]["par"]), "k--", lw=0.8)
        a.axvline(pred[ax][hn], color="gray", ls=":"); a.set_title(f"{hn} / {ax}: {r['call']} (w={r['w']:.2f})", fontsize=9); a.set_ylim(-0.02, 1.02)
        if i == 2: a.set_xlabel("closure dial c")
ax_[0, 0].legend(fontsize=7); plt.tight_layout(); plt.savefig(out / "15_curves.png", dpi=110); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2)); w = 0.14
for k_, hn in enumerate(HN):
    names = ["closed_ref", "yoked", "random", "ff_mean", "ff_exact", "open_none"]
    ax[0].bar(np.arange(len(names)) + k_ * 0.27 - 0.27, [D[f"{hn}/ctrl_{n}/live"].mean() for n in names], 0.27, label=hn)
ax[0].set_xticks(range(len(names))); ax[0].set_xticklabels(names, rotation=20, fontsize=8); ax[0].set_title("liveliness index: closed loop vs open-loop controls"); ax[0].legend(fontsize=7)
for ax_name, col in zip(AX, ["tab:blue", "tab:orange", "tab:green", "tab:red"]):
    ax[1].errorbar(DVAL.values(), [summ[f"{hn}/{ax_name}/live"]["c0"] for hn in HN], yerr=[[summ[f"{hn}/{ax_name}/live"]["c0"] - summ[f"{hn}/{ax_name}/live"]["c0_ci"][0] for hn in HN], [summ[f"{hn}/{ax_name}/live"]["c0_ci"][1] - summ[f"{hn}/{ax_name}/live"]["c0"] for hn in HN]], marker="o", label=ax_name, color=col)
ax[1].set_xlabel("environment drift d"); ax[1].set_ylabel("transition location c0 (liveliness)"); ax[1].set_title("does the threshold move with harshness?"); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig(out / "15_controls_and_thresholds.png", dpi=110); plt.close()
