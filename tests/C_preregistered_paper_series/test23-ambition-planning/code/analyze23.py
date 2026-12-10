import csv, json, math
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu, norm
from statsmodels_free import wilson, holm
R = list(csv.DictReader(open("../data/raw_trials.csv")))
C = ["FULL", "NO_PLANNER", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "FULL_NOBUILD", "NO_AMBITION", "REACTIVE",
     "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE", "H10", "H50", "H200"]
FIVE = ["NO_PLANNER", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "FULL_NOBUILD", "NO_AMBITION"]
rows = lambda c, p=None: [r for r in R if r["cond"] == c and (p is None or r["profile"] == p)]
col = lambda c, k, p=None: np.array([float(r[k]) for r in rows(c, p)])
def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=int(n), pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])
out = {"conditions": {}}; L = ["TEST 23 — ambition + committed planning (seeds 8001-8060 x 3 temperaments; life 800 steps)", ""]
L.append(f"{'condition':16s} {'survival':>24s} {'thriving':>24s} {'comfort':>7s} {'life':>5s} {'shel':>5s} {'path':>5s} {'dep':>5s} {'wd':>5s} {'banked':>6s} {'wd/dep':>6s} {'%onShel':>7s} {'%pathMv':>7s}")
for c in C:
    s, t = col(c, "survived"), col(c, "thriving"); ps, pt = prop(s.sum(), len(s)), prop(t.sum(), len(t))
    m = lambda k: float(col(c, k).mean())
    dep, wd = col(c, "energy_deposited").sum(), col(c, "energy_withdrawn").sum()
    d = dict(survival=ps, thriving=pt, comfort_mean=m("comfort_frac"), life_mean=m("life_steps"), shelters=m("shelters"), paths=m("paths"),
             deposits=m("deposits"), withdrawals=m("withdrawals"), invest_acts=m("invest_acts"), mean_banked=m("mean_banked"),
             end_banked=m("end_banked"), withdrawn_over_deposited=float(wd / dep) if dep > 0 else None,
             frac_life_on_shelter=m("frac_life_on_shelter"), frac_moves_on_path=m("frac_moves_on_path"),
             energy_deposited=m("energy_deposited"), energy_withdrawn=m("energy_withdrawn"), by_profile={},
             plans_adopted=m("plans_adopted"), plans_completed=m("plans_completed"), plan_invest=m("plan_invest"),
             adopt={k: m("adopt_" + k) for k in ("SHELTER", "PATH", "BANK", "WITHDRAW")},
             aborts={k: m("abort_" + k) for k in ("emergency", "timeout", "value_collapse", "unreachable", "site_gone", "hazard")})
    for p in ("Scout", "Guardian", "Buddy"):
        if rows(c, p):
            d["by_profile"][p] = dict(survival=prop(col(c, "survived", p).sum(), len(rows(c, p))), thriving=prop(col(c, "thriving", p).sum(), len(rows(c, p))))
    out["conditions"][c] = d
    L.append(f"{c:16s} {ps['k']:3d}/{ps['n']} {ps['pct']:5.1f}% [{ps['ci'][0]:4.1f}-{ps['ci'][1]:4.1f}] {pt['k']:3d}/{pt['n']} {pt['pct']:5.1f}% [{pt['ci'][0]:4.1f}-{pt['ci'][1]:4.1f}] "
             f"{d['comfort_mean']:7.3f} {d['life_mean']:5.0f} {d['shelters']:5.1f} {d['paths']:5.1f} {d['deposits']:5.1f} {d['withdrawals']:5.1f} {d['mean_banked']:6.2f} "
             f"{(d['withdrawn_over_deposited'] or 0):6.2f} {100*d['frac_life_on_shelter']:6.1f}% {100*d['frac_moves_on_path']:6.1f}%")
L.append("\nPlans per life (mean): adopted / completed / invest acts inside plans | adopted by type | abandoned by reason")
for c in C:
    d = out["conditions"][c]
    if d["plans_adopted"] > 0:
        L.append(f"{c:16s} {d['plans_adopted']:5.1f} / {d['plans_completed']:5.1f} / {d['plan_invest']:5.1f} | " + " ".join(f"{k}:{v:.1f}" for k, v in d["adopt"].items()) + " | " + " ".join(f"{k}:{v:.2f}" for k, v in d["aborts"].items()))
L.append("\nPer temperament (survival % / thriving %)")
for c in C:
    bp = out["conditions"][c]["by_profile"]
    if bp: L.append(f"{c:16s} " + "  ".join(f"{p}: {bp[p]['survival']['pct']:4.1f}/{bp[p]['thriving']['pct']:4.1f}" for p in bp))
def fis(a, b, k):
    x, y = col(a, k), col(b, k); return fisher_exact([[x.sum(), len(x) - x.sum()], [y.sum(), len(y) - y.sum()]])[1]
def dirn(a, b, k):
    ma, mb = col(a, k).mean(), col(b, k).mean(); return f"{b} {'lower' if mb < ma else 'higher' if mb > ma else 'same'} than {a}"
def fam(name, tests):
    hs = holm([t[1] for t in tests]); res = []
    L.append(f"\n== {name} (Holm over {len(tests)})")
    for (lab, p, dn), h in zip(tests, hs):
        res.append(dict(test=lab, p=float(p), p_holm=float(h), direction=dn)); L.append(f"{lab:50s} p={p:.3g}  Holm={h:.3g}  {dn}{'  *' if h < 0.05 else ''}")
    out[name] = res; return res
prim = fam("PRIMARY", [(f"{k}: FULL vs {c} (Fisher)", fis("FULL", c, k), dirn("FULL", c, k)) for c in FIVE for k in ("survived", "thriving")])
sec = [(f"comfort: FULL vs {c} (MWU)", mannwhitneyu(col("FULL", "comfort_frac"), col(c, "comfort_frac")).pvalue, dirn("FULL", c, "comfort_frac")) for c in FIVE]
sec += [(f"invest_acts: FULL vs {c} (MWU)", mannwhitneyu(col("FULL", "invest_acts"), col(c, "invest_acts")).pvalue, dirn("FULL", c, "invest_acts")) for c in ("NO_PLANNER", "NO_SELF")]
sec += [(f"mean_banked: FULL vs {c} (MWU)", mannwhitneyu(col("FULL", "mean_banked"), col(c, "mean_banked")).pvalue, dirn("FULL", c, "mean_banked")) for c in ("NO_PLANNER", "NO_SELF")]
sec = fam("SECONDARY", sec)
# Cochran-Armitage trend
HS = [("H10", 10), ("H50", 50), ("FULL", 100), ("H200", 200)]
def ca_trend(k):
    x = np.array([math.log10(h) for _, h in HS]); n = np.array([len(col(c, k)) for c, _ in HS]); r = np.array([col(c, k).sum() for c, _ in HS])
    N, Rt = n.sum(), r.sum(); pbar = Rt / N
    T = np.sum(x * (r - n * pbar)); V = pbar * (1 - pbar) * (np.sum(n * x * x) - np.sum(n * x) ** 2 / N)
    z = T / math.sqrt(V) if V > 0 else 0.0; return float(2 * norm.sf(abs(z))), z
sw = []
for k in ("survived", "thriving"):
    p, z = ca_trend(k); sw.append((f"{k}: Cochran-Armitage trend over H (log10)", p, f"z={z:+.2f} ({'rises' if z > 0 else 'falls'} with H)"))
sw = fam("HORIZON SWEEP", sw)
out["sweep"] = {f"H{h}": dict(survival=out["conditions"][c]["survival"], thriving=out["conditions"][c]["thriving"], invest=out["conditions"][c]["invest_acts"]) for c, h in HS}
L.append("Sweep: " + " | ".join(f"H{h}: surv {out['conditions'][c]['survival']['pct']}% thr {out['conditions'][c]['thriving']['pct']}% invest {out['conditions'][c]['invest_acts']:.0f}" for c, h in HS))
ref = fam("REFERENCE", [(f"survived: FULL vs {c} (Fisher)", fis("FULL", c, "survived"), dirn("FULL", c, "survived")) for c in ("OPEN", "NO_MEMORY", "NO_ENERGY_SENSE", "REACTIVE")])
V = {}
for c in FIVE:
    pr = [r for r in prim if r["test"].endswith(f"vs {c} (Fisher)")]; sc = [r for r in sec if r["test"] == f"comfort: FULL vs {c} (MWU)"]
    if any(r["p_holm"] < 0.05 and "lower" in r["direction"] for r in pr): v = "MATTERS (ablation worse)" + (" — MAJOR FINDING" if c in ("NO_PLANNER", "NO_SELF") else "")
    elif any(r["p_holm"] < 0.05 and "higher" in r["direction"] for r in pr): v = "ablation BETTER than full loop"
    elif sc and sc[0]["p_holm"] < 0.05: v = "hint only (comfort: " + sc[0]["direction"] + ")"
    else: v = "no detectable effect"
    V[c] = v
out["verdicts"] = V
L.append("\n== VERDICTS"); L += [f"{c:16s} {v}" for c, v in V.items()]
open("../results/results_table.txt", "w").write("\n".join(L) + "\n"); json.dump(out, open("../results/stats_test23.json", "w"), indent=1)
print("\n".join(L))
