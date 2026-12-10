"""Test 28 analysis per brain: Test 19 families + dial fits + the pre-registered self-model checks."""
import csv, json
import numpy as np
from scipy.stats import fisher_exact
from statsmodels_free import wilson, holm
from fits_common import fit_all, classify
R = list(csv.DictReader(open("../data/raw_families.csv")))
for r in R:
    r["s"] = float(r["s"]); r["M"] = int(r["M"]); r["infant_mature"] = int(r["infant_mature"])
LV = [i / 7 for i in range(8)]
prop = lambda k, n: (lambda lo, hi: dict(k=int(k), n=n, pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)]))(*wilson(k, n))
fx = lambda a, b: fisher_exact([[a["k"], a["n"] - a["k"]], [b["k"], b["n"] - b["k"]]])[1]
CMP = [("KIN", "ALONE"), ("KIN", "UNCOUPLED"), ("KIN", "NOKIN"), ("KIN", "KIN_SCRAMBLED"), ("KIN", "KIN_DELAYED"),
       ("KIN", "KIN_NOSELF"), ("UNCOUPLED", "ALONE")]
orig = json.load(open("../../test19-parent-infant/results/stats_test19.json"))
O = orig["PRIMARY: infant survival to maturity (step 300), s = 2/7"]
out, L = {}, []
for brain in "AB":
    sel = lambda c, s, M=300: [r for r in R if r["brain"] == brain and r["cond"] == c and abs(r["s"] - round(s, 4)) < 1e-6 and r["M"] == M]
    mat = lambda c, s, M=300: prop(sum(r["infant_mature"] for r in sel(c, s, M)), len(sel(c, s, M)))
    par = lambda c, s, M=300: prop(sum(int(r["parent_alive_800"]) for r in sel(c, s, M)), len(sel(c, s, M)))
    a8 = lambda c, s, M=300: prop(sum(int(r["infant_alive_800"]) for r in sel(c, s, M)), len(sel(c, s, M)))
    ob = out[brain] = {}
    def family(name, items):
        ps = [fx(a, b) for _, a, b in items]; hs = holm(ps); res = []
        L.append(f"\n== Brain {brain} - {name}")
        for (lab, a, b), p, h in zip(items, ps, hs):
            res.append(dict(cmp=lab, A=a, B=b, p=p, p_holm=h))
            L.append(f"{lab:34s} {a['k']:3d}/{a['n']} {a['pct']:5.1f}% {str(a['ci']):14s} vs {b['k']:3d}/{b['n']} {b['pct']:5.1f}% "
                     f"{str(b['ci']):14s} p={p:.3g} Holm={h:.3g}")
        ob[name] = res
    family("PRIMARY: infant survival to maturity, s = 2/7 (n = 240)", [(f"{a} vs {b}", mat(a, 2/7), mat(b, 2/7)) for a, b in CMP])
    family("SECONDARY: infant survival to maturity, s = 0 (n = 180)", [(f"{a} vs {b}", mat(a, 0.0), mat(b, 0.0)) for a, b in CMP])
    family("SECONDARY: parent survival to step 800 (cost)", [(f"KIN vs UNCOUPLED, s={s:.2f}", par("KIN", s), par("UNCOUPLED", s)) for s in (0.0, 2/7)])
    family("SECONDARY: KIN vs ALONE at each dial level", [(f"s={s:.3f}", mat("KIN", s), mat("ALONE", s)) for s in LV])
    family("SECONDARY: maturation speed (s = 2/7), KIN vs ALONE", [(f"M={M}", mat("KIN", 2/7, M), mat("ALONE", 2/7, M)) for M in (150, 600)])
    family("SECONDARY (Test 27 check): self-model removal (no-self-model vs with)",
           [("ALONE_NOSELF vs ALONE, s=2/7", mat("ALONE_NOSELF", 2/7), mat("ALONE", 2/7)),
            ("ALONE_NOSELF vs ALONE, s=1 (maturity)", mat("ALONE_NOSELF", 1.0), mat("ALONE", 1.0)),
            ("ALONE_NOSELF vs ALONE, s=1 (alive 800)", a8("ALONE_NOSELF", 1.0), a8("ALONE", 1.0)),
            ("KIN_BOTH_NOSELF vs KIN, s=2/7", mat("KIN_BOTH_NOSELF", 2/7), mat("KIN", 2/7)),
            ("KIN_NOSELF vs KIN, s=2/7 (parent only)", mat("KIN_NOSELF", 2/7), mat("KIN", 2/7))])
    # descriptive
    L.append(f"\n== Brain {brain} - descriptive: maturity | alive800 | parent800 | energy given | gives (needy) failed | help-moves (closer) | infant meals")
    desc = []
    keys = [(c, s, 300) for s in LV for c in ("ALONE", "KIN")] + [(c, s, 300) for s in (0.0, 2/7) for c in
            ("UNCOUPLED", "NOKIN", "KIN_SCRAMBLED", "KIN_DELAYED", "KIN_NOSELF")] + [(c, 2/7, M) for M in (150, 600) for c in ("ALONE", "KIN")] + \
           [("ALONE_NOSELF", 2/7, 300), ("ALONE_NOSELF", 1.0, 300), ("KIN_BOTH_NOSELF", 2/7, 300)]
    for c, s, M in keys:
        x = sel(c, s, M); m = mat(c, s, M)
        d = dict(cond=c, s=round(s, 3), M=M, maturity=m, alive800=a8(c, s, M),
                 per_individual={k: sum(r["infant_mature"] for r in x if r["model"].endswith(str(k))) for k in (1, 2, 3)},
                 infant_meals=float(np.mean([int(r["infant_eats"]) for r in x])))
        line = f"{c:16s} s={s:.3f} M={M:3d} | mature {m['k']:3d}/{m['n']} {m['pct']:5.1f}% {str(m['ci']):14s} per-indiv {list(d['per_individual'].values())} | alive800 {d['alive800']['pct']:5.1f}%"
        if x and x[0]["parent_alive_800"] != "":
            g = lambda k: sum(float(r[k]) for r in x)
            d.update(parent800=par(c, s, M), energy_given=g("parent_energy_given") / len(x), gives=int(g("gives")),
                     needy_gives=int(g("needy_gives")), failed_gives=int(g("failed_gives")), help_moves=int(g("help_moves")),
                     help_moves_closer=int(g("help_moves_closer")))
            line += (f" | parent800 {d['parent800']['pct']:5.1f}% | given {d['energy_given']:.3f} | gives {d['gives']} ({d['needy_gives']}) "
                     f"failed {d['failed_gives']} | help-moves {d['help_moves']} ({d['help_moves_closer']})")
        line += f" | meals {d['infant_meals']:.0f}"
        desc.append(d); L.append(line)
    ob["descriptive"] = desc
    # dial fits (Test 19 rule; se and bootstrap use each level's actual n)
    L.append(f"\n== Brain {brain} - DIAL vs CLIFF (infant maturity across s)")
    rng = np.random.default_rng(28); c = np.array(LV); fits = {}
    for cond in ("ALONE", "KIN"):
        Y = [np.array([r["infant_mature"] for r in sel(cond, s)]) for s in LV]
        y = np.array([v.mean() for v in Y]); nn = np.array([len(v) for v in Y])
        se = np.maximum(np.sqrt(y * (1 - y) / nn), 0.01)
        f = fit_all(c, y, se); dbic = f["lin"]["bic"] - f["logi"]["bic"]; ws = []
        for _ in range(1000):
            yb = np.array([rng.choice(v, len(v)).mean() for v in Y]); sb = np.maximum(np.sqrt(yb * (1 - yb) / nn), 0.01)
            ws.append(fit_all(c, yb, sb)["logi"]["w"])
        wlo, whi = np.percentile(ws, [2.5, 97.5]); rise = y.max() - y.min()
        stair = float(np.diff(y).max() / (y[-1] - y[0])) if y[-1] - y[0] > 0 else float("nan")
        verdict = "FLAT" if rise < 0.10 else classify(dbic, wlo, whi, f["logi"]["w"])
        fits[cond] = dict(y=y.tolist(), w=f["logi"]["w"], w_ci=[float(wlo), float(whi)], c0=f["logi"]["c0"],
                          dbic_lin_minus_logi=float(dbic), dbic_lin_minus_step=float(f["lin"]["bic"] - f["step"]["bic"]),
                          largest_adjacent_jump_share=stair, total_rise=float(rise), verdict=verdict)
        L.append(f"{cond:6s} y% = {[round(float(100*v),1) for v in y]}")
        L.append(f"       logistic w={f['logi']['w']:.3f} [95% CI {wlo:.3f}-{whi:.3f}] | BIC(lin)-BIC(logi)={dbic:.1f}, "
                 f"BIC(lin)-BIC(step)={f['lin']['bic']-f['step']['bic']:.1f} | largest jump {100*stair:.0f}% of rise | VERDICT {verdict}")
    ob["fits"] = fits
    ob["kin_minus_alone"] = (np.array(fits["KIN"]["y"]) - np.array(fits["ALONE"]["y"])).tolist()
    L.append(f"KIN - ALONE (points): {[round(float(100*v),1) for v in ob['kin_minus_alone']]}")

# replication table (Test 19 primary family): same significance (and direction if significant) = replicated
L.append("\n== REPLICATION vs Test 19 (primary family, s = 2/7, infant maturity)")
rep = []
for i, (a, b) in enumerate(CMP):
    o = O[i]; osig = o["p_holm"] < 0.05
    row = dict(cmp=f"{a} vs {b}", original=dict(A=o["A"]["pct"], B=o["B"]["pct"], p_holm=o["p_holm"], sig=osig))
    cells = []
    for brain in "AB":
        x = out[brain]["PRIMARY: infant survival to maturity, s = 2/7 (n = 240)"][i]; sig = x["p_holm"] < 0.05
        same = sig == osig and (not sig or (x["A"]["pct"] > x["B"]["pct"]) == (o["A"]["pct"] > o["B"]["pct"]))
        v = "replicated" if same else ("NEW: significant" if sig else "not replicated")
        row[brain] = dict(A=x["A"]["pct"], B=x["B"]["pct"], p_holm=x["p_holm"], verdict=v)
        cells.append(f"{x['A']['pct']:.1f} vs {x['B']['pct']:.1f}, Holm {x['p_holm']:.2g} -> {v}")
    rep.append(row)
    L.append(f"{a + ' vs ' + b:24s} orig {o['A']['pct']:.1f} vs {o['B']['pct']:.1f} Holm {o['p_holm']:.2g} | A: {cells[0]} | B: {cells[1]}")
for brain in "AB":
    L.append(f"Dial (P5) Brain {brain}: ALONE {out[brain]['fits']['ALONE']['verdict']}, KIN {out[brain]['fits']['KIN']['verdict']} "
             f"(original: ALONE SMOOTH, KIN SMOOTH)")
out["replication"] = rep
json.dump(out, open("../results/stats_test28.json", "w"), indent=1, default=float)
txt = "TEST 28 PARENT-INFANT WITH NEW BRAINS (changing world; s=2/7 cells n=240, seeds 28001-28080 x 3 individuals; other cells n=180)\n" + "\n".join(L) + "\n"
open("../results/results_table.txt", "w").write(txt); print(txt)
