"""Test 26 analysis: Wilson CIs, two-sided Fisher exact vs FULL, Holm over the 9 ablations per brain (per family)."""
import csv, json
from collections import defaultdict
from scipy.stats import fisher_exact
from statsmodels_free import wilson, holm

ORDER = ["OPEN", "NO_ENERGY_SENSE", "NO_MEMORY", "NO_DAMAGE_SENSE", "NO_PREDICT", "NO_SELF", "NO_FEEL",
         "NO_REPLAY", "NO_REPAIR"]
LABEL = {"OPEN": "Closed loop", "NO_ENERGY_SENSE": "Energy sense", "NO_MEMORY": "Place memory",
         "NO_DAMAGE_SENSE": "Damage sense", "NO_PREDICT": "Prediction", "NO_SELF": "Self-model",
         "NO_FEEL": "Feelings", "NO_REPLAY": "Sleep replay", "NO_REPAIR": "Repair rule"}
ESSENTIAL = {"OPEN", "NO_ENERGY_SENSE", "NO_MEMORY"}
BRAIN_NAME = {"A": "Brain A: evolved recurrent network", "B": "Brain B: reinforcement (TD) learner"}

rows = list(csv.DictReader(open("../data/raw_trials.csv")))
cell = defaultdict(list)
for r in rows:
    cell[(r["brain"], r["group"], r["cond"])].append(r)


def S(key):
    rs = cell[key]; k = sum(int(r["survived"]) for r in rs); n = len(rs)
    lo, hi = wilson(k, n)
    return dict(k=k, n=n, pct=100 * k / n, lo=100 * lo, hi=100 * hi,
                life=sum(int(r["life_steps"]) for r in rs) / n)


orig = {t["cond"]: t for t in json.load(open("../../tests16-17/results/stats_tests16_17.json"))["test17"]}
out = dict(families={}, original={})
for c in ORDER:
    t = orig[c]
    k, n = map(int, t["surv"].split("/"))
    out["original"][c] = dict(k=k, n=n, pct=t["pct"], ci=t["ci"], p=t["p_vs_full"], p_holm=t["p_vs_full_holm"],
                              essential=(t["p_vs_full_holm"] < 0.05 and t["pct"] < 34.4))
out["original"]["FULL"] = dict(k=62, n=180, pct=34.4, ci=[27.9, 41.6])

lines = ["TEST 26 - DIFFERENT BRAINS (confirmatory seeds 26101-26340; n=240 per condition; survival = alive at life step 800)",
         "Two-sided Fisher exact vs the same brain's FULL (primary, all pillars, nothing removed); Holm over 9 per family.", ""]
R = S(("REACTIVE", "baseline", "REACTIVE"))
lines.append(f"Reference: original REACTIVE forager on the same seeds {R['k']}/{R['n']} ({R['pct']:.1f}%, {R['lo']:.1f}-{R['hi']:.1f})")
out["reactive"] = R
for brain in ("A", "B"):
    F = S((brain, "primary", "FULL"))
    for group in ("primary", "secondary"):
        fam = []
        for c in ORDER:
            X = S((brain, group, c))
            p = fisher_exact([[X["k"], X["n"] - X["k"]], [F["k"], F["n"] - F["k"]]])[1]
            fam.append(dict(cond=c, pillar=LABEL[c], **X, p=p))
        hs = holm([f["p"] for f in fam])
        for f, h in zip(fam, hs):
            f["p_holm"] = h
            sig = h < 0.05
            f["effect"] = ("lower" if f["pct"] < F["pct"] else "higher") if sig else "none"
            o = out["original"][f["cond"]]
            ess_orig = f["cond"] in ESSENTIAL
            if ess_orig:
                f["vs_original"] = "replicated" if f["effect"] == "lower" else "NOT replicated"
            else:
                f["vs_original"] = "replicated" if f["effect"] == "none" else (
                    "NEW EFFECT (removal hurts)" if f["effect"] == "lower" else "NEW EFFECT (removal helps)")
            f["diff_pts"] = f["pct"] - F["pct"]
        out["families"][f"{brain}_{group}"] = dict(full=F, rows=fam)
        lines.append("")
        lines.append(f"== {BRAIN_NAME[brain]} - {group.upper()}"
                     + (" (trained/evolved with all pillars; pillar removed at test)" if group == "primary"
                        else " (trained/evolved WITHOUT the pillar; exploratory-secondary)"))
        lines.append(f"   FULL {F['k']}/{F['n']} = {F['pct']:.1f}% [{F['lo']:.1f}-{F['hi']:.1f}]  mean life {F['life']:.0f}")
        for f in fam:
            lines.append(f"   {f['pillar']:13s} off {f['k']:3d}/{f['n']} = {f['pct']:5.1f}% [{f['lo']:4.1f}-{f['hi']:4.1f}]"
                         f"  diff {f['diff_pts']:+6.1f} pts  p={f['p']:.3g}  Holm p={f['p_holm']:.3g}  "
                         f"life {f['life']:5.0f}  -> {f['vs_original']}")

# pillar x brain comparison table
lines += ["", "== PILLAR-BY-PILLAR: original brain (Test 17) vs new brains (primary families)",
          f"{'Pillar':14s} {'Original (T17)':22s} {'Brain A (evolved RNN)':34s} {'Brain B (TD learner)':34s}"]
for c in ORDER:
    o = out["original"][c]
    cells = [f"{o['pct']:4.1f}% {'ESSENTIAL' if o['essential'] else 'no effect'}"]
    for brain in ("A", "B"):
        f = next(x for x in out["families"][f"{brain}_primary"]["rows"] if x["cond"] == c)
        cells.append(f"{f['pct']:4.1f}% (Holm p={f['p_holm']:.2g}) {f['vs_original']}")
    lines.append(f"{LABEL[c]:14s} {cells[0]:22s} {cells[1]:34s} {cells[2]:34s}")
lines.append(f"{'FULL':14s} {'34.4%':22s} {out['families']['A_primary']['full']['pct']:.1f}%{'':29s} {out['families']['B_primary']['full']['pct']:.1f}%")

# pre-registered verdict
verdict = {}
for brain in ("A", "B"):
    rows_ = out["families"][f"{brain}_primary"]["rows"]
    ok = all((r["effect"] == "lower") if r["cond"] in ESSENTIAL else (r["effect"] == "none") for r in rows_)
    verdict[brain] = ok
out["prediction_confirmed"] = verdict
lines += ["", "== PRE-REGISTERED PREDICTION (all 9 pillars match the original pattern, primary family)"]
for b in ("A", "B"):
    lines.append(f"   {BRAIN_NAME[b]}: {'CONFIRMED' if verdict[b] else 'NOT fully confirmed'}")
open("../results/results_table.txt", "w").write("\n".join(lines) + "\n")
json.dump(out, open("../results/stats_test26.json", "w"), indent=1, default=float)
with open("../results/results_by_condition.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["brain", "group", "pillar_removed", "survived", "n", "pct", "ci_lo", "ci_hi",
                                     "mean_life", "p_vs_full", "p_holm", "effect", "vs_original"])
    for key, fam in out["families"].items():
        b, g = key.split("_"); F = fam["full"]
        w.writerow([b, g, "none (FULL)", F["k"], F["n"], round(F["pct"], 1), round(F["lo"], 1), round(F["hi"], 1),
                    round(F["life"], 1), "", "", "", ""])
        for f in fam["rows"]:
            w.writerow([b, g, f["pillar"], f["k"], f["n"], round(f["pct"], 1), round(f["lo"], 1), round(f["hi"], 1),
                        round(f["life"], 1), f"{f['p']:.3g}", f"{f['p_holm']:.3g}", f["effect"], f["vs_original"]])
print("\n".join(lines))
