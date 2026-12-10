import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fits_common import logi
S = json.load(open("../results/stats_test19.json"))
D = {(d["cond"], d["s"], d["M"]): d for d in S["descriptive"]}
LV = [round(i / 7, 3) for i in range(8)]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1.45, 1]})
xs = np.linspace(0, 1, 200)
for cond, col, lab in (("ALONE", "#8D99AE", "Infant alone"), ("KIN", "#2A9D8F", "Infant + coupled parent (kin stake)")):
    y = [D[(cond, s, 300)]["maturity"] for s in LV]
    p = np.array([v["pct"] for v in y]); lo = p - np.array([v["ci"][0] for v in y]); hi = np.array([v["ci"][1] for v in y]) - p
    a1.errorbar(LV, p, yerr=[lo, hi], fmt="o", color=col, capsize=4, ms=7, label=lab)
    f = S["fits"][cond]; a1.plot(xs, 100 * (f["lin"][0] + f["lin"][1] * xs), "--", color=col, lw=1)
    a1.plot(xs, 100 * logi(xs, *f["logi"]), "-", color=col, lw=1.5, alpha=0.7)
    a1.text(0.99, 100 * f["y"][-1] + (4 if cond == "KIN" else -7), f"{f['verdict']} (dial): logistic width {f['w']:.2f}, "
            f"BIC lin-logi {f['dbic_lin_minus_logi']:.1f}", color=col, fontsize=8, ha="right")
a1.set_xlabel("Infant self-regulation at birth, s  (0 = none, 1 = full; matures linearly to full by step 300)")
a1.set_ylabel("Infant alive at maturity (step 300), %  [Wilson 95% CI]"); a1.set_ylim(0, 100); a1.legend(loc="upper left", fontsize=9)
a1.set_title("Survival vs self-regulation: a dial, not a cliff\n(dots = data, 180 families each; solid = logistic fit, dashed = linear)", fontsize=10)
C = [("ALONE", "Alone"), ("UNCOUPLED", "Parent nearby,\nuncoupled"), ("NOKIN", "Coupled,\nno kin stake"),
     ("KIN_SCRAMBLED", "Kin, sense\nscrambled"), ("KIN_DELAYED", "Kin, sense\ndelayed 40"), ("KIN_NOSELF", "Kin, parent\nself-model off"),
     ("KIN", "Kin, live\nsense")]
cols = ["#8D99AE", "#B0B7C3", "#E9C46A", "#E76F51", "#F4A261", "#8AB17D", "#2A9D8F"]
for i, (c, lab) in enumerate(C):
    v = D[(c, 0.286, 300)]["maturity"]
    a2.bar(i, v["pct"], color=cols[i], edgecolor="black", lw=0.5, yerr=[[v["pct"] - v["ci"][0]], [v["ci"][1] - v["pct"]]], capsize=4)
    a2.text(i, v["ci"][1] + 1.5, f"{v['k']}/180", ha="center", fontsize=8)
a2.set_xticks(range(len(C))); a2.set_xticklabels([l for _, l in C], fontsize=8); a2.set_ylim(0, 100)
a2.set_title("Who keeps a weak newborn (s = 2/7) alive to maturity?\nOnly live, accurate parent sensing + the kin stake", fontsize=10)
fig.suptitle("Test 19 - parent-infant loop (Dec 10, 2026; seeds 4001-4060 x 3 temperaments, changing world)", fontsize=13, weight="bold")
fig.tight_layout(); fig.savefig("../results/test19_parent_infant_chart.png", dpi=160); print("saved")
