"""Heatmap: change in survival (percentage points vs that brain's FULL) when each pillar is removed."""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open("../results/stats_test26.json"))
ORDER = ["OPEN", "NO_ENERGY_SENSE", "NO_MEMORY", "NO_DAMAGE_SENSE", "NO_PREDICT", "NO_SELF", "NO_FEEL", "NO_REPLAY", "NO_REPAIR"]
LAB = ["Closed loop", "Energy sense", "Place memory", "Damage sense", "Prediction", "Self-model", "Feelings",
       "Sleep replay", "Repair rule"]
cols = [("Original brain\n(Test 17)", None), ("Brain A\nevolved RNN", "A_primary"), ("Brain B\nTD learner", "B_primary"),
        ("Brain A\nevolved without\n(secondary)", "A_secondary"), ("Brain B\ntrained without\n(secondary)", "B_secondary")]
M = np.zeros((9, len(cols))); P = np.ones((9, len(cols))); TXT = [[""] * len(cols) for _ in range(9)]
for j, (name, key) in enumerate(cols):
    for i, c in enumerate(ORDER):
        if key is None:
            o = d["original"][c]; M[i, j] = o["pct"] - 34.4; P[i, j] = o["p_holm"]; pct = o["pct"]
        else:
            f = next(x for x in d["families"][key]["rows"] if x["cond"] == c)
            M[i, j] = f["pct"] - d["families"][key]["full"]["pct"]; P[i, j] = f["p_holm"]; pct = f["pct"]
        star = "*" if P[i, j] < 0.05 else ""
        TXT[i][j] = f"{M[i, j]:+.0f}{star}\n({pct:.0f}%)"
fig, ax = plt.subplots(figsize=(10, 7.2))
v = max(40, np.abs(M).max())
im = ax.imshow(M, cmap="RdBu", vmin=-v, vmax=v, aspect="auto")
for i in range(9):
    for j in range(len(cols)):
        ax.text(j, i, TXT[i][j], ha="center", va="center", fontsize=9,
                color="white" if abs(M[i, j]) > 0.6 * v else "black")
ax.set_xticks(range(len(cols))); ax.set_xticklabels([c[0] for c in cols], fontsize=9)
ax.set_yticks(range(9)); ax.set_yticklabels([f"{l} removed" for l in LAB])
ax.axhline(2.5, color="k", lw=1.5); ax.axvline(2.5, color="gray", lw=1, ls="--")
full = [34.4] + [d["families"][k]["full"]["pct"] for _, k in cols[1:]]
ax.set_title("Test 26: does removing each pillar lower survival under a different brain?\n"
             "Cell = change in survival vs that brain's full loop (points); * = Holm p < 0.05; (survival %)\n"
             f"Full-loop survival: original {full[0]:.0f}%, Brain A {full[1]:.0f}%, Brain B {full[2]:.0f}%",
             fontsize=10)
cb = fig.colorbar(im, ax=ax, shrink=0.8); cb.set_label("Change in survival (percentage points)")
plt.tight_layout(); plt.savefig("../results/test26_different_brains_heatmap.png", dpi=150)
print("saved")
