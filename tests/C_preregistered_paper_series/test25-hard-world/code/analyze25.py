import csv, json, math
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu, norm
from statsmodels_free import wilson, holm
R = list(csv.DictReader(open("../data/raw_trials.csv")))
W = ["easy", "hard", "hard_severe", "hard_nobody", "hard_nolag", "hard_noseason"]
def sel(w, arm, k): return np.array([float(r[k]) for r in R if r["world"] == w and r["cond"] == arm])
def newcombe(k1, n1, k2, n2):
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2); p1, p2 = k1 / n1, k2 / n2; d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
def pair(w, key):
    a, b = sel(w, "FULL", key), sel(w, "NO_SELF", key); k1, n1, k2, n2 = int(a.sum()), len(a), int(b.sum()), len(b)
    p = fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]; d, lo, hi = newcombe(k1, n1, k2, n2)
    f = lambda k, n: dict(k=k, n=n, pct=round(100 * k / n, 1), ci=[round(100 * x, 1) for x in wilson(k, n)])
    return dict(FULL=f(k1, n1), NO_SELF=f(k2, n2), fisher_p=float(p), rd_pts=round(100 * d, 1), rd_ci=[round(100 * lo, 1), round(100 * hi, 1)])
def logit_interaction(w_hard):
    rows = [r for r in R if r["world"] in ("easy", w_hard)]
    y = np.array([float(r["survived"]) for r in rows]); s = np.array([1.0 if r["cond"] == "FULL" else 0.0 for r in rows])
    h = np.array([1.0 if r["world"] == w_hard else 0.0 for r in rows])
    g = np.array([1.0 if r["profile"] == "Guardian" else 0.0 for r in rows]); b = np.array([1.0 if r["profile"] == "Buddy" else 0.0 for r in rows])
    X = np.column_stack([np.ones_like(y), s, h, s * h, g, b]); beta = np.zeros(X.shape[1])
    for _ in range(100):
        eta = np.clip(X @ beta, -30, 30); mu = 1 / (1 + np.exp(-eta)); Wt = mu * (1 - mu) + 1e-9
        H = X.T @ (X * Wt[:, None]); step = np.linalg.solve(H, X.T @ (y - mu)); beta += step
        if np.abs(step).max() < 1e-9: break
    cov = np.linalg.inv(X.T @ (X * Wt[:, None])); z = beta[3] / math.sqrt(cov[3, 3])
    return dict(coef_names=["const", "self_on", "hard", "self_on:hard", "Guardian", "Buddy"], beta=beta.round(4).tolist(), se=np.sqrt(np.diag(cov)).round(4).tolist(),
                interaction_beta=float(beta[3]), interaction_or=float(math.exp(beta[3])), z=float(z), p=float(2 * norm.sf(abs(z))))
def did(w):
    e, h = pair("easy", "survived"), pair(w, "survived")
    ps = [e["FULL"], e["NO_SELF"], h["FULL"], h["NO_SELF"]]; pr = [x["k"] / x["n"] for x in ps]
    d = (pr[2] - pr[3]) - (pr[0] - pr[1]); se = math.sqrt(sum(p * (1 - p) / x["n"] for p, x in zip(pr, ps)))
    return dict(did_pts=round(100 * d, 1), ci=[round(100 * (d - 1.96 * se), 1), round(100 * (d + 1.96 * se), 1)])
out = {}; L = ["TEST 25 — hard world (seeds 10001-10150 x 3 temperaments; n = 450 per arm; 800-step life)", ""]
L.append(f"{'world':14s} {'FULL surv':>22s} {'NO_SELF surv':>22s} {'RD (pts)':>8s} {'RD 95% CI':>14s} {'Fisher p':>9s}")
for w in W:
    P = pair(w, "survived"); out[w] = P
    L.append(f"{w:14s} {P['FULL']['k']:3d}/{P['FULL']['n']} {P['FULL']['pct']:5.1f}% [{P['FULL']['ci'][0]:4.1f}-{P['FULL']['ci'][1]:4.1f}] {P['NO_SELF']['k']:3d}/{P['NO_SELF']['n']} {P['NO_SELF']['pct']:5.1f}% [{P['NO_SELF']['ci'][0]:4.1f}-{P['NO_SELF']['ci'][1]:4.1f}] {P['rd_pts']:8.1f} [{P['rd_ci'][0]:5.1f},{P['rd_ci'][1]:5.1f}] {P['fisher_p']:9.3g}")
H = out["hard"]
out["verdict_primary"] = "CONFIRMED (self-model helps in the hard world)" if (H["fisher_p"] < 0.05 and H["FULL"]["pct"] > H["NO_SELF"]["pct"]) else ("REVERSAL (self-model off significantly better)" if H["fisher_p"] < 0.05 else "NOT CONFIRMED")
L.append(f"\nPRIMARY (hard world, Fisher two-sided, alpha 0.05): p = {H['fisher_p']:.4g}; RD {H['rd_pts']} pts, 95% CI {H['rd_ci']}  ->  {out['verdict_primary']}")
I = logit_interaction("hard"); D = did("hard"); out["interaction_hard"] = I; out["did_hard"] = D
L.append(f"INTERACTION (logistic, easy vs hard; self_on x hard): beta = {I['interaction_beta']:.3f} (OR {I['interaction_or']:.2f}), z = {I['z']:.2f}, p = {I['p']:.4g}; difference-in-differences of risk differences = {D['did_pts']} pts, 95% CI {D['ci']}")
Is = logit_interaction("hard_severe"); Ds = did("hard_severe"); out["interaction_severe"] = Is; out["did_severe"] = Ds
L.append(f"  descriptive: severe vs easy: beta = {Is['interaction_beta']:.3f} (OR {Is['interaction_or']:.2f}), z = {Is['z']:.2f}, p = {Is['p']:.4g}; DiD {Ds['did_pts']} pts, CI {Ds['ci']}")
sec = ["easy", "hard_severe", "hard_nobody", "hard_nolag", "hard_noseason"]; hs = holm([out[w]["fisher_p"] for w in sec]); out["secondary_holm"] = dict(zip(sec, hs))
L.append("\nSECONDARY survival pairs (Holm over 5):")
for w, h in zip(sec, hs): L.append(f"  {w:14s} RD {out[w]['rd_pts']:5.1f} pts  raw p = {out[w]['fisher_p']:.3g}  Holm = {h:.3g}")
L.append("\nDESCRIPTIVE in the hard world (uncorrected; FULL vs NO_SELF):")
desc = {}
for k, lab in (("comfort_frac", "comfort fraction"), ("mean_banked", "mean energy banked"), ("frac_life_on_shelter", "fraction of life on shelter"), ("invest_acts", "investment acts"),
               ("life_steps", "life steps"), ("gauge_err", "controller battery error"), ("winters_done", "winters survived"), ("adopt_HOLD", "HOLD plans adopted"), ("bat_at_onset", "battery at 1st winter onset"), ("bank_at_onset", "reserve at 1st winter onset")):
    a, b = sel("hard", "FULL", k), sel("hard", "NO_SELF", k)
    if k in ("bat_at_onset", "bank_at_onset"): a, b = a[a >= 0], b[b >= 0]
    p = mannwhitneyu(a, b).pvalue; desc[k] = dict(FULL=float(a.mean()), NO_SELF=float(b.mean()), p=float(p)); L.append(f"  {lab:30s} FULL {a.mean():.3f} vs NO_SELF {b.mean():.3f}   p = {p:.3g}")
T = pair("hard", "thriving"); out["thriving_hard"] = T; desc["thriving"] = T
L.append(f"  thriving: FULL {T['FULL']['pct']}% {T['FULL']['ci']} vs NO_SELF {T['NO_SELF']['pct']}% {T['NO_SELF']['ci']}; p = {T['fisher_p']:.3g}")
out["descriptive_hard"] = desc
L.append("\nDeaths by cause in the hard world: " + "; ".join(f"{arm}: " + str({c: sum(1 for r in R if r['world']=='hard' and r['cond']==arm and r['death']==c) for c in ('survived','battery','temperature','damage')}) for arm in ("FULL", "NO_SELF")))
L.append("By temperament (hard, survival %): " + "; ".join(f"{p}: FULL {100*np.mean([float(r['survived']) for r in R if r['world']=='hard' and r['cond']=='FULL' and r['profile']==p]):.1f} vs NO_SELF {100*np.mean([float(r['survived']) for r in R if r['world']=='hard' and r['cond']=='NO_SELF' and r['profile']==p]):.1f}" for p in ("Scout", "Guardian", "Buddy")))
L.append("\nEXPLORATORY (not pre-registered; interaction vs easy for each ablated hard world, odds-ratio scale and risk-difference scale):")
ex = {}
for w in ("hard_nobody", "hard_nolag", "hard_noseason"):
    Ie = logit_interaction(w); De = did(w); ex[w] = dict(logit=Ie, did=De)
    L.append(f"  {w:14s} OR {Ie['interaction_or']:.2f}, z = {Ie['z']:.2f}, p = {Ie['p']:.3g};  DiD {De['did_pts']} pts, CI {De['ci']}")
out["exploratory_interactions"] = ex
open("../results/results_table.txt", "w").write("\n".join(L) + "\n"); json.dump(out, open("../results/stats_test25.json", "w"), indent=1); print("\n".join(L))
