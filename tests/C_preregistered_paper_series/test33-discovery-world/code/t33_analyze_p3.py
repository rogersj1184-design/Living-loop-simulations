"""Pilot 3 extras. Usage: python t33_analyze_p3.py ../pilot3 pilot3"""
import csv, sys, numpy as np
from collections import defaultdict, Counter
from scipy import stats
d, tag = sys.argv[1], sys.argv[2]
C = list(csv.DictReader(open(f"{d}/{tag}_creatures.csv")))
G = list(csv.DictReader(open(f"{d}/{tag}_generations.csv")))
conds = ['full', 'no_natural', 'no_obs', 'curiosity_0', 'no_childhood']
seeds = sorted(set(g['seed'] for g in G))
print("\n== Pilot 3 extras ==")
print("Death causes (creature-lives):")
for c in conds:
    cc = [x for x in C if x['cond'] == c]
    print(f"  {c:13s} share reaching step 400 {np.mean([x['death']=='survived' for x in cc]):.3f}  {dict(Counter(x['death'] for x in cc))}")

print("\nFood from cracked nuts, lean vs rich phases (share of food value):")
for c in conds:
    gg = [g for g in G if g['cond'] == c]
    lc = sum(float(g['lean_crack_val']) for g in gg); lf = sum(float(g['lean_food_val']) for g in gg)
    rc = sum(float(g['rich_crack_val']) for g in gg); rf = sum(float(g['rich_food_val']) for g in gg)
    # trend of lean cracked share across generations
    tr = []
    for s in seeds:
        ys = []
        for gn in range(15):
            r = [g for g in gg if g['seed'] == s and int(g['gen']) == gn][0]
            a, b = float(r['lean_crack_val']), float(r['lean_food_val'])
            ys.append(a / (a + b) if a + b > 0 else 0)
        tr.append(np.polyfit(range(15), ys, 1)[0])
    print(f"  {c:13s} lean {lc/(lc+lf):.3f}, rich {rc/(rc+rf):.3f}, overall {(lc+rc)/(lc+rc+lf+rf):.3f}; lean cracked share slope/gen {np.mean(tr):+.4f}")

print("\nDiscovery vs accident (discoverer = >=3 cracks in life, or same 3-action sequence ending in a crack twice; strict = >=5 cracks):")
for c in conds:
    cc = [x for x in C if x['cond'] == c]
    anyc = [x for x in cc if int(x['cracks_made']) > 0]
    disc = [x for x in cc if x['discoverer'] == '1']
    strict = [x for x in cc if int(x['cracks_made']) >= 5]
    first = []; firsts = []
    for s in seeds:
        gs = [int(x['gen']) for x in cc if x['seed'] == s and x['discoverer'] == '1']
        first.append(str(min(gs)) if gs else '-')
        gs = [int(x['gen']) for x in cc if x['seed'] == s and int(x['cracks_made']) >= 5]
        firsts.append(str(min(gs)) if gs else '-')
    early = np.mean([x['discoverer'] == '1' for x in cc if int(x['gen']) < 5]); late = np.mean([x['discoverer'] == '1' for x in cc if int(x['gen']) >= 10])
    print(f"  {c:13s} lives {len(cc)}; any crack {len(anyc)} ({len(anyc)/len(cc):.3f}); discoverers {len(disc)} ({len(disc)/len(cc):.3f})"
          f" [>=3 cracks {sum(int(x['cracks_made'])>=3 for x in cc)}, repeated sequence {sum(x['repeat_seq']=='1' for x in cc)}];"
          f" strict >=5 {len(strict)} ({len(strict)/len(cc):.3f}); accidental-only crackers {sum(x['discoverer']!='1' for x in anyc)};"
          f" lineages with a discoverer {sum(f!='-' for f in first)}/{len(seeds)}, with a strict discoverer {sum(f!='-' for f in firsts)}/{len(seeds)};"
          f" first discoverer gen {first}; discoverer share gen 0-4 {early:.3f}, gen 10-14 {late:.3f};"
          f" crack counts among crackers {dict(sorted(Counter(int(x['cracks_made']) for x in anyc).items()))}")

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

print("\nDo tinkerers out-reproduce non-tinkerers? (offspring slots = times a creature is a genetic parent of the next generation, 0-16)")
print("  tinkerers = tinkering baseline above the median of their lineage-generation; also Spearman(trait, offspring slots); neutral trait as control")
for c in conds:
    cc = [x for x in C if x['cond'] == c]
    idx = {(x['seed'], int(x['gen']), x['cid']): x for x in cc}
    off = Counter()
    for x in cc:
        if int(x['gen']) == 0: continue
        for p in (x['parent1'], x['parent2']):
            off[(x['seed'], int(x['gen']) - 1, p)] += 1
    rows = []
    for x in cc:
        if int(x['gen']) >= 14: continue
        rows.append((x['seed'], int(x['gen']), float(x['tinker_base']), float(x['neutral']), off[(x['seed'], int(x['gen']), x['cid'])], float(x['food_value']), x['discoverer'] == '1', int(x['cracks_made'])))
    per_seed_diff = defaultdict(list); hi_all = []; lo_all = []; per_seed_dn = defaultdict(list)
    groups = defaultdict(list)
    for r in rows: groups[(r[0], r[1])].append(r)
    for k, grp in groups.items():
        tb = np.array([r[2] for r in grp]); hi = tb > np.median(tb)
        for r, h in zip(grp, hi):
            (hi_all if h else lo_all).append(r[4])
            per_seed_diff[k[0]].append((h, r[4]))
        nb = np.array([r[3] for r in grp]); hn = nb > np.median(nb)
        for r, h in zip(grp, hn): per_seed_dn[k[0]].append((h, r[4]))
    def pdiff(dd):
        out = []
        for s in seeds:
            h = [v for f_, v in dd[s] if f_]; l = [v for f_, v in dd[s] if not f_]
            out.append(np.mean(h) - np.mean(l))
        return np.array(out)
    dt = pdiff(per_seed_diff); dn = pdiff(per_seed_dn)
    rho = stats.spearmanr([r[2] for r in rows], [r[4] for r in rows]); rhon = stats.spearmanr([r[3] for r in rows], [r[4] for r in rows])
    pt = stats.wilcoxon(dt).pvalue if np.any(dt != 0) else 1.0
    disc = [r[4] for r in rows if r[6]]; nond = [r[4] for r in rows if not r[6]]
    crack = [r[4] for r in rows if r[7] > 0]; nocrack = [r[4] for r in rows if r[7] == 0]
    print(f"  {c:13s} tinkerers {np.mean(hi_all):.3f} vs non-tinkerers {np.mean(lo_all):.3f} offspring slots; per-lineage diff {dt.mean():+.3f} (tinkerers higher in {int((dt>0).sum())}/{len(seeds)}, p={pt:.3f});"
          f" high-neutral minus low-neutral {dn.mean():+.3f}; Spearman tinkering {rho[0]:+.3f} (p {rho[1]:.3f}), neutral {rhon[0]:+.3f};"
          f" discoverers {np.mean(disc) if disc else float('nan'):.3f} (n {len(disc)}) vs others {np.mean(nond):.3f}; any-crack {np.mean(crack):.3f} vs no-crack {np.mean(nocrack):.3f}")
