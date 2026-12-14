"""Pilot 2 extras: survival causes, discovery/accident split, traits vs neutral control, windbreaks.
Usage: python t33_analyze_p2.py ../pilot2 pilot2"""
import csv, sys, numpy as np
from collections import Counter
from scipy import stats
d, tag = sys.argv[1], sys.argv[2]
C = list(csv.DictReader(open(f"{d}/{tag}_creatures.csv")))
G = list(csv.DictReader(open(f"{d}/{tag}_generations.csv")))
conds = ['full', 'no_natural', 'no_obs', 'curiosity_0', 'no_childhood']
seeds = sorted(set(g['seed'] for g in G))
print("\n== Pilot 2 extras ==")
print("Death causes (creature-lives):")
for c in conds:
    cc = [x for x in C if x['cond'] == c]
    print(f"  {c:13s} share reaching step 400 {np.mean([x['death']=='survived' for x in cc]):.3f}  {dict(Counter(x['death'] for x in cc))}")
print("\nDiscovery vs accident (discoverer = >=3 cracks in life, or same 3-action sequence ending in a crack twice):")
for c in conds:
    cc = [x for x in C if x['cond'] == c]
    anyc = [x for x in cc if int(x['cracks_made']) > 0]
    disc = [x for x in cc if x['discoverer'] == '1']
    first = []
    for s in seeds:
        gs = [int(x['gen']) for x in cc if x['seed'] == s and x['discoverer'] == '1']
        first.append(str(min(gs)) if gs else '-')
    print(f"  {c:13s} lives {len(cc)}; any crack {len(anyc)} ({len(anyc)/len(cc):.3f}); discoverers {len(disc)} ({len(disc)/len(cc):.3f})"
          f" [>=3 cracks {sum(int(x['cracks_made'])>=3 for x in cc)}, repeated sequence {sum(x['repeat_seq']=='1' for x in cc)}];"
          f" accidental-only crackers {sum(x['discoverer']!='1' for x in anyc)}; lineages with a discoverer {sum(f!='-' for f in first)}/{len(seeds)};"
          f" first discoverer gen {first}; crack counts among crackers {dict(sorted(Counter(int(x['cracks_made']) for x in anyc).items()))}")
print("\nTraits by generation (mean over lineages): neutral (inert control), tinkering baseline, curiosity")
for c in conds:
    for key in ('neutral_mean', 'tinker_base_mean', 'curiosity_mean'):
        traj = [np.mean([float(g[key]) for g in G if g['cond'] == c and int(g['gen']) == gg]) for gg in range(15)]
        print(f"  {c:13s} {key:17s}", ' '.join(f'{v:.3f}' for v in traj))
print("\nPaired comparison, log change from gen 1 to gen 14 per lineage (mean), vs neutral control (Wilcoxon):")
for c in conds:
    rows = {}
    for key in ('neutral_mean', 'tinker_base_mean', 'curiosity_mean'):
        v = []
        for s in seeds:
            gg = sorted([g for g in G if g['cond'] == c and g['seed'] == s], key=lambda g: int(g['gen']))
            v.append(np.log(max(float(gg[14][key]), 1e-6)) - np.log(max(float(gg[1][key]), 1e-6)))
        rows[key] = np.array(v)
    out = f"  {c:13s} tinkering {rows['tinker_base_mean'].mean():+.3f}, neutral {rows['neutral_mean'].mean():+.3f}, curiosity {rows['curiosity_mean'].mean():+.3f}"
    for k in ('tinker_base_mean', 'curiosity_mean'):
        if c == 'curiosity_0' and k == 'curiosity_mean':
            continue
        p = stats.wilcoxon(rows[k], rows['neutral_mean']).pvalue
        out += f"; {k.split('_')[0]} above neutral in {int((rows[k] > rows['neutral_mean']).sum())}/{len(seeds)} (p={p:.3f})"
    print(out)
print("\nWindbreaks:")
for c in conds:
    gg = [g for g in G if g['cond'] == c]
    sh = np.mean([float(g['sheltered']) for g in gg]); wh = np.mean([float(g['wind_hits']) for g in gg])
    print(f"  {c:13s} sheltered {sh:.2f}, unsheltered wind hits {wh:.1f}, windbreak use {sh/(sh+wh):.4f},"
          f" creature piles/gen {np.mean([float(g['creature_piles']) for g in gg]):.2f}, natural piles/gen {np.mean([float(g['natural_piles']) for g in gg]):.2f},"
          f" cracked eats/gen {np.mean([float(g['eats_cracked']) for g in gg]):.2f}, ordinary eats/gen {np.mean([float(g['eats_food']) for g in gg]):.1f}")
