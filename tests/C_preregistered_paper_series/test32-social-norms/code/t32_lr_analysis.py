"""Test 32 learning-rate analysis (pilot 3 onward): per-creature heritable outcome-learning rate.
Usage: cd code && /workspace/ll-venv/bin/python t32_lr_analysis.py ../pilot3 pilot3 > ../pilot3/pilot3_lr_analysis.txt

Planned secondary analysis (DESIGN.md / draft PLAN.md): learning rate vs norm leadership.
  feature per cell   non-seeded feature with the largest |change of the cell-mean group weight, gen 0 -> gen 9|.
  contribution_i     (end-of-life w_i - start-of-life w_i) / 8 on that feature, signed in the direction the cell moved.
  outcome-only       same, using only the change from outcome learning (dw_learn).
  models             social: the top-2 token earners at the end of generations 0-8 (the creatures newcomers copy).
"""
import csv, sys
import numpy as np
from scipy import stats

F = ("respect", "kindness", "cooperation", "near_peer", "explore", "rest", "look", "reciprocity")
NS = F[3:]
A = ("core_plus_three", "capacity_control")
T = ("social", "inherit", "none")


def vec(s):
    return np.array([float(v) for v in s.split()])


def main():
    d, tag = sys.argv[1], sys.argv[2]
    G = list(csv.DictReader(open(f"{d}/{tag}_generations.csv")))
    C = list(csv.DictReader(open(f"{d}/{tag}_creatures.csv")))
    seeds = sorted(set(int(x["seed"]) for x in G))
    sel = lambda rows, a, t: [x for x in rows if x["arch"] == a and x["trans"] == t]

    print("== Unseeded-norm criterion per lineage (longest run of gens with |w|>=0.5 and act share>=1%) ==")
    for a in A:
        for t in T:
            out = []
            for s in seeds:
                rr = sorted([x for x in sel(G, a, t) if int(x["seed"]) == s], key=lambda x: int(x["gen"]))
                best = {}
                for k in NS:
                    run = b = 0
                    for x in rr:
                        ok = abs(float(x["w_" + k])) >= 0.5 and float(x["feat_rate_" + k]) >= 0.01
                        run = run + 1 if ok else 0
                        b = max(b, run)
                    if b:
                        best[k] = b
                out.append(f"{s}:{best if best else '-'}")
            print(a[:5], t, " ".join(out))

    print("\n== Learning rate by generation (mean / SD across creatures, pooled over seeds) ==")
    allr = [float(c["lr"]) for c in C]
    for a in A:
        for t in T:
            cc = sel(C, a, t)
            line = []
            for g in range(10):
                lr = np.array([float(c["lr"]) for c in cc if int(c["gen"]) == g])
                line.append(f"g{g}:{lr.mean():.4f}/{lr.std():.4f}")
            sl = []
            for s in seeds:
                m = [np.mean([np.log(float(c["lr"])) for c in cc if int(c["gen"]) == g and int(c["seed"]) == s]) for g in range(10)]
                sl.append(float(np.polyfit(range(10), m, 1)[0]))
            lr9 = [float(c["lr"]) for c in cc if int(c["gen"]) == 9]
            print(a[:5], t, " ".join(line),
                  f"| slope of mean log lr {np.mean(sl):+.4f}/gen (per lineage {[round(x, 3) for x in sl]}); "
                  f"gen9 range {min(lr9):.3f}-{max(lr9):.3f}")
    print(f"overall lr range {min(allr):.4f}-{max(allr):.4f}; creatures at clip bounds 0.01/0.20: "
          f"{sum(1 for v in allr if v <= 0.0101 or v >= 0.1999)}")
    L = [c for c in C if int(c["gen"]) > 0]
    print(f"newcomers whose two genetic parents are the same creature: {sum(1 for c in L if c['gene_parent'] == c['gene_parent2'])} of {len(L)}")

    print("\n== Selection on the learning rate (genetic parents chosen by tokens earned + 1) ==")
    for a in A:
        for t in T:
            cc = sel(C, a, t)
            idx = {(int(c["seed"]), int(c["gen"]), int(c["cid"])): c for c in cc}
            diffs = []
            for s in seeds:
                for g in range(9):
                    grp = [idx[(s, g, i)] for i in range(8)]
                    kids = np.array([int(c["gene_kids"]) for c in grp]); l = np.array([float(c["lr"]) for c in grp])
                    if kids.sum():
                        diffs.append((kids * l).sum() / kids.sum() - l.mean())
            lr = np.array([float(c["lr"]) for c in cc]); tin = np.array([float(c["tokens_in"]) for c in cc])
            early = [c for c in cc if int(c["gen"]) < 9]
            gk = np.array([int(c["gene_kids"]) for c in early]); lrk = np.array([float(c["lr"]) for c in early])
            print(a[:5], t, f"kids-weighted genetic-parent lr minus group mean lr: {np.mean(diffs):+.4f}; "
                  f"corr(lr, genetic kids) r={stats.pearsonr(lrk, gk)[0]:+.3f}; corr(lr, tokens received) r={stats.pearsonr(lr, tin)[0]:+.3f}")

    print("\n== Learning rate vs contribution to the group-mean shift on the non-seeded feature that moved most ==")
    for a in A:
        for t in T:
            gg = sel(G, a, t)
            gm = {k: np.mean([float(x["w_" + k]) for x in gg if x["gen"] == "9"]) - np.mean([float(x["w_" + k]) for x in gg if x["gen"] == "0"]) for k in NS}
            k = max(NS, key=lambda k: abs(gm[k])); ki = F.index(k); sgn = np.sign(gm[k])
            cc = sel(C, a, t)
            lr = np.array([float(c["lr"]) for c in cc])
            con = np.array([vec(c["dw_life"])[ki] for c in cc]) * sgn / 8
            cl = np.array([vec(c["dw_learn"])[ki] for c in cc]) * sgn / 8

            def dm(v):
                v = v.copy()
                for s in seeds:
                    for g in range(10):
                        m = np.array([int(c["seed"]) == s and int(c["gen"]) == g for c in cc])
                        v[m] -= v[m].mean()
                return v
            p1 = stats.pearsonr(lr, con); sp = stats.spearmanr(lr, con)[0]
            d1 = stats.pearsonr(dm(lr), dm(con)); p2 = stats.pearsonr(lr, cl); d2 = stats.pearsonr(dm(lr), dm(cl))
            med = np.median(lr)
            print(f"{a[:5]} {t:8s} feature {k} (cell shift {gm[k]:+.2f}); r(lr, life contribution) {p1[0]:+.3f} p {p1[1]:.3g}, "
                  f"spearman {sp:+.3f}; within-generation demeaned {d1[0]:+.3f} p {d1[1]:.3g}; "
                  f"r(lr, outcome-only contribution) {p2[0]:+.3f}, demeaned {d2[0]:+.3f}; "
                  f"mean signed contribution fast half {con[lr > med].mean():+.4f} vs slow half {con[lr <= med].mean():+.4f}; n={len(cc)}")

    print("\n== Are social-copying models faster learners? ==")
    for a in A:
        cc = sel(C, a, "social")
        mod = [c for c in cc if int(c["top2"]) == 1 and int(c["gen"]) < 9]
        oth = [c for c in cc if int(c["top2"]) == 0 and int(c["gen"]) < 9]
        lm = np.array([float(c["lr"]) for c in mod]); lo = np.array([float(c["lr"]) for c in oth])
        idx = {(int(c["seed"]), int(c["gen"]), int(c["cid"])): c for c in cc}
        pm, po = [], []
        for s in seeds:
            for g in range(9):
                grp = [idx[(s, g, i)] for i in range(8)]
                rk = stats.rankdata([float(c["lr"]) for c in grp]) / 8
                for c, r_ in zip(grp, rk):
                    (pm if int(c["top2"]) == 1 else po).append(r_)
        dl = [np.mean([float(c["lr"]) for c in mod if int(c["seed"]) == s]) - np.mean([float(c["lr"]) for c in oth if int(c["seed"]) == s]) for s in seeds]
        early = [c for c in cc if int(c["gen"]) < 9]
        cp = np.array([int(c["n_copied"]) for c in early]); lc = np.array([float(c["lr"]) for c in early])
        print(f"{a[:5]} social: top-2 earners mean lr {lm.mean():.4f} (n {len(lm)}) vs others {lo.mean():.4f} (n {len(lo)}); "
              f"diff {lm.mean() - lo.mean():+.4f}; per-lineage diffs {[round(float(x), 4) for x in dl]}; "
              f"Mann-Whitney p {stats.mannwhitneyu(lm, lo).pvalue:.3f} (creatures not independent); "
              f"within-group lr percentile top-2 {np.mean(pm):.3f} vs others {np.mean(po):.3f}; "
              f"copied-count-weighted mean lr {(cp * lc).sum() / cp.sum():.4f} vs all {lc.mean():.4f}; "
              f"corr(lr, times copied) {stats.pearsonr(lc, cp)[0]:+.3f}")
    for a in A:
        cc = [c for c in sel(C, a, "inherit") if int(c["gen"]) < 9]
        cp = np.array([int(c["n_copied"]) for c in cc]); lc = np.array([float(c["lr"]) for c in cc])
        print(f"{a[:5]} inherit: offspring-count-weighted mean lr of rule/brain parents {(cp * lc).sum() / cp.sum():.4f} "
              f"vs all {lc.mean():.4f}; corr(lr, offspring) {stats.pearsonr(lc, cp)[0]:+.3f}")


if __name__ == "__main__":
    main()
