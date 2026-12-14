"""Test 33 exploratory pilot analysis.
Usage: cd code && /workspace/ll-venv/bin/python t33_analyze.py ../pilot pilot > ../pilot/pilot_summary.txt"""
import csv, sys
import numpy as np
from scipy import stats

d, tag = sys.argv[1], sys.argv[2]
G = list(csv.DictReader(open(f"{d}/{tag}_generations.csv")))
C = list(csv.DictReader(open(f"{d}/{tag}_creatures.csv")))
E = list(csv.DictReader(open(f"{d}/{tag}_events.csv")))
K = list(csv.DictReader(open(f"{d}/{tag}_cascade.csv")))
CONDS = ["full", "no_natural", "no_obs", "curiosity_0", "no_childhood"]
seeds = sorted(set(int(r["seed"]) for r in G))
NG = 1 + max(int(r["gen"]) for r in G)

def f(x):
    return float(x)

def lin(rows, cond, seed):
    return sorted([r for r in rows if r["cond"] == cond and int(r["seed"]) == seed], key=lambda r: int(r["gen"]))

def slope(y):
    y = np.asarray(y, float)
    return float(np.polyfit(np.arange(len(y)), y, 1)[0])

print(f"Test 33 discovery world - {tag} (exploratory), seeds {seeds}, {NG} generations, group 8")

print("\n== Per condition (means over seeds and generations unless noted) ==")
print("cond          surv  life  cracks/gen(creature)  natural_cracks/gen  piles/gen(creature)  natural_piles/gen  cracked_share  pickups drops pushes imit")
for c in CONDS:
    rr = [r for r in G if r["cond"] == c]
    m = lambda k: np.mean([f(r[k]) for r in rr])
    print(f"{c:13s} {m('survived'):4.2f} {m('mean_life_steps'):5.0f} {m('creature_cracks'):10.2f} {m('natural_cracks'):16.2f} "
          f"{m('creature_piles'):14.2f} {m('natural_piles'):16.2f} {m('cracked_share'):13.3f} {m('pickups'):8.1f} {m('drops'):5.1f} {m('pushes'):6.1f} {m('imitations'):5.1f}")

print("\n== Survival by generation (mean survivors of 8) ==")
for c in CONDS:
    print(f"  {c:13s} " + " ".join(f"{np.mean([f(r['survived']) for r in G if r['cond']==c and int(r['gen'])==g]):.1f}" for g in range(NG)))

print("\n== First generation with a creature-made discovery, per lineage ('-' = never) ==")
for kind, key in (("crack", "creature_cracks"), ("stick pile", "creature_piles")):
    print(f"  {kind}:")
    for c in CONDS:
        out = []
        for s in seeds:
            rr = lin(G, c, s)
            g = next((int(r["gen"]) for r in rr if f(r[key]) > 0), None)
            out.append(str(g) if g is not None else "-")
        print(f"    {c:13s} " + " ".join(out))

print("\n== Crack combos by cause (events) ==")
for c in CONDS:
    ev = [e for e in E if e["cond"] == c]
    d = {}
    for e in ev:
        k = (e["cause"], e["combo"]); d[k] = d.get(k, 0) + 1
    print(f"  {c:13s} " + ", ".join(f"{a}/{b}: {n}" for (a, b), n in sorted(d.items())))

print("\n== Spread across individuals: share of creature-lives that made >=1 crack / >=1 pile; and persistence ==")
for c in CONDS:
    cc = [r for r in C if r["cond"] == c]
    sc = np.mean([int(r["cracks_made"]) > 0 for r in cc]); sp = np.mean([int(r["piles_made"]) > 0 for r in cc])
    # persistence: of lineages that discovered cracks, share of later generations (after first) with >=1 creature crack
    pers = []
    for s in seeds:
        rr = lin(G, c, s)
        g0 = next((int(r["gen"]) for r in rr if f(r["creature_cracks"]) > 0), None)
        if g0 is not None and g0 < NG - 1:
            later = [r for r in rr if int(r["gen"]) > g0]
            pers.append(np.mean([f(r["creature_cracks"]) > 0 for r in later]))
    # spread: max number of distinct individuals making a crack in one generation
    mx = [max(f(r["crack_users"]) for r in lin(G, c, s)) for s in seeds]
    print(f"  {c:13s} crack-makers {sc:.3f}, pile-makers {sp:.3f}; persistence after first crack "
          f"{np.mean(pers) if pers else float('nan'):.2f} ({len(pers)} lineages); max crack users in one gen per lineage {mx}")

print("\n== Discoveries after witnessing (creature cracks made within 30 steps after the cracker witnessed a gain-followed event) ==")
for c in CONDS:
    rr = [r for r in G if r["cond"] == c]
    tot = sum(f(r["creature_cracks"]) for r in rr); aw = sum(f(r["cracks_after_witness"]) for r in rr)
    im = sum(f(r["imitations"]) for r in rr); imn = sum(f(r["imit_after_natural"]) for r in rr); imp = sum(f(r["imit_from_parent"]) for r in rr)
    print(f"  {c:13s} creature cracks {tot:.0f}, of which after witnessing {aw:.0f} ({aw/max(1,tot):.2f}); imitations {im:.0f}, after natural events {imn:.0f}, from own parent {imp:.0f}")

print("\n== Curiosity trait by generation (mean inherited value) ==")
for c in CONDS:
    print(f"  {c:13s} " + " ".join(f"{np.mean([f(r['curiosity_mean']) for r in G if r['cond']==c and int(r['gen'])==g]):.3f}" for g in range(NG))
          + f" | slope/gen {np.mean([slope([f(r['curiosity_mean']) for r in lin(G, c, s)]) for s in seeds]):+.4f}")

print("\n== Tinkering trait by generation (mean inherited baseline) ==")
for c in CONDS:
    print(f"  {c:13s} " + " ".join(f"{np.mean([f(r['tinker_base_mean']) for r in G if r['cond']==c and int(r['gen'])==g]):.3f}" for g in range(NG))
          + f" | slope/gen {np.mean([slope([f(r['tinker_base_mean']) for r in lin(G, c, s)]) for s in seeds]):+.4f}")

print("\n== Ratchet: per-generation efficiency across generations (OLS slope per generation, mean over lineages) ==")
print("  cracked food per creature-step = eats_cracked / (8 * mean_life_steps); time-to-first-crack = step of first creature crack in the generation (none -> 400); windbreak use = sheltered / (sheltered + wind_hits)")
for c in CONDS:
    a, b, w_, cs_ = [], [], [], []
    for s in seeds:
        rr = lin(G, c, s)
        a.append(slope([f(r["eats_cracked"]) / max(1.0, 8 * f(r["mean_life_steps"])) for r in rr]))
        tt = []
        for r in rr:
            ev = [int(e["t"]) for e in E if e["cond"] == c and int(e["seed"]) == s and int(e["gen"]) == int(r["gen"]) and e["cause"] == "creature"]
            tt.append(min(ev) if ev else 400)
        b.append(slope(tt))
        w_.append(slope([f(r["sheltered"]) / max(1.0, f(r["sheltered"]) + f(r["wind_hits"])) for r in rr]))
        cs_.append(slope([f(r["cracked_share"]) for r in rr]))
    print(f"  {c:13s} cracked/step {np.mean(a):+.5f}  time-to-first-crack {np.mean(b):+.2f}  windbreak use {np.mean(w_):+.4f}  cracked share {np.mean(cs_):+.4f}")

print("\n== Do groups with high tinkerers ratchet faster? (lineage mean tinkering baseline vs lineage ratchet slope of cracked share) ==")
xs, ys, xm = [], [], []
for c in CONDS:
    for s in seeds:
        rr = lin(G, c, s)
        xs.append(np.mean([f(r["tinker_base_mean"]) for r in rr]))
        xm.append(np.mean([f(r["tinker_max"]) for r in rr]))
        ys.append(slope([f(r["cracked_share"]) for r in rr]))
r1 = stats.spearmanr(xs, ys); r2 = stats.spearmanr(xm, ys)
print(f"  n={len(xs)} lineages (all conditions pooled): Spearman mean tinkering vs ratchet {r1[0]:+.3f} (p {r1[1]:.3f}); max tinkering vs ratchet {r2[0]:+.3f} (p {r2[1]:.3f})")
xs, ys, xm = [], [], []
for c in CONDS:
    for s in seeds:
        rr = lin(G, c, s)
        xs.append(np.mean([f(r["curiosity_mean"]) for r in rr]))
        ys.append(slope([f(r["cracked_share"]) for r in rr]))
r1 = stats.spearmanr(xs, ys)
print(f"  Spearman mean curiosity vs ratchet of cracked share {r1[0]:+.3f} (p {r1[1]:.3f})")

print("\n== Tinkering contagion cascades ==")
for c in CONDS:
    kk = [k for k in K if k["cond"] == c]
    refs = [k for k in kk if k["target"] == ""]
    edges = [k for k in kk if k["target"] != ""]
    # per lineage-generation: first successful refinement time, then spread
    spreads = []
    for s in seeds:
        for g in range(NG):
            rg = sorted([k for k in refs if int(k["seed"]) == s and int(k["gen"]) == g], key=lambda k: int(k["t"]))
            if not rg:
                continue
            t0 = int(rg[0]["t"])
            eg = [k for k in edges if int(k["seed"]) == s and int(k["gen"]) == g and int(k["t"]) >= t0]
            spreads.append((len(set(k["target"] for k in eg)), (max(int(k["t"]) for k in eg) - t0) if eg else 0))
    if spreads:
        print(f"  {c:13s} successful refinements {len(refs)}; contagion events {len(edges)}; lineage-gens with a refinement {len(spreads)}; "
              f"mean distinct creatures reached after the first {np.mean([x[0] for x in spreads]):.2f} of 7; mean span {np.mean([x[1] for x in spreads]):.1f} steps; "
              f"mean end-of-life tinkering rise {np.mean([f(r['tinker_end_mean']) - f(r['tinker_base_mean']) for r in G if r['cond']==c]):+.4f}")
    else:
        print(f"  {c:13s} no successful refinements")
