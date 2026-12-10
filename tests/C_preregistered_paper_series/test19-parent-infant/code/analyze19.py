import csv, json
import numpy as np
from scipy.stats import fisher_exact
from statsmodels_free import wilson, holm
from fits_common import fit_all, classify
R = list(csv.DictReader(open("../data/raw_families.csv")))
for r in R:
    r["s"] = float(r["s"]); r["M"] = int(r["M"]); r["infant_mature"] = int(r["infant_mature"])
LV = [i / 7 for i in range(8)]
def sel(c, s, M=300): return [r for r in R if r["cond"] == c and abs(r["s"] - round(s, 4)) < 1e-6 and r["M"] == M]
def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=n, pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])
def mat(c, s, M=300): x = sel(c, s, M); return prop(sum(r["infant_mature"] for r in x), len(x))
def par(c, s, M=300): x = sel(c, s, M); return prop(sum(int(r["parent_alive_800"]) for r in x), len(x))
fx = lambda a, b: fisher_exact([[a["k"], a["n"] - a["k"]], [b["k"], b["n"] - b["k"]]])[1]
out, L = {}, []
def family(name, items):
    ps = [fx(a, b) for _, a, b in items]; hs = holm(ps); res = []
    L.append(f"\n== {name}")
    for (lab, a, b), p, h in zip(items, ps, hs):
        res.append(dict(cmp=lab, A=a, B=b, p=p, p_holm=h))
        L.append(f"{lab:28s} {a['k']:3d}/{a['n']} {a['pct']:5.1f}% {str(a['ci']):14s} vs {b['k']:3d}/{b['n']} {b['pct']:5.1f}% "
                 f"{str(b['ci']):14s} p={p:.3g} Holm={h:.3g}")
    out[name] = res
CMP = [("KIN", "ALONE"), ("KIN", "UNCOUPLED"), ("KIN", "NOKIN"), ("KIN", "KIN_SCRAMBLED"), ("KIN", "KIN_DELAYED"),
       ("KIN", "KIN_NOSELF"), ("UNCOUPLED", "ALONE")]
family("PRIMARY: infant survival to maturity (step 300), s = 2/7", [(f"{a} vs {b}", mat(a, 2/7), mat(b, 2/7)) for a, b in CMP])
family("SECONDARY: infant survival to maturity, s = 0", [(f"{a} vs {b}", mat(a, 0.0), mat(b, 0.0)) for a, b in CMP])
family("SECONDARY: parent survival to step 800 (cost)", [(f"KIN vs UNCOUPLED, s={s:.2f}", par("KIN", s), par("UNCOUPLED", s)) for s in (0.0, 2/7)])
family("SECONDARY: KIN vs ALONE at each dial level", [(f"s={s:.3f}", mat("KIN", s), mat("ALONE", s)) for s in LV])
family("SECONDARY: maturation speed (s = 2/7), KIN vs ALONE", [(f"M={M}", mat("KIN", 2/7, M), mat("ALONE", 2/7, M)) for M in (150, 600)])
L.append("  (M=300: see dial level s=0.286)")
# descriptive per condition
L.append("\n== Descriptive (M=300 unless noted): infant maturity | infant alive 800 | parent alive 800 | parent energy given (mean) | gives (to needy) failed | help-moves (closer)")
desc = []
keys = [(c, s, 300) for s in LV for c in ("ALONE", "KIN")] + [(c, s, 300) for s in (0.0, 2/7) for c in
        ("UNCOUPLED", "NOKIN", "KIN_SCRAMBLED", "KIN_DELAYED", "KIN_NOSELF")] + [(c, 2/7, M) for M in (150, 600) for c in ("ALONE", "KIN")]
for c, s, M in keys:
    x = sel(c, s, M); m = mat(c, s, M); a8 = prop(sum(int(r["infant_alive_800"]) for r in x), len(x))
    d = dict(cond=c, s=round(s, 3), M=M, maturity=m, infant_alive_800=a8,
             per_profile={p: sum(r["infant_mature"] for r in x if r["profile"] == p) for p in ("Scout", "Guardian", "Buddy")})
    line = f"{c:14s} s={s:.3f} M={M:3d} | mature {m['k']:3d}/180 {m['pct']:5.1f}% {str(m['ci']):14s} S/G/B {d['per_profile']['Scout']:2d}/{d['per_profile']['Guardian']:2d}/{d['per_profile']['Buddy']:2d} | alive800 {a8['k']:3d}"
    if c != "ALONE":
        pa = par(c, s, M); g = lambda k: sum(float(r[k]) for r in x)
        d.update(parent_alive_800=pa, parent_energy_given_mean=g("parent_energy_given") / len(x), gives=int(g("gives")),
                 needy_gives=int(g("needy_gives")), failed_gives=int(g("failed_gives")), help_moves=int(g("help_moves")),
                 help_moves_closer=int(g("help_moves_closer")), families_with_give=sum(float(r["gives"]) > 0 for r in x))
        line += (f" | parent800 {pa['k']:3d} {pa['pct']:5.1f}% | given {d['parent_energy_given_mean']:.3f} | gives {d['gives']} "
                 f"({d['needy_gives']}) failed {d['failed_gives']}, fam w/ give {d['families_with_give']} | help-moves {d['help_moves']} ({d['help_moves_closer']})")
    desc.append(d); L.append(line)
out["descriptive"] = desc
# dial vs cliff
rng = np.random.default_rng(19); c = np.array(LV); fits = {}
L.append("\n== Dial vs cliff (infant maturity vs self-regulation at birth; 8 levels x 180)")
for cond in ("ALONE", "KIN"):
    Y = [np.array([r["infant_mature"] for r in sel(cond, s)], float) for s in LV]
    y = np.array([v.mean() for v in Y]); se = np.maximum(np.sqrt(y * (1 - y) / 180), 0.01)
    f = fit_all(c, y, se); dbic = f["lin"]["bic"] - f["logi"]["bic"]
    ws = []
    for _ in range(1000):
        yb = np.array([rng.choice(v, len(v)).mean() for v in Y]); sb = np.maximum(np.sqrt(yb * (1 - yb) / 180), 0.01)
        ws.append(fit_all(c, yb, sb)["logi"]["w"])
    wlo, whi = np.percentile(ws, [2.5, 97.5]); rise = y.max() - y.min()
    jumps = np.diff(y); stair = float(jumps.max() / (y[-1] - y[0])) if y[-1] - y[0] > 0 else float("nan")
    verdict = "FLAT" if rise < 0.10 else classify(dbic, wlo, whi, f["logi"]["w"])
    fits[cond] = dict(y=y.tolist(), lin=f["lin"]["par"].tolist(), logi=f["logi"]["par"].tolist(), c0=f["logi"]["c0"],
                      w=f["logi"]["w"], w_ci=[float(wlo), float(whi)], dbic_lin_minus_logi=float(dbic),
                      dbic_lin_minus_step=float(f["lin"]["bic"] - f["step"]["bic"]), step_c0=f["step"]["c0"],
                      largest_adjacent_jump_share=stair, total_rise=float(rise), verdict=verdict)
    L.append(f"{cond:6s} y% = {[round(float(100*v),1) for v in y]}")
    L.append(f"       logistic c0={f['logi']['c0']:.3f} width w={f['logi']['w']:.3f} [95% CI {wlo:.3f}-{whi:.3f}] | "
             f"BIC(lin)-BIC(logi)={dbic:.1f}, BIC(lin)-BIC(step)={f['lin']['bic']-f['step']['bic']:.1f} (step at {f['step']['c0']:.3f}) | "
             f"largest adjacent jump = {100*stair:.0f}% of total rise | VERDICT {verdict}")
diff = np.array(fits["KIN"]["y"]) - np.array(fits["ALONE"]["y"])
L.append(f"KIN - ALONE (points): {[round(float(100*v),1) for v in diff]}")
out["fits"] = fits; out["kin_minus_alone"] = diff.tolist()
json.dump(out, open("../results/stats_test19.json", "w"), indent=1, default=float)
open("../results/results_table.txt", "w").write("TEST 19 PARENT-INFANT (seeds 4001-4060 x 3 temperaments; changing world)\n" + "\n".join(L) + "\n")
print("\n".join(L))
