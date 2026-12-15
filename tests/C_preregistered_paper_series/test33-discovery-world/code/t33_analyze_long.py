"""Long-run analysis. Usage: python t33_analyze_long.py LONGDIR seed..."""
import csv, sys, os, numpy as np
from collections import Counter
from scipy import stats
d = sys.argv[1]; seeds = sys.argv[2:]
def rd(p): return list(csv.DictReader(open(p))) if os.path.exists(p) else []
def blocks(n, k=10):
    edges = np.linspace(0, n, k + 1).astype(int)
    return [(edges[i], edges[i + 1]) for i in range(k) if edges[i + 1] > edges[i]]
allG = {}
for s in seeds:
    G = rd(f"{d}/seed{s}/long_generations.csv"); C = rd(f"{d}/seed{s}/long_creatures.csv"); E = rd(f"{d}/seed{s}/long_events.csv")
    if not G: continue
    allG[s] = G
    n = len(G)
    print(f"\n######## seed {s}: {n} generations ########")
    print("block      surv  disc/life strict/life crack_users piles_cr/gen crack_cr/gen lean_cracked overall_cracked_value shelter imit/gen refined_used?")
    for a, b in blocks(n):
        gg = G[a:b]; cc = [x for x in C if a <= int(x['gen']) < b]
        lc = sum(float(g['lean_crack_val']) for g in gg); lf = sum(float(g['lean_food_val']) for g in gg)
        rc = sum(float(g['rich_crack_val']) for g in gg); rf = sum(float(g['rich_food_val']) for g in gg)
        sh = sum(float(g['sheltered']) for g in gg); wh = sum(float(g['wind_hits']) for g in gg)
        print(f"{a:5d}-{b:5d} {np.mean([x['death']=='survived' for x in cc]):.3f} {np.mean([x['discoverer']=='1' for x in cc]):.3f}    {np.mean([int(x['cracks_made'])>=5 for x in cc]):.3f}     {np.mean([int(x['cracks_made'])>0 for x in cc]):.3f}"
              f"      {np.mean([float(g['creature_piles']) for g in gg]):.2f}      {np.mean([float(g['creature_cracks']) for g in gg]):.2f}"
              f"      {lc/max(1e-9,lc+lf):.3f}      {(lc+rc)/max(1e-9,lc+rc+lf+rf):.3f}     {sh/max(1,sh+wh):.3f}  {np.mean([float(g['imitations']) for g in gg]):.1f}")
    print("traits by block (neutral, tinkering baseline, curiosity, parent-follow pref, parent-learn pref):")
    for a, b in blocks(n):
        gg = G[a:b]
        print(f"  {a:5d}-{b:5d} " + "  ".join(f"{np.mean([float(g[k]) for g in gg]):.3f}" for k in ('neutral_mean','tinker_base_mean','curiosity_mean','p_follow_par_mean','p_learn_par_mean')))
    x = np.arange(n)
    for k in ('neutral_mean','tinker_base_mean','curiosity_mean','p_follow_par_mean','p_learn_par_mean'):
        y = np.log(np.maximum([float(g[k]) for g in G], 1e-6))
        sl, _, r, p, _ = stats.linregress(x, y)
        print(f"  trend {k:18s} log-slope per 1000 gens {sl*1000:+.3f} (p {p:.3g}); first 100 mean {np.mean([float(g[k]) for g in G[:100]]):.3f}, last 100 mean {np.mean([float(g[k]) for g in G[-100:]]):.3f}")
    # traditions: crack combo mix and crack sequences shared
    print("crack combos by block (creature-made):")
    for a, b in blocks(n, 5):
        ee = [e for e in E if e['kind']=='crack' and e['cause']=='creature' and a <= int(e['gen']) < b]
        cnt = Counter(e['combo'] for e in ee)
        print(f"  {a:5d}-{b:5d} " + ", ".join(f"{k}: {v}" for k, v in sorted(cnt.items())))
    # behaviour spread: share of lives that made piles, pickups
    print("building and handling by block: pile-maker share of lives, pickups/life, drops/life, pushes/life")
    for a, b in blocks(n):
        cc = [x for x in C if a <= int(x['gen']) < b]
        print(f"  {a:5d}-{b:5d} pile-makers {np.mean([int(x['piles_made'])>0 for x in cc]):.3f}  pickups {np.mean([int(x['pickups']) for x in cc]):.2f} drops {np.mean([int(x['drops']) for x in cc]):.2f} pushes {np.mean([int(x['pushes']) for x in cc]):.1f}")
    # childhood proximity over time
    print("childhood proximity by block: near parents, near other adults, near peers; copies parent share")
    for a, b in blocks(n):
        gg = [g for g in G[a:b] if int(g['gen']) > 0]
        cs_ = sum(int(g['ch_steps']) for g in gg) or 1
        kp = sum(int(g['ch_copy_parent']) for g in gg); ko = sum(int(g['ch_copy_other_adult']) for g in gg); ke = sum(int(g['ch_copy_peer']) for g in gg)
        print(f"  {a:5d}-{b:5d} {sum(int(g['ch_near_par']) for g in gg)/cs_:.3f} {sum(int(g['ch_near_adult']) for g in gg)/cs_:.3f} {sum(int(g['ch_near_peer']) for g in gg)/cs_:.3f}  parent share {kp/max(1,kp+ko+ke):.3f}")
    # ratchet over long horizon
    y = [float(g['eats_cracked']) / (8 * max(1, float(g['mean_life_steps']))) for g in G]
    sl = stats.linregress(x, y)
    ds = [np.mean([c['discoverer']=='1' for c in C if c['gen']==g['gen']]) for g in G]
    sl2 = stats.linregress(x, ds)
    print(f"ratchet: cracked/step slope per 1000 gens {sl.slope*1000:+.5f} (p {sl.pvalue:.3g}); discoverer share slope per 1000 gens {sl2.slope*1000:+.4f} (p {sl2.pvalue:.3g})")
    # deaths
    print("deaths:", dict(Counter(x['death'] for x in C)))
