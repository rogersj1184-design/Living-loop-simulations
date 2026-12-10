import json, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = json.load(open("../results/stats_test24.json"))
t23 = S["test23_survival_recheck"]; t24 = S["primary_survival"]; pool = S["pooled_exploratory_survival"]
rows = [("Test 23\n(n=180/arm,\nthe lead)", t23, "#999999"), ("Test 24\n(n=360/arm,\nCONFIRMATORY)", t24, "#1b7837"), ("Pooled 23+24\n(n=540/arm,\nexploratory)", pool, "#bbbbbb")]
fig, ax = plt.subplots(figsize=(9, 5.5)); w = 0.35
for i, (lab, d, c) in enumerate(rows):
    for j, (arm, col, nm) in enumerate((("FULL", c, "Full loop"), ("NO_SELF", "#b2182b", "Self-model off"))):
        v = d[arm]; ax.bar(i + (j - 0.5) * w, v["pct"], w, color=col, alpha=1 if i == 1 else 0.55, yerr=[[v["pct"] - v["ci"][0]], [v["ci"][1] - v["pct"]]], capsize=4, edgecolor="k", lw=0.5,
                           label=nm if i == 0 and j == 1 else ("Full loop" if i == 1 and j == 0 else None))
        ax.text(i + (j - 0.5) * w, v["ci"][1] + 1, f"{v['pct']}%", ha="center", fontsize=9)
    ax.text(i, 41, f"p = {d['fisher_p']:.3g}\nRD {d['risk_diff_pts']:+} pts", ha="center", fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels([r[0] for r in rows]); ax.set_ylim(0, 48); ax.set_ylabel("% surviving 800 steps (Wilson 95% CI)")
ax.set_title("Test 24: the self-model lead did NOT replicate\n(left bar of each pair = full loop, right bar = self-model off)", fontsize=11)
ax.legend(loc="lower right", fontsize=8); fig.tight_layout(); fig.savefig("../results/test24_self_model_confirm_chart.png", dpi=150); print("ok")
