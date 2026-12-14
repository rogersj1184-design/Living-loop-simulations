"""Test 32 analysis: pilot checks and (later) the planned confirmatory analysis.
Usage: cd code && /workspace/ll-venv/bin/python t32_analyze.py ../pilot pilot > ../pilot/pilot_summary.txt

Definitions (fixed in DESIGN.md / PLAN.md before any confirmatory data):
  seeded features    respect, kindness, cooperation
  non-seeded         near_peer, explore, rest, look, reciprocity
  unseeded norm      a non-seeded feature k whose group-mean token weight |w_k| >= 0.5 for >= 3 consecutive
                     generations, AND whose act occurs in >= 1% of observation opportunities in those generations.
  norm agreement     1 / (1 + mean pairwise Euclidean distance between creatures' 8-weight token rules), end of generation.
  norm persistence   cosine similarity between the group-mean token-rule vector at generation g and g+1, averaged.
  seeded retention   mean of the 3 seeded weights at the final generation minus at generation 0.
  norm complexity    number of the 8 features with |group-mean weight| >= 0.5.
  ratchet            OLS slope over generations of group_score = (mean life steps / GEN_STEPS) x (mean battery).
"""
import csv, sys
import numpy as np

FEATURES = ("respect", "kindness", "cooperation", "near_peer", "explore", "rest", "look", "reciprocity")
NONSEEDED = FEATURES[3:]
ARCHS = ("core_plus_three", "capacity_control")
TRANS = ("social", "inherit", "none")
UNSEEDED_W, UNSEEDED_RUN, UNSEEDED_RATE = 0.5, 3, 0.01


def load(d, tag):
    G = list(csv.DictReader(open(f"{d}/{tag}_generations.csv")))
    C = list(csv.DictReader(open(f"{d}/{tag}_creatures.csv")))
    T = list(csv.DictReader(open(f"{d}/{tag}_transmission.csv")))
    return G, C, T


def lineage_metrics(rows):
    rows = sorted(rows, key=lambda r: int(r["gen"]))
    gens = np.array([int(r["gen"]) for r in rows], float)
    W = np.array([[float(r["w_" + f]) for f in FEATURES] for r in rows])
    score = np.array([float(r["group_score"]) for r in rows])
    slope = float(np.polyfit(gens, score, 1)[0]) if len(gens) > 1 else np.nan
    pers = []
    for i in range(1, len(W)):
        a, b = W[i - 1], W[i]
        pers.append(float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)))
    unseeded = []
    for k, f in enumerate(FEATURES):
        if f not in NONSEEDED:
            continue
        run = 0
        for i, r in enumerate(rows):
            ok = abs(W[i, k]) >= UNSEEDED_W and float(r["feat_rate_" + f]) >= UNSEEDED_RATE
            run = run + 1 if ok else 0
            if run >= UNSEEDED_RUN:
                unseeded.append(f); break
    half = len(rows) // 2
    return dict(
        ratchet_slope=slope,
        score_early=float(score[:half].mean()), score_late=float(score[-half:].mean()),
        persistence=float(np.mean(pers)) if pers else np.nan,
        agreement=float(np.mean([float(r["agreement_dist"]) for r in rows])),
        agreement_last=float(rows[-1]["agreement_dist"]),
        seeded_retention=float(W[-1, :3].mean() - W[0, :3].mean()),
        complexity_last=int((np.abs(W[-1]) >= 0.5).sum()),
        unseeded=unseeded,
        survival=float(np.mean([float(r["survived"]) for r in rows]) / 8.0),
        survival_last=float(np.mean([float(r["survived"]) for r in rows[-3:]]) / 8.0),
        tokens=float(np.mean([float(r["tokens_given"]) for r in rows])),
        W=W, rows=rows)


def perm_paired(d, rng, n=10000):
    d = np.asarray(d, float)
    obs = d.mean()
    signs = rng.choice([-1.0, 1.0], size=(n, len(d)))
    null = (signs * d).mean(axis=1)
    return obs, float((1 + np.sum(np.abs(null) >= abs(obs) - 1e-15)) / (1 + n))


def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); adj = [0.0] * m; run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj


def main():
    d, tag = sys.argv[1], sys.argv[2]
    G, C, T = load(d, tag)
    seeds = sorted(set(int(r["seed"]) for r in G))
    print(f"Test 32 - social norms: {tag} analysis")
    print(f"Lineage seeds: {seeds}; generations per lineage: {1 + max(int(r['gen']) for r in G)}; group size 8")
    M = {}
    for a in ARCHS:
        for t in TRANS:
            for s in seeds:
                rows = [r for r in G if r["arch"] == a and r["trans"] == t and int(r["seed"]) == s]
                if rows:
                    M[(a, t, s)] = lineage_metrics(rows)

    print("\n== Per cell (mean over lineage seeds) ==")
    print(f"{'arch':17s} {'trans':8s} {'surv':>5s} {'survL3':>6s} {'tokens':>7s} {'score0':>7s} {'scoreL':>7s} {'slope':>8s} "
          f"{'agree':>6s} {'persist':>7s} {'seedRet':>7s} {'cmplx':>5s} unseeded")
    for a in ARCHS:
        for t in TRANS:
            ms = [M[(a, t, s)] for s in seeds if (a, t, s) in M]
            if not ms:
                continue
            un = sorted(set(u for m in ms for u in m["unseeded"]))
            f = lambda k: np.mean([m[k] for m in ms])
            print(f"{a:17s} {t:8s} {f('survival'):5.2f} {f('survival_last'):6.2f} {f('tokens'):7.0f} "
                  f"{np.mean([float(m['rows'][0]['group_score']) for m in ms]):7.3f} {f('score_late'):7.3f} {f('ratchet_slope'):+8.4f} "
                  f"{f('agreement'):6.3f} {f('persistence'):7.4f} {f('seeded_retention'):+7.3f} {f('complexity_last'):5.2f} "
                  f"{','.join(un) if un else 'none'} ({sum(1 for m in ms if m['unseeded'])}/{len(ms)} lineages)")

    print("\n== Survival and deaths per cell (creature-lives) ==")
    for a in ARCHS:
        for t in TRANS:
            cc = [c for c in C if c["arch"] == a and c["trans"] == t]
            if not cc:
                continue
            deaths = {}
            for c in cc:
                deaths[c["death"]] = deaths.get(c["death"], 0) + 1
            print(f"  {a:17s} {t:8s} n={len(cc)} {deaths}")

    print("\n== Transmission check (newborn vs its source) ==")
    for a in ARCHS:
        for t in ("social", "inherit"):
            tt = [x for x in T if x["arch"] == a and x["trans"] == t and x["tok_cos_to_source"] != ""]
            if tt:
                print(f"  {a:17s} {t:8s} token-rule cosine to source {np.mean([float(x['tok_cos_to_source']) for x in tt]):.3f}; "
                      f"mean |brain w - source| {np.mean([float(x['w_dist_to_source']) for x in tt]):.3f}; "
                      f"top-2 tokens {np.mean([float(x['top2_tokens']) for x in tt]):.0f} vs group mean {np.mean([float(x['mean_tokens']) for x in tt]):.0f}")

    print("\n== Token-rule weights by generation (group means, averaged over seeds) ==")
    for a in ARCHS:
        for t in TRANS:
            print(f"  {a} / {t}")
            for g in sorted(set(int(r["gen"]) for r in G)):
                rr = [r for r in G if r["arch"] == a and r["trans"] == t and int(r["gen"]) == g]
                if rr:
                    print(f"    g{g:<2d} " + " ".join(f"{f[:5]}={np.mean([float(r['w_' + f]) for r in rr]):+.2f}" for f in FEATURES)
                          + " | act rates " + " ".join(f"{f[:5]}={np.mean([float(r['feat_rate_' + f]) for r in rr]):.3f}" for f in FEATURES))

    print("\n== Behavior by generation (mean over seeds): LOOK share of observed acts, builds+deposits, mutual token pairs ==")
    for a in ARCHS:
        for t in TRANS:
            line = []
            for g in sorted(set(int(r["gen"]) for r in G)):
                rr = [r for r in G if r["arch"] == a and r["trans"] == t and int(r["gen"]) == g]
                if rr:
                    line.append(f"g{g}:{np.mean([float(r['feat_rate_look']) for r in rr]):.2f}/"
                                f"{np.mean([float(r['builds']) + float(r['deposits']) for r in rr]):.1f}")
            print(f"  {a:17s} {t:8s} " + " ".join(line))

    print("\n== Planned contrasts (paired by lineage seed; sign-flip permutation, 10,000; Holm) ==")
    rng = np.random.default_rng(32)
    tests = []
    def contrast(label, key, c1, c2):
        pairs = [(M[(c1[0], c1[1], s)][key], M[(c2[0], c2[1], s)][key]) for s in seeds if (c1[0], c1[1], s) in M and (c2[0], c2[1], s) in M]
        dd = [p[0] - p[1] for p in pairs]
        est, p = perm_paired(dd, rng)
        tests.append((label, est, p, float(np.std(dd, ddof=1)) if len(dd) > 1 else np.nan, len(dd)))
    c3s, caps = ("core_plus_three", "social"), ("capacity_control", "social")
    contrast("H1 ratchet slope: social - inherit (core_plus_three)", "ratchet_slope", c3s, ("core_plus_three", "inherit"))
    contrast("H2 ratchet slope: social - inherit (capacity_control)", "ratchet_slope", caps, ("capacity_control", "inherit"))
    contrast("H3 ratchet slope: social core_plus_three - social capacity_control", "ratchet_slope", c3s, caps)
    contrast("S1 agreement: social - inherit (core_plus_three)", "agreement", c3s, ("core_plus_three", "inherit"))
    contrast("S2 persistence: social - inherit (core_plus_three)", "persistence", c3s, ("core_plus_three", "inherit"))
    adj = holm([t[2] for t in tests[:3]])
    for i, (label, est, p, sd, n) in enumerate(tests):
        h = f", Holm {adj[i]:.4f}" if i < 3 else ""
        print(f"  {label}: est {est:+.4f}, p {p:.4f}{h}; paired SD {sd:.4f}; n={n}")
    print("  (pilot contrasts are descriptive only; n is far too small for inference)")


if __name__ == "__main__":
    main()
