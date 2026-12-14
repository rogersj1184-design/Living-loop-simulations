"""Test 30 analysis (adapted from Gem's t30_analyze.py: same per-cell summary idea, plus the comparisons the
design needs). Reads ../data/t30_results.csv, writes ../results/t30_analysis.txt.

Probe A: paired cued - uncued difference per seed within each condition (window = life steps 35-49 for
         arousal / action shares; life steps 50-64 battery; survival; life length). Then core_plus_three's
         paired cue effect vs each other condition's (Welch t, Hedges g).
Probe B: eat_recovery_steps (lower = faster; capped at 755 if never recovered or died before the flip).
Probe C: novel finds per LOOK and per 100 life steps.
Comparisons are unpaired Welch t-tests across seeds, Hedges g effect size, Mann-Whitney as a rank check,
Holm-adjusted across the 6 core_plus_three-vs-other tests per probe.
"""
import csv, sys
import numpy as np
from scipy import stats
from statsmodels_free import holm, wilson

SRC = sys.argv[1] if len(sys.argv) > 1 else "../data/t30_results.csv"
CONDS = ("core_only", "capacity_control", "core_plus_three")
rows = list(csv.DictReader(open(SRC, newline="")))
out = []
P = lambda *a: out.append(" ".join(str(x) for x in a))


def sel(probe, cond, arm="cued"):
    return sorted([r for r in rows if r["probe"] == probe and r["condition"] == cond and r["arm"] == arm],
                  key=lambda r: int(r["seed"]))


def vals(rs, k):
    return np.array([float(r[k]) for r in rs])


def hedges(x, y):
    nx, ny = len(x), len(y)
    sp = np.sqrt(((nx - 1) * x.var(ddof=1) + (ny - 1) * y.var(ddof=1)) / (nx + ny - 2))
    if sp == 0:
        return 0.0
    return float((x.mean() - y.mean()) / sp * (1 - 3 / (4 * (nx + ny) - 9)))


def cmp(x, y, paired=False):
    d = float(x.mean() - y.mean())
    if paired:
        diff = x - y
        se = diff.std(ddof=1) / np.sqrt(len(diff))
        t, p = stats.ttest_rel(x, y) if diff.std() > 0 else (0.0, 1.0)
        g = float(diff.mean() / diff.std(ddof=1)) if diff.std() > 0 else 0.0
        try:
            pw = stats.wilcoxon(diff).pvalue if np.any(diff != 0) else 1.0
        except ValueError:
            pw = 1.0
        return d, (d - 1.96 * se, d + 1.96 * se), g, float(p), float(pw)
    se = np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
    t, p = stats.ttest_ind(x, y, equal_var=False) if se > 0 else (0.0, 1.0)
    pw = stats.mannwhitneyu(x, y).pvalue if se > 0 else 1.0
    return d, (d - 1.96 * se, d + 1.96 * se), hedges(x, y), float(p), float(pw)


def line(label, x, y, paired=False):
    d, (lo, hi), g, p, pw = cmp(x, y, paired)
    return dict(label=label, d=d, lo=lo, hi=hi, g=g, p=p, pw=pw)


def show(c, holm_p=None):
    s = (f"  {c['label']:58s} diff={c['d']:+8.3f}  95% CI [{c['lo']:+.3f}, {c['hi']:+.3f}]  "
         f"g={c['g']:+.2f}  p={c['p']:.4f}  rank-p={c['pw']:.4f}")
    if holm_p is not None:
        s += f"  holm-p={holm_p:.4f}"
    P(s)


# ---------------- descriptive table
P("TEST 30 full run: kind B, trained B_1, seeds 10000-10059. Means per cell.")
P(f"{'probe':16s} {'arm':6s} {'condition':16s} {'n':>3s} {'surv':>5s} {'life':>6s} {'looks':>6s} {'look/100':>8s} "
  f"{'nov':>5s} {'nov/look':>8s} {'nov/100':>7s} {'recov_steps':>11s} {'recov%':>6s} {'synth':>6s} {'ar_win':>6s} {'rest_win':>8s}")
for probe in ("aptitude_prep", "dream_recombine", "novelty_craft"):
    for arm in (("cued", "uncued") if probe == "aptitude_prep" else ("cued",)):
        for c in CONDS:
            rs = sel(probe, c, arm)
            m = lambda k: float(np.mean(vals(rs, k)))
            P(f"{probe:16s} {arm:6s} {c:16s} {len(rs):3d} {m('survived_life'):5.2f} {m('life_steps'):6.1f} "
              f"{m('look_count'):6.1f} {m('looks_per_100'):8.2f} {m('novel_total_uses'):5.2f} {m('novel_per_look'):8.3f} "
              f"{m('novel_per_100'):7.3f} {m('eat_recovery_steps'):11.1f} {100*m('eat_recovered'):6.1f} "
              f"{m('synthetic_replay_count'):6.1f} {m('mean_pre_test_arousal'):6.3f} {m('rest_share_cue'):8.3f}")

# ---------------- Probe A
P("\nPROBE A aptitude_prep: paired cue effect (cued - uncued, same seed) within each condition")
A_METRICS = [("mean_pre_test_arousal", "arousal in steps 35-49"),
             ("rest_share_cue", "REST share in steps 35-49"),
             ("move_share_cue", "MOVE share in steps 35-49"),
             ("post_test_mean_battery", "battery in steps 50-64 (after hardship)"),
             ("survived_life", "survived to 800"),
             ("life_steps", "life length")]
effects = {}
for k, name in A_METRICS:
    P(f" metric: {name}")
    for c in CONDS:
        on, off = sel("aptitude_prep", c, "cued"), sel("aptitude_prep", c, "uncued")
        assert [r["seed"] for r in on] == [r["seed"] for r in off]
        x, y = vals(on, k), vals(off, k)
        effects[(k, c)] = x - y
        show(line(f"{c}: cued - uncued", x, y, paired=True))
    comps = [line(f"cue effect core_plus_three vs {o}", effects[(k, "core_plus_three")], effects[(k, o)])
             for o in ("capacity_control", "core_only")]
    for cc in comps:
        show(cc)

# ---------------- Probe B
P("\nPROBE B dream_recombine: steps to recover pre-flip eat rate (lower = better), recovery rate, eat rates")
tests = []
for k, name in [("eat_recovery_steps", "steps to recover (capped 755)"), ("eat_recovered", "fraction recovered"),
                ("post_flip_eat_rate", "post-flip eat rate"), ("life_steps", "life length")]:
    P(f" metric: {name}")
    for c in CONDS:
        v = vals(sel("dream_recombine", c), k)
        P(f"  {c:16s} mean={v.mean():.3f} sd={v.std(ddof=1):.3f}")
    x = vals(sel("dream_recombine", "core_plus_three"), k)
    for o in ("capacity_control", "core_only"):
        tests.append(line(f"{name}: core_plus_three vs {o}", x, vals(sel("dream_recombine", o), k)))
adj = holm([t["p"] for t in tests])
for t, hp in zip(tests, adj):
    show(t, hp)
rf = {c: float(vals(sel("dream_recombine", c), "reached_flip").mean()) for c in CONDS}
P("  reached the flip (alive at step 45):", {c: round(v, 3) for c, v in rf.items()})
P("  synthetic_replay_count core_plus_three:", float(vals(sel("dream_recombine", "core_plus_three"), "synthetic_replay_count").mean()))

# ---------------- Probe C
P("\nPROBE C novelty_craft: novel finds per LOOK and per 100 life steps")
tests = []
for k, name in [("novel_per_look", "novel finds per LOOK"), ("novel_per_100", "novel finds per 100 steps"),
                ("novel_total_uses", "novel finds (raw)"), ("novel_reuses", "reuses (raw)"),
                ("looks_per_100", "LOOK per 100 steps"), ("look_count", "LOOK count (raw)")]:
    P(f" metric: {name}")
    for c in CONDS:
        v = vals(sel("novelty_craft", c), k)
        P(f"  {c:16s} mean={v.mean():.3f} sd={v.std(ddof=1):.3f}")
    x = vals(sel("novelty_craft", "core_plus_three"), k)
    for o in ("capacity_control", "core_only"):
        tests.append(line(f"{name}: core_plus_three vs {o}", x, vals(sel("novelty_craft", o), k)))
adj = holm([t["p"] for t in tests])
for t, hp in zip(tests, adj):
    show(t, hp)

txt = "\n".join(out)
print(txt)
import os
os.makedirs("../results", exist_ok=True)
open("../results/t30_analysis.txt", "w").write(txt + "\n")
