"""Test 27 analysis, per brain: the Test 18 families (Fisher exact two-sided, Holm within family, Wilson CIs)."""
import csv, json
import numpy as np
from scipy.stats import fisher_exact, binomtest
from statsmodels_free import wilson, holm
R = list(csv.DictReader(open("../data/raw_pairs.csv")))
for r in R:
    for k, v in r.items():
        if k not in ("brain", "world", "cond", "model", "A_death", "B_death"):
            r[k] = float(v)
CONDS = ["SOLO", "SOLO_NOSELF", "ONE_WAY", "TWO_WAY", "TWO_WAY_NOSELF", "TWO_WAY_SCRAMBLED", "TWO_WAY_DELAYED"]
FAM = [("TWO_WAY", "SOLO", "P1"), ("ONE_WAY", "SOLO", "P2"), ("TWO_WAY", "TWO_WAY_NOSELF", "P4"),
       ("TWO_WAY", "TWO_WAY_SCRAMBLED", "P3a"), ("TWO_WAY", "TWO_WAY_DELAYED", "P3b"), ("SOLO", "SOLO_NOSELF", "self-model alone")]
orig = json.load(open("../../test18-weloop/results/stats_test18.json"))
OP = orig["PRIMARY: pair survival, changing world (n=180 pairs)"]
def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=n, pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])
fx = lambda a, b: fisher_exact([[a["k"], a["n"] - a["k"]], [b["k"], b["n"] - b["k"]]])[1]
out, Lines = {"original_primary": OP}, []
for brain in ("A", "B"):
    sel = lambda w, c: [r for r in R if r["brain"] == brain and r["world"] == w and r["cond"] == c]
    pair = lambda w, c: prop(sum(r["pair_survived"] for r in sel(w, c)), len(sel(w, c)))
    indiv = lambda w, c: prop(sum(r["A_survived"] + r["B_survived"] for r in sel(w, c)), 2 * len(sel(w, c)))
    gave = lambda w, c: prop(sum((r["A_gives"] + r["B_gives"]) > 0 for r in sel(w, c)), len(sel(w, c)))
    ob = out[brain] = {}
    def family(name, f, w, pairs):
        ps = [fx(f(w, a), f(w, b)) for a, b, *_ in pairs]; hs = holm(ps); res = []
        Lines.append(f"\n== Brain {brain} - {name}")
        for (a, b, *lab), p, h in zip(pairs, ps, hs):
            A, B = f(w, a), f(w, b)
            res.append(dict(a=a, b=b, label=lab[0] if lab else "", A=A, B=B, p=p, p_holm=h))
            Lines.append(f"{(lab[0] if lab else ''):16s} {a:18s} {A['k']:3d}/{A['n']} {A['pct']:5.1f}% {str(A['ci']):14s} vs "
                         f"{b:18s} {B['k']:3d}/{B['n']} {B['pct']:5.1f}% {str(B['ci']):14s} p={p:.3g} Holm={h:.3g}")
        ob[name] = res
    family("PRIMARY: pair survival, changing world", pair, "survivable", FAM)
    family("SECONDARY: individual survival, changing world (approx.)", indiv, "survivable", FAM)
    family("SECONDARY: pair survival, static world", pair, "hard", FAM)
    family("SECONDARY: pairs with >=1 successful give, changing world", gave, "survivable",
           [("TWO_WAY", "TWO_WAY_SCRAMBLED"), ("TWO_WAY", "TWO_WAY_DELAYED"), ("TWO_WAY", "TWO_WAY_NOSELF"), ("ONE_WAY", "TWO_WAY")])
    Lines.append(f"\n== Brain {brain} - descriptive (changing world unless noted)")
    desc = []
    for w in ("survivable", "hard"):
        for c in CONDS:
            s = sel(w, c)
            g = np.array([(r[f"{t}_gives"], r[f"{t}_needy_gives"], r[f"{t}_failed_gives"], r[f"{t}_help_moves"],
                           r[f"{t}_help_moves_closer"], r[f"{t}_partner_food_eats"], r[f"{t}_V_share"], r[f"{t}_eats"]) for r in s for t in "AB"])
            d = dict(world=w, cond=c, pair=pair(w, c), indiv=indiv(w, c), pairs_with_give=gave(w, c),
                     gives=int(g[:, 0].sum()), needy_gives=int(g[:, 1].sum()), failed_gives=int(g[:, 2].sum()),
                     help_moves=int(g[:, 3].sum()), help_moves_closer=int(g[:, 4].sum()),
                     partner_food_eats=int(g[:, 5].sum()), mean_V_share=float(g[:, 6].mean()), meals=int(g[:, 7].sum()))
            desc.append(d)
            Lines.append(f"{w:10s} {c:18s} pair {d['pair']['k']:3d}/{d['pair']['n']} {d['pair']['pct']:5.1f}% {str(d['pair']['ci']):14s} "
                         f"indiv {d['indiv']['pct']:5.1f}% | gives {d['gives']} (needy {d['needy_gives']}, failed {d['failed_gives']}), "
                         f"pairs w/ give {d['pairs_with_give']['k']}, help-moves {d['help_moves']} (closer {d['help_moves_closer']}), "
                         f"partner-food eats {d['partner_food_eats']}")
    ob["descriptive"] = desc
    s = sel("survivable", "ONE_WAY"); a = prop(sum(r["A_survived"] for r in s), len(s)); b = prop(sum(r["B_survived"] for r in s), len(s))
    ob["oneway"] = dict(A=a, B=b, p=fx(a, b))
    Lines.append(f"ONE_WAY includer A {a['k']}/{a['n']} vs non-includer B {b['k']}/{b['n']}  Fisher p={fx(a, b):.3g}")
    rng = np.random.default_rng(27)
    U = {c: {r["seed"]: r["pair_survived"] for r in sel("survivable", c)} for c in ["TWO_WAY", "TWO_WAY_NOSELF", "SOLO", "SOLO_NOSELF"]}
    keys = list(U["SOLO"]); arr = {c: np.array([U[c][k] for k in keys]) for c in U}
    f_ = lambda i: (arr["TWO_WAY"][i].mean() - arr["TWO_WAY_NOSELF"][i].mean()) - (arr["SOLO"][i].mean() - arr["SOLO_NOSELF"][i].mean())
    est = f_(np.arange(len(keys))); bs = [f_(rng.integers(0, len(keys), len(keys))) for _ in range(2000)]
    ci = np.percentile(bs, [2.5, 97.5])
    ob["selfmodel_interaction"] = dict(est=100 * est, ci=[100 * ci[0], 100 * ci[1]])
    Lines.append(f"Self-model interaction: {100*est:+.1f} pts [{100*ci[0]:+.1f}, {100*ci[1]:+.1f}]")

# replication table: original outcome = significant (Holm<0.05) or not, and direction
Lines.append("\n== REPLICATION vs Test 18 (primary family, pair survival, changing world)")
Lines.append(f"{'Hypothesis':16s} {'Comparison':32s} {'Original (T18)':30s} {'Brain A':34s} {'Brain B':34s}")
rep = []
for i, (a, b, lab) in enumerate(FAM):
    o = OP[i]; osig = o["p_holm"] < 0.05
    row = dict(label=lab, comparison=f"{a} vs {b}", original=dict(A=o["A"]["pct"], B=o["B"]["pct"], p_holm=o["p_holm"], sig=osig))
    cells = [f"{o['A']['pct']:.1f} vs {o['B']['pct']:.1f}, Holm {o['p_holm']:.2g} {'sig' if osig else 'n.s.'}"]
    for brain in ("A", "B"):
        x = out[brain]["PRIMARY: pair survival, changing world"][i]; sig = x["p_holm"] < 0.05
        same = (sig == osig) and (not sig or (x["A"]["pct"] > x["B"]["pct"]) == (o["A"]["pct"] > o["B"]["pct"]))
        verdict = "replicated" if same else ("NEW: significant" if sig else "not replicated")
        row[brain] = dict(A=x["A"]["pct"], B=x["B"]["pct"], p_holm=x["p_holm"], sig=sig, verdict=verdict)
        cells.append(f"{x['A']['pct']:.1f} vs {x['B']['pct']:.1f}, Holm {x['p_holm']:.2g} -> {verdict}")
    rep.append(row)
    Lines.append(f"{lab:16s} {a + ' vs ' + b:32s} {cells[0]:30s} {cells[1]:34s} {cells[2]:34s}")
out["replication"] = rep
json.dump(out, open("../results/stats_test27.json", "w"), indent=1, default=float)
txt = "TEST 27 WE-LOOP WITH NEW BRAINS (changing world seeds 27001-27300, n=300 pairs per arm; static world seeds 27001-27150)\n" + "\n".join(Lines) + "\n"
open("../results/results_table.txt", "w").write(txt); print(txt)
