"""Pair survival (changing world) per condition: original Test 18 vs Brain A vs Brain B, Wilson 95% CIs."""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open("../results/stats_test27.json"))
o18 = json.load(open("../../test18-weloop/results/stats_test18.json"))["descriptive"]
CONDS = ["SOLO", "SOLO_NOSELF", "ONE_WAY", "TWO_WAY", "TWO_WAY_NOSELF", "TWO_WAY_SCRAMBLED", "TWO_WAY_DELAYED"]
LAB = ["Solo pair", "Solo,\nno self-model", "One-way", "Two-way\n(live sense)", "Two-way,\nno self-model",
       "Two-way,\nscrambled sense", "Two-way,\ndelayed sense"]
series = [("Original brain (Test 18, n=180)", {x["cond"]: x["pair"] for x in o18 if x["world"] == "survivable"}, "#999999"),
          ("Brain A: evolved RNN (n=300)", {x["cond"]: x["pair"] for x in d["A"]["descriptive"] if x["world"] == "survivable"}, "#c0392b"),
          ("Brain B: TD learner (n=300)", {x["cond"]: x["pair"] for x in d["B"]["descriptive"] if x["world"] == "survivable"}, "#2471a3")]
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw=dict(width_ratios=[3, 1.3]))
x = np.arange(len(CONDS)); w = 0.27
for j, (name, S, col) in enumerate(series):
    p = np.array([S[c]["pct"] for c in CONDS]); lo = np.array([S[c]["ci"][0] for c in CONDS]); hi = np.array([S[c]["ci"][1] for c in CONDS])
    ax.bar(x + (j - 1) * w, p, w, color=col, label=name, yerr=[p - lo, hi - p], capsize=2, error_kw=dict(lw=0.8))
ax.set_xticks(x); ax.set_xticklabels(LAB, fontsize=8.5); ax.set_ylabel("Pairs with both alive at step 800 (%)")
ax.axvspan(2.5, 6.5, color="#f4f4f4", zorder=-1)
ax.set_title("We-loop pairs in the changing world: pair survival (Wilson 95% CI)", fontsize=10)
ax.legend(fontsize=8, loc="upper left"); ax.set_ylim(0, 68)
# P1 annotation
txt = []
for b in ("A", "B"):
    r = d[b]["PRIMARY: pair survival, changing world"][0]
    txt.append(f"Brain {b}: two-way vs solo Holm p = {r['p_holm']:.2g}")
o = d["original_primary"][0]
ax.text(0.99, 0.98, f"Original: two-way vs solo Holm p = {o['p_holm']:.2g}\n" + "\n".join(txt), transform=ax.transAxes,
        ha="right", va="top", fontsize=8.5, bbox=dict(fc="white", ec="#bbb"))
# helping panel: % of two-way-type pairs with >=1 give, and % of gives to a needy partner
labs = ["Two-way", "Scrambled", "Delayed"]
cs = ["TWO_WAY", "TWO_WAY_SCRAMBLED", "TWO_WAY_DELAYED"]
for j, (name, src, col) in enumerate([("Original", {x["cond"]: x for x in o18 if x["world"] == "survivable"}, "#999999"),
                                      ("Brain A", {x["cond"]: x for x in d["A"]["descriptive"] if x["world"] == "survivable"}, "#c0392b"),
                                      ("Brain B", {x["cond"]: x for x in d["B"]["descriptive"] if x["world"] == "survivable"}, "#2471a3")]):
    vals = [src[c]["pairs_with_give"]["pct"] for c in cs]
    bars = ax2.bar(np.arange(3) + (j - 1) * w, vals, w, color=col, label=name)
    for k, c in enumerate(cs):
        g = src[c]["gives"]; nd = src[c]["needy_gives"]
        ax2.text(k + (j - 1) * w, vals[k] + 1, f"{nd}/{g}", ha="center", fontsize=6.5, rotation=90)
ax2.set_xticks(range(3)); ax2.set_xticklabels(labs, fontsize=8.5)
ax2.set_ylabel("Pairs with >= 1 successful energy give (%)")
ax2.set_title("Helping (label = gives to a truly needy\npartner / all successful gives)", fontsize=9)
ax2.legend(fontsize=7.5, loc="upper right"); ax2.set_ylim(0, 62)
plt.tight_layout(); plt.savefig("../results/test27_weloop_new_brains_chart.png", dpi=150); print("saved")
