"""Test 30b analysis. Reads ../data/t30b_results.csv, writes ../results/t30b_analysis.txt.
Probe A: paired cued - uncued (same seed), only seeds where BOTH arms were alive at the final cue window (step 140).
Probe B: recovery steps only among creatures alive at T_FLIP+200; slope among those alive at T_FLIP+100; survival logged.
Probe C: novel uses per non-LOOK action, discovery rate, reuse after discovery; LOOK rate as action-mix check.
Welch t (unpaired) / paired t, Hedges g, rank tests, 95% CIs, Holm across each probe's comparison family."""
import csv, sys
import numpy as np
from scipy import stats
from statsmodels_free import holm

rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "../data/t30b_results.csv", newline="")))
CONDS = ("core_only", "capacity_control", "core_plus_three")
out = []
P = lambda *x: out.append(" ".join(str(v) for v in x))

def sel(probe, cond, arm="cued"):
    return sorted([r for r in rows if r["probe"] == probe and r["condition"] == cond and r["arm"] == arm],
                  key=lambda r: int(r["seed"]))
def v(rs, k):
    return np.array([float(r[k]) for r in rs if r[k] not in ("", "nan")])
def hedges(x, y):
    nx, ny = len(x), len(y)
    sp = np.sqrt(((nx-1)*x.var(ddof=1) + (ny-1)*y.var(ddof=1)) / (nx+ny-2)) if nx+ny > 2 else 0
    return float((x.mean()-y.mean())/sp*(1-3/(4*(nx+ny)-9))) if sp > 0 else 0.0
def test(x, y, paired=False):
    if len(x) < 3 or len(y) < 3:
        return None
    d = float(x.mean()-y.mean())
    if paired:
        df = x-y; se = df.std(ddof=1)/np.sqrt(len(df))
        p = float(stats.ttest_rel(x, y).pvalue) if df.std() > 0 else 1.0
        g = float(df.mean()/df.std(ddof=1)) if df.std() > 0 else 0.0
        pr = float(stats.wilcoxon(df).pvalue) if np.any(df != 0) else 1.0
    else:
        se = np.sqrt(x.var(ddof=1)/len(x) + y.var(ddof=1)/len(y))
        p = float(stats.ttest_ind(x, y, equal_var=False).pvalue) if se > 0 else 1.0
        g = hedges(x, y)
        pr = float(stats.mannwhitneyu(x, y).pvalue) if se > 0 else 1.0
    return dict(d=d, lo=d-1.96*se, hi=d+1.96*se, g=g, p=p, pr=pr, n=(len(x), len(y)))
def show(label, t, hp=None):
    if t is None:
        P(f"  {label:62s} too few observations"); return
    s = (f"  {label:62s} n={t['n'][0]}/{t['n'][1]} diff={t['d']:+8.3f} 95% CI [{t['lo']:+.3f}, {t['hi']:+.3f}] "
         f"g={t['g']:+.2f} p={t['p']:.4f} rank-p={t['pr']:.4f}")
    P(s + (f" holm-p={hp:.4f}" if hp is not None else ""))

P("TEST 30b full run: kind B, trained B_1, seeds 10000-10059. Cell means.")
P(f"{'probe':16s} {'arm':6s} {'condition':16s} {'surv':>5s} {'life':>6s} {'look/100':>8s}")
for pr in ("aptitude_prep", "dream_recombine", "novelty_craft"):
    for arm in (("cued", "uncued") if pr == "aptitude_prep" else ("cued",)):
        for c in CONDS:
            rs = sel(pr, c, arm)
            P(f"{pr:16s} {arm:6s} {c:16s} {v(rs,'survived_life').mean():5.2f} {v(rs,'life_steps').mean():6.1f} {v(rs,'looks_per_100').mean():8.2f}")

# ---------------- A
P("\nPROBE A aptitude_prep (5 drills + final cue window 140-154, test hardship from 155)")
P(" alive at step 140 / completed final window, and cue-column weight change up to step 140:")
for c in CONDS:
    for arm in ("cued", "uncued"):
        rs = sel("aptitude_prep", c, arm)
        P(f"  {c:16s} {arm:6s} alive@140={v(rs,'alive_at_final_cue').mean():.2f} "
          f"full window={np.mean([float(r['final_window_steps'])>=15 for r in rs]):.2f} "
          f"cue-col |dw|={np.nanmean(v(rs,'cue_w_change_to_final')):.4f}")
pairs = {}
for c in CONDS:
    on = {int(r["seed"]): r for r in sel("aptitude_prep", c, "cued")}
    off = {int(r["seed"]): r for r in sel("aptitude_prep", c, "uncued")}
    seeds = [s for s in on if float(on[s]["alive_at_final_cue"]) and float(off[s]["alive_at_final_cue"])]
    pairs[c] = (seeds, on, off)
famA = []
for k, name in [("rest_share_cue", "REST share in final cue window (PRIMARY)"),
                ("move_share_cue", "MOVE share in final cue window"),
                ("post_test_mean_battery", "battery in steps 155-169 (after test onset)"),
                ("mean_pre_test_arousal", "arousal in final cue window"),
                ("life_steps", "life length (secondary)"),
                ("survived_life", "survived to 800 (secondary)")]:
    P(f" metric: {name}")
    eff = {}
    for c in CONDS:
        seeds, on, off = pairs[c]
        x = np.array([float(on[s][k]) for s in seeds]); y = np.array([float(off[s][k]) for s in seeds])
        eff[c] = x - y
        show(f"{c}: cued - uncued (paired, both alive@140)", test(x, y, True))
        P(f"      means cued={x.mean():.3f} uncued={y.mean():.3f}")
    for o in ("capacity_control", "core_only"):
        famA.append((f"{name}: cue effect core_plus_three vs {o}", test(eff["core_plus_three"], eff[o])))
adj = holm([t["p"] if t else 1.0 for _, t in famA])
for (lab, t), hp in zip(famA, adj):
    show(lab, t, hp)

# ---------------- B
P("\nPROBE B dream_recombine")
for c in CONDS:
    rs = sel("dream_recombine", c)
    P(f"  {c:16s} reached flip={v(rs,'reached_flip').mean():.2f} alive@flip+100={v(rs,'alive_flip_plus_100').mean():.2f} "
      f"alive@flip+200={v(rs,'alive_flip_plus_W').mean():.2f} synth replay={v(rs,'synthetic_replay_count').mean():.1f}")
famB = []
for k, name, cond_key in [("recovery_steps_survivors", "recovery steps | alive at flip+200 (lower=better)", "alive_flip_plus_W"),
                          ("recovered_survivors", "fraction recovered | alive at flip+200", "alive_flip_plus_W"),
                          ("eat_slope_first100", "rolling eat-rate slope, first 100 post-flip steps (per 100 steps)", "alive_flip_plus_100"),
                          ("alive_flip_plus_W", "survival to flip+200", None),
                          ("life_steps", "life length", None)]:
    P(f" metric: {name}")
    for c in CONDS:
        rs = sel("dream_recombine", c)
        vv = v(rs, k)
        P(f"  {c:16s} n={len(vv)} mean={vv.mean():.3f} sd={vv.std(ddof=1):.3f}" if len(vv) > 1 else f"  {c} n={len(vv)}")
    x = v(sel("dream_recombine", "core_plus_three"), k)
    for o in ("capacity_control", "core_only"):
        famB.append((f"{name}: core_plus_three vs {o}", test(x, v(sel("dream_recombine", o), k))))
adj = holm([t["p"] if t else 1.0 for _, t in famB])
for (lab, t), hp in zip(famB, adj):
    show(lab, t, hp)

# ---------------- C
P("\nPROBE C novelty_craft (combo = REST then a move onto HEAT/COLD)")
famC = []
for k, name in [("novel_per_nonlook", "novel combo uses per non-LOOK action"),
                ("novel_per_100", "novel combo uses per 100 life steps"),
                ("discovered", "fraction that discovered the combo"),
                ("reuse_per_100_after_discovery", "reuses per 100 steps after first discovery (discoverers only)"),
                ("novel_reuses", "reuses (raw)"),
                ("novel_total_uses", "combo uses (raw)"),
                ("looks_per_100", "LOOK per 100 steps (action-mix check)")]:
    P(f" metric: {name}")
    for c in CONDS:
        vv = v(sel("novelty_craft", c), k)
        P(f"  {c:16s} n={len(vv)} mean={vv.mean() if len(vv) else float('nan'):.4f}")
    x = v(sel("novelty_craft", "core_plus_three"), k)
    for o in ("capacity_control", "core_only"):
        famC.append((f"{name}: core_plus_three vs {o}", test(x, v(sel("novelty_craft", o), k))))
adj = holm([t["p"] if t else 1.0 for _, t in famC])
for (lab, t), hp in zip(famC, adj):
    show(lab, t, hp)
# LOOK-rate adjusted check: correlation of LOOK rate with combo rate within condition, and combo rate among low-LOOK runs
P(" action-mix check: Spearman correlation between LOOK/100 and novel uses per non-LOOK action, pooled over conditions")
rs = [r for r in rows if r["probe"] == "novelty_craft"]
rho = stats.spearmanr(v(rs, "looks_per_100"), v(rs, "novel_per_nonlook"))
P(f"  rho={rho.statistic:+.3f} p={rho.pvalue:.4f}")

txt = "\n".join(out)
print(txt)
open("../results/t30b_analysis.txt", "w").write(txt + "\n")
