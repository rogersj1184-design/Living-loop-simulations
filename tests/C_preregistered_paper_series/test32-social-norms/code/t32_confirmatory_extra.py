"""Test 32 confirmatory: remaining pre-registered secondary items not printed by t32_analyze.py.
Usage: cd code && /workspace/ll-venv/bin/python t32_confirmatory_extra.py ../confirmatory confirmatory
Unseeded-norm counts per cell with Wilson 95% CIs; Fisher exact tests social vs inherit and social vs none;
decision-rule checks (survival over last 3 generations; SD of group_score across lineages within cell);
secondary contrasts social vs inherit and core_plus_three vs capacity_control on agreement, persistence,
seeded retention, complexity; social vs none and inherit vs none on the ratchet slope (descriptive);
group score gen 0 and gen 9; unseeded norms by feature."""
import csv, sys
import numpy as np
from scipy import stats
sys.path.insert(0, ".")
import t32_analyze as AN

d, tag = sys.argv[1], sys.argv[2]
G, C, T = AN.load(d, tag)
seeds = sorted(set(int(r["seed"]) for r in G))
M = {}
for a in AN.ARCHS:
    for t in AN.TRANS:
        for s in seeds:
            rows = [r for r in G if r["arch"] == a and r["trans"] == t and int(r["seed"]) == s]
            if rows:
                M[(a, t, s)] = AN.lineage_metrics(rows)

def wilson(k, n, z=1.959964):
    p = k / n; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h

print("== Unseeded norms per cell: lineages with >= 1, Wilson 95% CI, by feature ==")
cnt = {}
for a in AN.ARCHS:
    for t in AN.TRANS:
        ms = [M[(a, t, s)] for s in seeds]
        k = sum(1 for m in ms if m["unseeded"]); n = len(ms); cnt[(a, t)] = (k, n)
        feats = {}
        for m in ms:
            for u in m["unseeded"]:
                feats[u] = feats.get(u, 0) + 1
        lo, hi = wilson(k, n)
        print(f"  {a:17s} {t:8s} {k}/{n}  Wilson 95% CI [{lo:.3f}, {hi:.3f}]  by feature {feats if feats else '-'}")
print("== Fisher exact (descriptive) ==")
for a in AN.ARCHS:
    for t2 in ("inherit", "none"):
        k1, n1 = cnt[(a, "social")]; k2, n2 = cnt[(a, t2)]
        p = stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]
        print(f"  {a:17s} social {k1}/{n1} vs {t2} {k2}/{n2}: p {p:.5f}")

print("== Decision-rule checks ==")
for a in AN.ARCHS:
    for t in AN.TRANS:
        ms = [M[(a, t, s)] for s in seeds]
        surv3 = np.mean([m["survival_last"] for m in ms])
        sds = []
        for g in range(10):
            v = [float(r["group_score"]) for s in seeds for r in M[(a, t, s)]["rows"] if int(r["gen"]) == g]
            sds.append(np.std(v, ddof=1))
        allv = [float(r["group_score"]) for s in seeds for r in M[(a, t, s)]["rows"]]
        s0 = np.mean([float(M[(a, t, s)]["rows"][0]["group_score"]) for s in seeds])
        s9 = np.mean([float(M[(a, t, s)]["rows"][-1]["group_score"]) for s in seeds])
        print(f"  {a:17s} {t:8s} survival last 3 gens {surv3:.3f}; SD group_score across lineages per gen min {min(sds):.4f} max {max(sds):.4f}; "
              f"pooled SD {np.std(allv, ddof=1):.4f}; score gen0 {s0:.3f} gen9 {s9:.3f}")

rng = np.random.default_rng(32)
def paired(label, c1, c2, key):
    dd = [M[(c1[0], c1[1], s)][key] - M[(c2[0], c2[1], s)][key] for s in seeds]
    est, p = AN.perm_paired(dd, rng)
    print(f"  {label}: est {est:+.4f}, p {p:.4f}; paired SD {np.std(dd, ddof=1):.4f}; n={len(dd)}")

print("== Secondary contrasts (descriptive, not Holm) ==")
for key in ("agreement", "persistence", "seeded_retention", "complexity_last"):
    for a in AN.ARCHS:
        paired(f"{key}: social - inherit ({a})", (a, "social"), (a, "inherit"), key)
    for t in AN.TRANS:
        paired(f"{key}: core_plus_three - capacity_control ({t})", ("core_plus_three", t), ("capacity_control", t), key)
for a in AN.ARCHS:
    paired(f"ratchet slope: social - none ({a})", (a, "social"), (a, "none"), "ratchet_slope")
    paired(f"ratchet slope: inherit - none ({a})", (a, "inherit"), (a, "none"), "ratchet_slope")
