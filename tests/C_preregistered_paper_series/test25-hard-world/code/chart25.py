import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = json.load(open("../results/stats_test25.json"))
W = [("easy", "Easy world\n(Test 24)"), ("hard", "HARD world\n(all three)\nPRIMARY"), ("hard_severe", "Severe\nwinters"), ("hard_nobody", "Hard minus\nbody changes"), ("hard_nolag", "Hard minus\nlagging hunger"), ("hard_noseason", "Hard minus\nwinters")]
fig, ax = plt.subplots(figsize=(11, 5.8)); x = np.arange(len(W)); wd = 0.36
for j, (arm, col, lab) in enumerate((("FULL", "#2a7f62", "Full loop (self-model ON)"), ("NO_SELF", "#b5543a", "Self-model OFF"))):
    v = [S[w][arm]["pct"] for w, _ in W]; lo = [S[w][arm]["pct"] - S[w][arm]["ci"][0] for w, _ in W]; hi = [S[w][arm]["ci"][1] - S[w][arm]["pct"] for w, _ in W]
    ax.bar(x + (j - .5) * wd, v, wd, color=col, label=lab, yerr=[lo, hi], capsize=3)
    for xi, vi, h in zip(x + (j - .5) * wd, v, hi): ax.text(xi, vi + h + 0.6, f"{vi:.1f}%", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([l for _, l in W], fontsize=9); ax.set_ylabel("Survived all 800 steps (%)  — Wilson 95% CI")
ax.set_ylim(0, 40); ax.legend(loc="upper right")
ax.set_title("Test 25: does the self-model pay off in a hard world?  (450 lives per bar)\nPrimary (hard world): p = %.1e; interaction (logistic) p = %.3f, but difference-in-differences %.1f pts [%.1f, %.1f]" % (S["hard"]["fisher_p"], S["interaction_hard"]["p"], S["did_hard"]["did_pts"], *S["did_hard"]["ci"]), fontsize=10)
plt.tight_layout(); plt.savefig("../results/test25_hard_world_chart.png", dpi=150)
