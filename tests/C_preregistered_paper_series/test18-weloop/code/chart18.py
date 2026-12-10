import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = json.load(open("../results/stats_test18.json"))
D = {(d["world"], d["cond"]): d for d in S["descriptive"]}
C = ["SOLO", "SOLO_NOSELF", "ONE_WAY", "TWO_WAY", "TWO_WAY_NOSELF", "TWO_WAY_SCRAMBLED", "TWO_WAY_DELAYED"]
LAB = ["Solo pair\n(no coupling)", "Solo pair\nself-model off", "One-way\nwe-loop", "Two-way\nwe-loop",
       "Two-way\nself-model off", "Two-way\nsense scrambled", "Two-way\nsense delayed 40"]
COL = ["#8D99AE", "#C9CED6", "#E9C46A", "#2A9D8F", "#8AB17D", "#E76F51", "#F4A261"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [1.6, 1]})
w = 0.38
for i, c in enumerate(C):
    for k, (world, off, alpha) in enumerate((("survivable", -w / 2, 1.0), ("hard", w / 2, 0.45))):
        p = D[(world, c)]["pair"]
        a1.bar(i + off, p["pct"], w, color=COL[i], alpha=alpha, edgecolor="black", lw=0.5,
               yerr=[[p["pct"] - p["ci"][0]], [p["ci"][1] - p["pct"]]], capsize=3)
        a1.text(i + off, p["ci"][1] + 1.5, f"{p['k']}", ha="center", fontsize=7)
a1.set_xticks(range(len(C))); a1.set_xticklabels(LAB, fontsize=8)
a1.set_ylabel("Both creatures alive at life step 800 (%), Wilson 95% CI"); a1.set_ylim(0, 100)
a1.set_title("Pair survival (180 pairs per bar). Solid = changing world (primary), faded = static world.\n"
             "Two-way vs solo, changing: 31% vs 20%, p=0.021, Holm p=0.13 (not significant)", fontsize=10)
for i, c in enumerate(C[2:], start=2):
    d = D[("survivable", c)]
    a2.bar(i - 2 - 0.2, d["gives"] - d["needy_gives"] if False else d["needy_gives"], 0.4, color="#2A9D8F", edgecolor="black", lw=0.5,
           label="gives to a partner really below 0.25" if i == 2 else None)
    a2.bar(i - 2 + 0.2, d["failed_gives"] + (d["gives"] - d["needy_gives"]), 0.4, color="#E76F51", edgecolor="black", lw=0.5,
           label="misdirected (failed, or partner not in need)" if i == 2 else None)
a2.set_xticks(range(5)); a2.set_xticklabels(LAB[2:], fontsize=8); a2.set_yscale("symlog"); a2.legend(fontsize=8)
a2.set_ylabel("Energy-give events, all 180 pairs (log scale)")
a2.set_title("Helping that emerged (changing world)\nrare, but always aimed at a needy partner when sensing is live", fontsize=10)
fig.suptitle("Test 18 - the we-loop (Dec 10, 2026; seeds 3001-3060 x 3 temperaments)", fontsize=13, weight="bold")
fig.tight_layout(); fig.savefig("../results/test18_weloop_chart.png", dpi=160); print("saved")
