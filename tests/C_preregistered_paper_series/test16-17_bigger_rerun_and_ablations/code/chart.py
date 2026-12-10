import json, csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
T = {(r["world"], r["cond"], r["profile"]): r for r in csv.DictReader(open("../results/results_by_condition.csv"))}
def g(w, c):
    r = T[(w, c, "pooled" if c not in ("RANDOM", "REACTIVE") else "-")]
    p, lo, hi = float(r["pct"]), float(r["ci_lo"]), float(r["ci_hi"])
    return p, p - lo, hi - p, f"{r['k']}/{r['n']}"
fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1, 1.9]})
C = {"FULL": "#2A9D8F", "OPEN": "#E76F51", "REACTIVE": "#8D99AE", "RANDOM": "#C9CED6"}
labs, xs, i = [], [], 0
for w, wl in (("survivable", "Changing world"), ("hard", "Static world")):
    for c in ("FULL", "OPEN", "REACTIVE", "RANDOM"):
        p, lo, hi, s = g(w, c)
        a1.bar(i, p, color=C[c], yerr=[[lo], [hi]], capsize=4, edgecolor="black", linewidth=0.5)
        a1.text(i, p + hi + 1.5, s, ha="center", fontsize=8)
        xs.append(i); labs.append(f"{c.title() if c!='FULL' else 'Full loop'}\n({wl.split()[0]})"); i += 1
    i += 0.6
a1.set_xticks(xs); a1.set_xticklabels(labs, fontsize=8, rotation=45, ha="right")
a1.set_ylabel("Survived to life step 800 (%)  [Wilson 95% CI]"); a1.set_ylim(0, 105)
a1.set_title("Test 16: bigger rerun on fresh seeds\n(60 per profile; baselines 60)", fontsize=11)
A = [("Full loop", "FULL"), ("P1 body gauges off", "NO_BODY_SENSE"), ("P1a energy gauge off", "NO_ENERGY_SENSE"),
     ("P1b damage gauge off", "NO_DAMAGE_SENSE"), ("P2 prediction unused", "NO_PREDICT"), ("P3 self-model off", "NO_SELF"),
     ("P4 feelings off", "NO_FEEL"), ("P5a sleep replay off", "NO_REPLAY"), ("P5b place memory off", "NO_MEMORY"),
     ("P6 loop opened", "OPEN"), ("Repair rule off", "NO_REPAIR"), ("Reactive baseline", "REACTIVE")]
st = {d["cond"]: d["verdict"] for d in json.load(open("../results/stats_tests16_17.json"))["test17"]}
for j, (lab, c) in enumerate(A):
    p, lo, hi, s = g("survivable", c)
    col = "#2A9D8F" if c == "FULL" else "#8D99AE" if c == "REACTIVE" else ("#E76F51" if st.get(c) == "ESSENTIAL" else "#E9C46A")
    a2.bar(j, p, color=col, yerr=[[lo], [hi]], capsize=4, edgecolor="black", linewidth=0.5)
    a2.text(j, p + hi + 1.5, s, ha="center", fontsize=8)
F = g("survivable", "FULL")[0]; a2.axhline(F, color="#2A9D8F", ls="--", lw=1)
a2.set_xticks(range(len(A))); a2.set_xticklabels([x for x, _ in A], fontsize=8, rotation=45, ha="right")
a2.set_ylim(0, 60); a2.set_title("Test 17: remove one pillar at a time (changing world, 180 per bar)\n"
                                 "red = essential (drops below the reactive baseline); yellow = no detectable effect", fontsize=11)
fig.suptitle("Living-loop creature, Tests 16-17 (Dec 10, 2026; seeds 2001-2060)", fontsize=13, weight="bold")
fig.tight_layout(); fig.savefig("../results/tests16-17_survival_chart.png", dpi=160)
print("saved")
