"""Left: dial curves (infant maturity vs s) for original / Brain A / Brain B, alone and with kin parent.
Right: s = 2/7 conditions per brain."""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open("../results/stats_test28.json"))
o = json.load(open("../../test19-parent-infant/results/stats_test19.json"))
LV = np.array([i / 7 for i in range(8)])
fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw=dict(width_ratios=[1.1, 1.4]))
ax = axes[0]
for name, src, col in (("Original", o["fits"], "#777777"), ("Brain A", d["A"]["fits"], "#c0392b"), ("Brain B", d["B"]["fits"], "#2471a3")):
    ax.plot(LV, 100 * np.array(src["KIN"]["y"]), "-o", color=col, label=f"{name}: kin parent", ms=4)
    ax.plot(LV, 100 * np.array(src["ALONE"]["y"]), "--s", color=col, label=f"{name}: alone", ms=4, alpha=0.8)
ax.set_xlabel("Infant self-regulation at birth, s"); ax.set_ylabel("Infant alive at maturity (step 300), %")
ax.set_xticks(LV); ax.set_xticklabels(["0", "1/7", "2/7", "3/7", "4/7", "5/7", "6/7", "1"])
ax.set_ylim(0, 105); ax.legend(fontsize=7.5, ncol=2, loc="lower right")
ax.set_title("The dial: survival vs birth self-regulation", fontsize=10)
ax = axes[1]
C = ["ALONE", "UNCOUPLED", "KIN", "NOKIN", "KIN_SCRAMBLED", "KIN_DELAYED", "KIN_NOSELF", "KIN_BOTH_NOSELF", "ALONE_NOSELF"]
LAB = ["Alone", "Parent,\nuncoupled", "Kin\nparent", "No kin\nstake", "Scrambled\nsense", "Delayed\nsense",
       "Parent\nno self-model", "Both no\nself-model", "Alone, no\nself-model"]
odesc = {x["cond"]: x["maturity"] for x in o["descriptive"] if abs(x["s"] - 0.286) < 0.01 and x["M"] == 300}
x = np.arange(len(C)); w = 0.27
for j, (name, getter, col) in enumerate((("Original (n=180)", lambda c: odesc.get(c), "#999999"),
                                         ("Brain A (n=240)", lambda c: next((q["maturity"] for q in d["A"]["descriptive"] if q["cond"] == c and abs(q["s"] - 0.286) < 0.01 and q["M"] == 300), None), "#c0392b"),
                                         ("Brain B (n=240)", lambda c: next((q["maturity"] for q in d["B"]["descriptive"] if q["cond"] == c and abs(q["s"] - 0.286) < 0.01 and q["M"] == 300), None), "#2471a3"))):
    for i, c in enumerate(C):
        m = getter(c)
        if m is None:
            continue
        ax.bar(i + (j - 1) * w, m["pct"], w, color=col, label=name if i == 2 else None,
               yerr=[[m["pct"] - m["ci"][0]], [m["ci"][1] - m["pct"]]], capsize=2, error_kw=dict(lw=0.8))
ax.set_xticks(x); ax.set_xticklabels(LAB, fontsize=8); ax.set_ylim(0, 105)
ax.set_ylabel("Infant alive at maturity, % (Wilson 95% CI)")
ax.set_title("At birth self-regulation s = 2/7 (original had no self-model-off infant cells)", fontsize=10)
ax.legend(fontsize=8, loc="upper right")
plt.tight_layout(); plt.savefig("../results/test28_parent_infant_new_brains_chart.png", dpi=150); print("saved")
