"""Pilot 4 analysis. Usage: python t33_analyze_p4.py DIR TAG [DIR TAG ...]"""
import csv, sys, numpy as np
from collections import Counter, defaultdict
from scipy import stats

def load(d, tag):
    return (list(csv.DictReader(open(f"{d}/{tag}_creatures.csv"))), list(csv.DictReader(open(f"{d}/{tag}_generations.csv"))),
            list(csv.DictReader(open(f"{d}/{tag}_cascade.csv"))))

conds = ['full', 'no_natural', 'no_obs', 'curiosity_0', 'no_childhood']
args = sys.argv[1:]
sets = [(args[i + 1],) + load(args[i], args[i + 1]) for i in range(0, len(args), 2)]

for tag, C, G, K in sets:
    seeds = sorted(set(g['seed'] for g in G))
    NG = 1 + max(int(g['gen']) for g in G)
    print(f"\n######## {tag}: seeds {seeds}, {NG} generations ########")
    print("cond          surv   temp_deaths batt_deaths disc/lives strict/lives accidental crack_share_eats lean_cracked rich_cracked shelter_use cracked_eats/gen piles_cr/gen")
    for c in conds:
        cc = [x for x in C if x['cond'] == c]; gg = [g for g in G if g['cond'] == c]
        if not cc: continue
        lc = sum(float(g['lean_crack_val']) for g in gg); lf = sum(float(g['lean_food_val']) for g in gg)
        rc = sum(float(g['rich_crack_val']) for g in gg); rf = sum(float(g['rich_food_val']) for g in gg)
        sh = sum(float(g['sheltered']) for g in gg); wh = sum(float(g['wind_hits']) for g in gg)
        anyc = [x for x in cc if int(x['cracks_made']) > 0]
        print(f"{c:13s} {np.mean([x['death']=='survived' for x in cc]):.3f}  {sum(x['death']=='temperature' for x in cc):5d}      {sum(x['death']=='battery' for x in cc):5d}"
              f"      {sum(x['discoverer']=='1' for x in cc):4d}/{len(cc)}   {sum(int(x['cracks_made'])>=5 for x in cc):4d}"
              f"        {sum(x['discoverer']!='1' for x in anyc):4d}      {sum(float(g['eats_cracked']) for g in gg)/max(1, sum(float(g['eats_cracked'])+float(g['eats_food']) for g in gg)):.3f}"
              f"        {lc/max(1e-9,lc+lf):.3f}       {rc/max(1e-9,rc+rf):.3f}      {sh/max(1,sh+wh):.3f}"
              f"       {np.mean([float(g['eats_cracked']) for g in gg]):.2f}      {np.mean([float(g['creature_piles']) for g in gg]):.2f}")
    print("\nSurvival by generation (share reaching step 400):")
    for c in conds:
        cc = [x for x in C if x['cond'] == c]
        if cc: print(f"  {c:13s} " + " ".join(f"{np.mean([x['death']=='survived' for x in cc if int(x['gen'])==g]):.2f}" for g in range(NG)))
    print("\nDiscoverer share of lives by generation:")
    for c in conds:
        cc = [x for x in C if x['cond'] == c]
        if cc: print(f"  {c:13s} " + " ".join(f"{np.mean([x['discoverer']=='1' for x in cc if int(x['gen'])==g]):.2f}" for g in range(NG)))
    print("\nTraits by generation (mean over lineages): neutral, tinkering baseline, curiosity, parent-follow pref, parent-learn pref")
    for c in conds:
        for key in ('neutral_mean', 'tinker_base_mean', 'curiosity_mean', 'p_follow_par_mean', 'p_learn_par_mean'):
            if key not in G[0]: continue
            traj = [np.mean([float(g[key]) for g in G if g['cond'] == c and int(g['gen']) == gg]) for gg in range(NG)]
            if traj: print(f"  {c:13s} {key:18s}", ' '.join(f'{v:.3f}' for v in traj))
    print("\nPaired log change gen 1 -> last per lineage vs neutral control (Wilcoxon):")
    for c in conds:
        rows = {}
        for key in ('neutral_mean', 'tinker_base_mean', 'curiosity_mean', 'p_follow_par_mean', 'p_learn_par_mean'):
            if key not in G[0]: continue
            v = []
            for s in seeds:
                gg = sorted([g for g in G if g['cond'] == c and g['seed'] == s], key=lambda g: int(g['gen']))
                if gg: v.append(np.log(max(float(gg[-1][key]), 1e-6)) - np.log(max(float(gg[1][key]), 1e-6)))
            rows[key] = np.array(v)
        if not len(rows['neutral_mean']): continue
        out = f"  {c:13s} neutral {rows['neutral_mean'].mean():+.3f}"
        for k in rows:
            if k == 'neutral_mean': continue
            if c == 'curiosity_0' and k == 'curiosity_mean': continue
            try: p = stats.wilcoxon(rows[k], rows['neutral_mean']).pvalue
            except ValueError: p = 1.0
            out += f"; {k.replace('_mean','').replace('_base','')} {rows[k].mean():+.3f} (above neutral {int((rows[k] > rows['neutral_mean']).sum())}/{len(seeds)}, p={p:.3f})"
        print(out)
    print("\nChildhood (generations >= 1): share of childhood steps near parents / other adults / peers; choices; copies")
    for c in conds:
        gg = [g for g in G if g['cond'] == c and int(g['gen']) >= 1]
        cc = [x for x in C if x['cond'] == c and int(x['gen']) >= 1]
        if not gg or 'ch_steps' not in gg[0]: continue
        cs_ = sum(int(g['ch_steps']) for g in gg)
        if cs_ == 0:
            print(f"  {c:13s} no childhood"); continue
        cp = sum(int(g['ch_choice_parent']) for g in gg); co = sum(int(g['ch_choice_other']) for g in gg); cw = sum(int(g['ch_choice_own']) for g in gg)
        kp = sum(int(g['ch_copy_parent']) for g in gg); ko = sum(int(g['ch_copy_other_adult']) for g in gg); ke = sum(int(g['ch_copy_peer']) for g in gg)
        ad = sum(int(x['adult_steps']) for x in cc); an = sum(int(x['adult_near_par']) for x in cc)
        print(f"  {c:13s} near parents {sum(int(g['ch_near_par']) for g in gg)/cs_:.3f}, near other adults {sum(int(g['ch_near_adult']) for g in gg)/cs_:.3f}, near peers {sum(int(g['ch_near_peer']) for g in gg)/cs_:.3f}"
              f"; after childhood near parents {an/max(1,ad):.3f}"
              f" | move choices: parent {cp/(cp+co+cw) if cp+co+cw else float("nan"):.3f}, other creature {co/(cp+co+cw) if cp+co+cw else float("nan"):.3f}, own policy {cw/(cp+co+cw) if cp+co+cw else float("nan"):.3f}"
              f" | childhood copies: from parents {kp}, other adults {ko}, peers {ke} (parent share {kp/max(1,kp+ko+ke):.3f})")
    print("\nRatchet (OLS slope per generation, mean over lineages):")
    for c in conds:
        A, B, Wc, S, LS = [], [], [], [], []
        for s in seeds:
            gg = sorted([g for g in G if g['cond'] == c and g['seed'] == s], key=lambda g: int(g['gen']))
            if not gg: continue
            x = np.arange(len(gg))
            A.append(np.polyfit(x, [float(g['eats_cracked']) / (8 * max(1, float(g['mean_life_steps']))) for g in gg], 1)[0])
            sh = [float(g['sheltered']) / max(1, float(g['sheltered']) + float(g['wind_hits'])) for g in gg]
            Wc.append(np.polyfit(x, sh, 1)[0])
            ls = []
            for g in gg:
                a, b = float(g['lean_crack_val']), float(g['lean_food_val'])
                ls.append(a / (a + b) if a + b > 0 else 0)
            LS.append(np.polyfit(x, ls, 1)[0])
            S.append(np.polyfit(x, [np.mean([r['discoverer'] == '1' for r in C if r['cond'] == c and r['seed'] == s and r['gen'] == g['gen']]) for g in gg], 1)[0])
        if A: print(f"  {c:13s} cracked/step {np.mean(A):+.5f}  windbreak use {np.mean(Wc):+.4f}  lean cracked share {np.mean(LS):+.4f}  discoverer share {np.mean(S):+.4f}")
    print("\nReproduction: offspring slots of tinkerers (baseline above lineage-generation median) vs non-tinkerers; discoverers vs others")
    for c in conds:
        cc = [x for x in C if x['cond'] == c]
        if not cc or 'parent1' not in cc[0]: continue
        off = Counter()
        for x in cc:
            if int(x['gen']) == 0: continue
            for p in (x['parent1'], x['parent2']): off[(x['seed'], int(x['gen']) - 1, p)] += 1
        rows = [(x, off[(x['seed'], int(x['gen']), x['cid'])]) for x in cc if int(x['gen']) < NG - 1]
        groups = defaultdict(list)
        for x, o in rows: groups[(x['seed'], x['gen'])].append((x, o))
        diffs = defaultdict(list)
        for (s, _), grp in groups.items():
            tb = np.array([float(x['tinker_base']) for x, o in grp]); hi = tb > np.median(tb)
            h = [o for (x, o), f in zip(grp, hi) if f]; l = [o for (x, o), f in zip(grp, hi) if not f]
            diffs[s].append(np.mean(h) - np.mean(l))
        dt = np.array([np.mean(diffs[s]) for s in seeds])
        d = [o for x, o in rows if x['discoverer'] == '1']; nd = [o for x, o in rows if x['discoverer'] != '1']
        rho = stats.spearmanr([float(x['tinker_base']) for x, o in rows], [o for x, o in rows])
        print(f"  {c:13s} tinkerers minus non-tinkerers {dt.mean():+.3f} (higher in {int((dt>0).sum())}/{len(seeds)}); Spearman tinkering vs slots {rho[0]:+.3f};"
              f" discoverers {np.mean(d) if d else float('nan'):.2f} (n {len(d)}) vs others {np.mean(nd):.2f}")
    print("\nContagion cascades:")
    for c in conds:
        kk = [k for k in K if k['cond'] == c]
        print(f"  {c:13s} cascade rows {len(kk)}")
