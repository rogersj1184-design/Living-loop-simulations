"""Tests 16-17 analysis: survival counts, Wilson 95% CIs, two-sided Fisher exact, Holm, classification."""
import csv, json
import numpy as np
from scipy.stats import fisher_exact
from statsmodels_free import wilson  # local helper below
from statsmodels_free import holm
rows = list(csv.DictReader(open("../data/raw_trials.csv")))
for r in rows:
    r["survived"] = int(r["survived"]); r["life_steps"] = int(r["life_steps"])
def sel(world, cond, prof=None):
    return [r for r in rows if r["world"] == world and r["cond"] == cond and (prof is None or r["profile"] == prof)]
def summ(world, cond, prof=None):
    s = sel(world, cond, prof); k = sum(r["survived"] for r in s); n = len(s); lo, hi = wilson(k, n)
    return dict(world=world, cond=cond, profile=prof or ("pooled" if cond not in ("RANDOM", "REACTIVE") else "-"),
                k=k, n=n, pct=100 * k / n, ci_lo=100 * lo, ci_hi=100 * hi,
                mean_life=float(np.mean([r["life_steps"] for r in s])))
def fisher(a, b):
    return fisher_exact([[a["k"], a["n"] - a["k"]], [b["k"], b["n"] - b["k"]]])[1]

# ---- descriptive table
table = []
CONDS = ["FULL", "OPEN", "NO_FEEL", "NO_SELF", "NO_BODY_SENSE", "NO_ENERGY_SENSE", "NO_DAMAGE_SENSE", "NO_PREDICT",
         "NO_REPLAY", "NO_MEMORY", "NO_REPAIR"]
for world, conds in (("survivable", CONDS), ("hard", ["FULL", "OPEN"])):
    for c in conds:
        for p in ("Scout", "Guardian", "Buddy", None):
            table.append(summ(world, c, p))
    for b in ("REACTIVE", "RANDOM"):
        table.append(summ(world, b))
with open("../results/results_by_condition.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(table[0])); w.writeheader()
    for t in table: w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in t.items()})

# ---- Test 16 family
S = lambda *a: summ(*a)
fam16 = [
    ("FULL vs OPEN (changing world, pooled)", S("survivable", "FULL"), S("survivable", "OPEN")),
    ("FULL vs OPEN (static world, pooled)", S("hard", "FULL"), S("hard", "OPEN")),
    ("FULL vs REACTIVE baseline (changing world)", S("survivable", "FULL"), S("survivable", "REACTIVE")),
    ("FULL vs RANDOM baseline (changing world)", S("survivable", "FULL"), S("survivable", "RANDOM")),
    ("FULL vs REACTIVE baseline (static world)", S("hard", "FULL"), S("hard", "REACTIVE")),
    ("FULL vs RANDOM baseline (static world)", S("hard", "FULL"), S("hard", "RANDOM")),
    ("FULL vs NO_FEEL (changing, pooled)", S("survivable", "FULL"), S("survivable", "NO_FEEL")),
    ("FULL vs NO_SELF (changing, pooled)", S("survivable", "FULL"), S("survivable", "NO_SELF")),
    ("Buddy FULL vs Buddy NO_FEEL (changing)", S("survivable", "FULL", "Buddy"), S("survivable", "NO_FEEL", "Buddy")),
    ("Buddy FULL vs Buddy NO_SELF (changing)", S("survivable", "FULL", "Buddy"), S("survivable", "NO_SELF", "Buddy")),
]
p16 = [fisher(a, b) for _, a, b in fam16]; h16 = holm(p16)
out = {"test16": [], "test17": []}
for (name, a, b), p, h in zip(fam16, p16, h16):
    out["test16"].append(dict(comparison=name, a=f"{a['k']}/{a['n']}", a_ci=[round(a['ci_lo'], 1), round(a['ci_hi'], 1)],
                              b=f"{b['k']}/{b['n']}", b_ci=[round(b['ci_lo'], 1), round(b['ci_hi'], 1)], p=p, p_holm=h))
# ---- Test 17 family
ABL = [("P1 body gauges off", "NO_BODY_SENSE"), ("P1a energy gauge off", "NO_ENERGY_SENSE"),
       ("P1b damage gauge off", "NO_DAMAGE_SENSE"), ("P2 prediction not used", "NO_PREDICT"),
       ("P3 self-model off", "NO_SELF"), ("P4 feelings off", "NO_FEEL"), ("P5a sleep replay off", "NO_REPLAY"),
       ("P5b place memory off", "NO_MEMORY"), ("P6 loop opened", "OPEN"), ("Repair rule off", "NO_REPAIR")]
F = S("survivable", "FULL"); R = S("survivable", "REACTIVE")
pF = [fisher(S("survivable", c), F) for _, c in ABL]; pR = [fisher(S("survivable", c), R) for _, c in ABL]
hF, hR = holm(pF), holm(pR)
for (lab, c), a, b, ha, hb in zip(ABL, pF, pR, hF, hR):
    x = S("survivable", c)
    below = ha < 0.05 and x["pct"] < F["pct"]; above = ha < 0.05 and x["pct"] > F["pct"]
    over_base = hb < 0.05 and x["pct"] > R["pct"]
    cls = ("HURTS (removal improved survival)" if above else "ESSENTIAL" if below and not over_base
           else "HELPS" if below else "NO DETECTABLE EFFECT")
    out["test17"].append(dict(pillar=lab, cond=c, surv=f"{x['k']}/{x['n']}", pct=round(x["pct"], 1),
                              ci=[round(x['ci_lo'], 1), round(x['ci_hi'], 1)], mean_life=round(x["mean_life"], 1),
                              p_vs_full=a, p_vs_full_holm=ha, p_vs_reactive=b, p_vs_reactive_holm=hb, verdict=cls,
                              per_profile={p: S("survivable", c, p)["k"] for p in ("Scout", "Guardian", "Buddy")}))
out["reference"] = dict(FULL=f"{F['k']}/{F['n']}", FULL_ci=[round(F['ci_lo'], 1), round(F['ci_hi'], 1)],
                        REACTIVE=f"{R['k']}/{R['n']}", REACTIVE_ci=[round(R['ci_lo'], 1), round(R['ci_hi'], 1)])
json.dump(out, open("../results/stats_tests16_17.json", "w"), indent=1)
# ---- text table
L = []
L.append("TESTS 16-17 (seeds 2001-2060; 60 trials per condition per profile; survival = alive at life step 800)\n")
L.append("== Survival by condition (Wilson 95% CI), mean life steps")
for t in table:
    L.append(f"{t['world']:10s} {t['cond']:16s} {t['profile']:8s} {t['k']:3d}/{t['n']:3d}  {t['pct']:5.1f}% "
             f"[{t['ci_lo']:4.1f}-{t['ci_hi']:4.1f}]  life {t['mean_life']:6.1f}")
L.append("\n== Test 16 confirmatory family (two-sided Fisher exact, Holm over 10)")
for d in out["test16"]:
    L.append(f"{d['comparison']:45s} {d['a']:>7s} {str(d['a_ci']):14s} vs {d['b']:>7s} {str(d['b_ci']):14s} "
             f"p={d['p']:.3g}  Holm p={d['p_holm']:.3g}")
L.append(f"\n== Test 17 single-pillar ablations (changing world). FULL {out['reference']['FULL']} "
         f"{out['reference']['FULL_ci']}; REACTIVE baseline {out['reference']['REACTIVE']} {out['reference']['REACTIVE_ci']}")
for d in out["test17"]:
    L.append(f"{d['pillar']:24s} {d['surv']:>7s} {d['pct']:5.1f}% {str(d['ci']):14s} life {d['mean_life']:6.1f} "
             f"S/G/B {d['per_profile']['Scout']:2d}/{d['per_profile']['Guardian']:2d}/{d['per_profile']['Buddy']:2d} | "
             f"vs FULL Holm p={d['p_vs_full_holm']:.3g} | vs REACTIVE Holm p={d['p_vs_reactive_holm']:.3g} | {d['verdict']}")
open("../results/results_table.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
