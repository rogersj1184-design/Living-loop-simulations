import csv, json
import numpy as np
from scipy.stats import fisher_exact, binomtest
from statsmodels_free import wilson, holm
R = list(csv.DictReader(open("../data/raw_pairs.csv")))
for r in R:
    for k, v in r.items():
        if k not in ("world", "cond", "profile", "A_death", "B_death"):
            r[k] = float(v)
CONDS = ["SOLO", "SOLO_NOSELF", "ONE_WAY", "TWO_WAY", "TWO_WAY_NOSELF", "TWO_WAY_SCRAMBLED", "TWO_WAY_DELAYED"]
sel = lambda w, c, p=None: [r for r in R if r["world"] == w and r["cond"] == c and (p is None or r["profile"] == p)]
def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=n, pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])
def pair(w, c, p=None):
    s = sel(w, c, p); return prop(sum(r["pair_survived"] for r in s), len(s))
def indiv(w, c, p=None):
    s = sel(w, c, p); return prop(sum(r["A_survived"] + r["B_survived"] for r in s), 2 * len(s))
def gave(w, c):
    s = sel(w, c); return prop(sum((r["A_gives"] + r["B_gives"]) > 0 for r in s), len(s))
fx = lambda a, b: fisher_exact([[a["k"], a["n"] - a["k"]], [b["k"], b["n"] - b["k"]]])[1]
FAM = [("TWO_WAY", "SOLO"), ("ONE_WAY", "SOLO"), ("TWO_WAY", "TWO_WAY_NOSELF"), ("TWO_WAY", "TWO_WAY_SCRAMBLED"),
       ("TWO_WAY", "TWO_WAY_DELAYED"), ("SOLO", "SOLO_NOSELF")]
out, L = {}, []
def family(name, f, w, pairs):
    ps = [fx(f(w, a), f(w, b)) for a, b in pairs]; hs = holm(ps); res = []
    L.append(f"\n== {name}")
    for (a, b), p, h in zip(pairs, ps, hs):
        A, B = f(w, a), f(w, b)
        res.append(dict(a=a, b=b, A=A, B=B, p=p, p_holm=h))
        L.append(f"{a:18s} {A['k']:3d}/{A['n']} {A['pct']:5.1f}% {str(A['ci']):14s} vs {b:18s} {B['k']:3d}/{B['n']} "
                 f"{B['pct']:5.1f}% {str(B['ci']):14s} p={p:.3g} Holm={h:.3g}")
    out[name] = res
family("PRIMARY: pair survival, changing world (n=180 pairs)", pair, "survivable", FAM)
family("SECONDARY: individual survival, changing world (n=360; approx., pairs not independent)", indiv, "survivable", FAM)
family("SECONDARY: pair survival, static world", pair, "hard", FAM)
family("SECONDARY: pairs with >=1 successful give, changing world", gave, "survivable",
       [("TWO_WAY", "TWO_WAY_SCRAMBLED"), ("TWO_WAY", "TWO_WAY_DELAYED"), ("TWO_WAY", "TWO_WAY_NOSELF"), ("ONE_WAY", "TWO_WAY")])
# descriptive table
L.append("\n== Descriptive (per world x condition, pooled; per-profile pair survival S/G/B)")
desc = []
for w in ("survivable", "hard"):
    for c in CONDS:
        s = sel(w, c); n = len(s)
        cr = [(r[f"{t}_gives"], r[f"{t}_needy_gives"], r[f"{t}_failed_gives"], r[f"{t}_help_moves"],
               r[f"{t}_help_moves_closer"], r[f"{t}_partner_food_eats"], r[f"{t}_V_share"], r[f"{t}_help_decisions"])
              for r in s for t in "AB"]
        g = np.array(cr)
        d = dict(world=w, cond=c, pair=pair(w, c), indiv=indiv(w, c),
                 per_profile_pair={p: pair(w, c, p)["k"] for p in W_P} if (W_P := ["Scout", "Guardian", "Buddy"]) else {},
                 pairs_with_give=gave(w, c), gives=int(g[:, 0].sum()), needy_gives=int(g[:, 1].sum()),
                 failed_gives=int(g[:, 2].sum()), help_moves=int(g[:, 3].sum()), help_moves_closer=int(g[:, 4].sum()),
                 partner_food_eats=int(g[:, 5].sum()), mean_V_share=float(g[:, 6].mean()), help_decisions=int(g[:, 7].sum()),
                 mean_life=round(float(np.mean([r["A_life_steps"] for r in s] + [r["B_life_steps"] for r in s])), 1))
        desc.append(d)
        L.append(f"{w:10s} {c:18s} pair {d['pair']['k']:3d}/180 {d['pair']['pct']:5.1f}% {str(d['pair']['ci']):14s} "
                 f"S/G/B {d['per_profile_pair']['Scout']:2d}/{d['per_profile_pair']['Guardian']:2d}/{d['per_profile_pair']['Buddy']:2d} | "
                 f"indiv {d['indiv']['k']:3d}/360 {d['indiv']['pct']:5.1f}% {str(d['indiv']['ci']):14s} | life {d['mean_life']:5.1f} | "
                 f"gives {d['gives']} (needy {d['needy_gives']}, failed {d['failed_gives']}), pairs w/ give {d['pairs_with_give']['k']}, "
                 f"help-moves {d['help_moves']} (closer {d['help_moves_closer']}), partner-food eats {d['partner_food_eats']}")
out["descriptive"] = desc
# ONE_WAY A vs B
L.append("\n== ONE_WAY: includer A vs non-includer B (individual survival)")
for w in ("survivable", "hard"):
    s = sel(w, "ONE_WAY"); a = prop(sum(r["A_survived"] for r in s), len(s)); b = prop(sum(r["B_survived"] for r in s), len(s))
    n10 = sum(r["A_survived"] == 1 and r["B_survived"] == 0 for r in s); n01 = sum(r["A_survived"] == 0 and r["B_survived"] == 1 for r in s)
    pm = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
    out[f"oneway_{w}"] = dict(A=a, B=b, p_fisher=fx(a, b), discordant=[n10, n01], p_mcnemar_exploratory=pm)
    L.append(f"{w:10s} A {a['k']}/{a['n']} {a['ci']} vs B {b['k']}/{b['n']} {b['ci']}  Fisher p={fx(a, b):.3g}; "
             f"discordant A-only {n10} / B-only {n01}, exact McNemar p={pm:.3g} (exploratory)")
# self-model interaction bootstrap
rng = np.random.default_rng(18)
def units(c): return {(r["profile"], r["seed"]): r["pair_survived"] for r in sel("survivable", c)}
U = {c: units(c) for c in ["TWO_WAY", "TWO_WAY_NOSELF", "SOLO", "SOLO_NOSELF"]}
keys = list(U["SOLO"]); arr = {c: np.array([U[c][k] for k in keys]) for c in U}
est = (arr["TWO_WAY"].mean() - arr["TWO_WAY_NOSELF"].mean()) - (arr["SOLO"].mean() - arr["SOLO_NOSELF"].mean())
bs = []
for _ in range(2000):
    i = rng.integers(0, len(keys), len(keys))
    bs.append((arr["TWO_WAY"][i].mean() - arr["TWO_WAY_NOSELF"][i].mean()) - (arr["SOLO"][i].mean() - arr["SOLO_NOSELF"][i].mean()))
ci = np.percentile(bs, [2.5, 97.5])
out["selfmodel_interaction"] = dict(estimate_pct_points=100 * est, ci95=[100 * ci[0], 100 * ci[1]])
L.append(f"\n== Self-model interaction (pair survival, changing): (TWO_WAY-NOSELF) - (SOLO-SOLO_NOSELF) = "
         f"{100*est:+.1f} pts, 95% bootstrap CI [{100*ci[0]:+.1f}, {100*ci[1]:+.1f}]")
json.dump(out, open("../results/stats_test18.json", "w"), indent=1, default=float)
open("../results/results_table.txt", "w").write("TEST 18 WE-LOOP (seeds 3001-3060 x 3 temperaments; pairs of same temperament)\n" + "\n".join(L) + "\n")
print("\n".join(L))
