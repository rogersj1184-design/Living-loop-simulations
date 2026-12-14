"""Test 31 analysis. Pre-registered tests exactly as PLAN.md (hash checked), then secondary and exploratory checks.
Usage: cd code && /workspace/ll-venv/bin/python t31_analyze.py > ../results/t31_analysis.txt"""
import csv, hashlib
import numpy as np

H = hashlib.sha256(open("../PLAN.md", "rb").read()).hexdigest()
assert H == "50b4fe9c6650e7b64fa2ae5ca1d176b955491a21c847d517de88cb90af4c9321", H
rows = list(csv.DictReader(open("../data/t31_results.csv")))
LEVELS = ["A0", "A1", "A2", "A3"]; MODES = ["external", "curiosity"]
C3, CAP, CORE = "core_plus_three", "capacity_control", "core_only"
SEEDS = list(range(20000, 20060))
D = {(r["mode"], r["level"], r["condition"], int(r["seed"])): r for r in rows}
assert len(D) == 1440

def val(r, k):
    n = max(1, int(r["life_steps"]))
    looks = float(r["look_share"]) * n
    if k == "action_variety": return float(r["bigram_entropy"])
    if k == "builds_plus_deposits": return float(r["complexity"])
    if k == "cache_eat_battery_gain": return 0.10 * float(r["cache_eats"])   # extra battery from cache eats (+0.10 each)
    if k == "looks": return looks
    if k == "build_per_look": return float(r["complexity"]) / looks if looks > 0 else np.nan
    if k == "build_per_nonlook": return float(r["complexity"]) / max(1.0, n - looks)
    return float(r[k])

def vec(mode, level, cond, k):
    return np.array([val(D[(mode, level, cond, s)], k) for s in SEEDS])

def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); adj = [0.0] * m; run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj

def interaction(mode, k="leisure_index", rng=None, nperm=10000):
    """OLS leisure ~ cond + abundance + cond*abundance on c+3 and cap rows; returns coef and permutation p."""
    Y = {c: np.array([vec(mode, lv, c, k) for lv in LEVELS]) for c in (C3, CAP)}   # 4 x 60
    def coef(y3, yc):
        xs, cs, ys = [], [], []
        for li in range(4):
            xs += [li] * 60 + [li] * 60; cs += [1] * 60 + [0] * 60
            ys += list(y3[li]) + list(yc[li])
        xs, cs, ys = map(np.asarray, (xs, cs, ys))
        X = np.column_stack([np.ones_like(xs), cs, xs, cs * xs]).astype(float)
        return np.linalg.lstsq(X, ys, rcond=None)[0][3]
    b = coef(Y[C3], Y[CAP])
    if rng is None:
        return b, None
    cnt = 0
    for _ in range(nperm):
        sw = rng.random((4, 60)) < 0.5
        y3 = np.where(sw, Y[CAP], Y[C3]); yc = np.where(sw, Y[C3], Y[CAP])
        cnt += abs(coef(y3, yc)) >= abs(b) - 1e-12
    return b, (1 + cnt) / (1 + nperm)

def signflip(d, rng, nperm=10000):
    d = d[~np.isnan(d)]
    if len(d) == 0: return np.nan, np.nan
    obs = d.mean()
    signs = rng.choice([-1.0, 1.0], size=(nperm, len(d)))
    cnt = np.sum(np.abs((signs * d).mean(axis=1)) >= abs(obs) - 1e-12)
    return obs, (1 + cnt) / (1 + nperm)

def boot_ci(d, rng, nb=5000):
    d = d[~np.isnan(d)]
    if len(d) == 0: return np.nan, np.nan
    idx = rng.integers(0, len(d), size=(nb, len(d)))
    m = d[idx].mean(axis=1)
    return np.percentile(m, 2.5), np.percentile(m, 97.5)

def hedges_g(a, b):
    a = a[~np.isnan(a)]; b = b[~np.isnan(b)]
    na, nb = len(a), len(b)
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    if sp == 0: return 0.0
    return (a.mean() - b.mean()) / sp * (1 - 3 / (4 * (na + nb) - 9))

def fp(p): return "n/a" if p is None or np.isnan(p) else ("<.0001" if p < 1e-4 else f"{p:.4f}")

print("Test 31 - the leisure world: confirmatory analysis")
print("PLAN.md SHA-256 verified:", H)
print(f"Trials: {len(rows)} (60 seeds 20000-20059 x 3 conditions x 4 levels x 2 modes)")
print()
print("=" * 100)
print("PRE-REGISTERED CONFIRMATORY FAMILY (PLAN.md)")
print("=" * 100)
res = []
for mode in MODES:
    b, p = interaction(mode, rng=np.random.default_rng(31))
    res.append((f"{mode}: condition x abundance interaction on leisure_index", b, p))
for mode in MODES:
    d = vec(mode, "A3", C3, "leisure_index") - vec(mode, "A3", CAP, "leisure_index")
    b, p = signflip(d, np.random.default_rng(31))
    res.append((f"{mode}: c+3 vs capacity_control on leisure_index at A3 (paired)", b, p))
adj = holm([r[2] for r in res])
for i, (name, b, p) in enumerate(res):
    tag = "  [PRIMARY H1]" if i == 0 else ""
    print(f"{i+1}. {name}{tag}\n     estimate = {b:+.4f}, permutation p = {fp(p)}, Holm p = {fp(adj[i])}")
h1 = res[0][1] > 0 and adj[0] < 0.05
print()
print("H1 (gap grows with abundance, external mode) supported:", "YES" if h1 else "NO")
print()
print("leisure_index means and per-level gaps (c+3 - cap), paired bootstrap 95% CI (secondary per PLAN)")
rng = np.random.default_rng(310)
print(f"{'mode':10s} {'level':5s} {'core':>7s} {'cap':>7s} {'c+3':>7s} {'gap c+3-cap':>12s} {'95% CI':>18s} {'gap c+3-core':>13s}")
for mode in MODES:
    for lv in LEVELS:
        a, b, c = (vec(mode, lv, x, "leisure_index") for x in (CORE, CAP, C3))
        d = c - b; lo, hi = boot_ci(d, rng)
        print(f"{mode:10s} {lv:5s} {a.mean():7.3f} {b.mean():7.3f} {c.mean():7.3f} {d.mean():+12.3f} [{lo:+.3f}, {hi:+.3f}] {np.mean(c-a):+13.3f}")
print()
print("Decision rules:")
for mode in MODES:
    for lv in ("A2", "A3"):
        for c in (C3, CAP):
            s = vec(mode, lv, c, "survived").mean()
            if s < 0.5: print(f"  {mode} {lv} {c}: survival {s:.2f} < 0.50 -> not leisure")
sds = [vec(m, lv, c, "leisure_index").std(ddof=1) for m in MODES for lv in LEVELS for c in (C3, CAP)]
print(f"  min cell SD of leisure_index (c+3, cap) = {min(sds):.3f} (uninformative if < 0.01)")
print("  No survival rule triggered." if all(vec(m, lv, c, "survived").mean() >= .5 for m in MODES for lv in ("A2","A3") for c in (C3, CAP)) else "")

print()
print("=" * 100)
print("SECONDARY (listed in PLAN; not in the Holm family)")
print("=" * 100)
print("(c) Survival and battery-death ('forgot to eat or recharge') counts per cell, out of 60; mean life steps")
print(f"{'mode':10s} {'level':5s} {'condition':17s} {'survived':>8s} {'battery deaths':>15s} {'other deaths':>12s} {'life steps':>10s}")
for mode in MODES:
    for lv in LEVELS:
        for c in (CORE, CAP, C3):
            rr = [D[(mode, lv, c, s)] for s in SEEDS]
            sv = sum(int(r["survived"]) for r in rr)
            bd = sum(int(r["forgot_death"]) for r in rr)
            od = sum(1 for r in rr if r["death"] not in ("survived", "battery"))
            ls = np.mean([int(r["life_steps"]) for r in rr])
            print(f"{mode:10s} {lv:5s} {c:17s} {sv:8d} {bd:15d} {od:12d} {ls:10.0f}")
print()
print("Self-care as leisure rises: eat rate while hungry (battery<0.5), mean battery, share of steps not hungry, LOOK share")
print(f"{'mode':10s} {'level':5s} {'condition':17s} {'hungryEat':>9s} {'meanBat':>8s} {'notHungry':>9s} {'lookShare':>9s} {'leisureSh':>9s} {'actEntropy':>10s}")
for mode in MODES:
    for lv in LEVELS:
        for c in (CORE, CAP, C3):
            f = lambda k: np.nanmean(vec(mode, lv, c, k))
            print(f"{mode:10s} {lv:5s} {c:17s} {f('hungry_eat_rate'):9.3f} {f('mean_battery'):8.3f} {f('not_hungry_share'):9.3f} {f('look_share'):9.3f} {f('leisure_share'):9.3f} {f('action_entropy'):10.3f}")
print()
print("Leisure acts per life: pickups, builds, deposits, max cache stock, cache eats, discovered cache food")
print(f"{'mode':10s} {'level':5s} {'condition':17s} {'pickups':>8s} {'builds':>7s} {'deposits':>8s} {'maxStock':>8s} {'cacheEat':>8s} {'discov':>7s}")
for mode in MODES:
    for lv in LEVELS:
        for c in (CORE, CAP, C3):
            f = lambda k: np.mean(vec(mode, lv, c, k))
            print(f"{mode:10s} {lv:5s} {c:17s} {f('pickups'):8.2f} {f('builds'):7.2f} {f('deposits'):8.2f} {f('max_stock'):8.2f} {f('cache_eats'):8.2f} {f('discovered_cache_food'):7.2f}")
print()
print("(a) LOOK-adjusted building: (builds + deposits) / LOOK count  [PLAN secondary]")
print(f"{'mode':10s} {'level':5s} {'core':>8s} {'cap':>8s} {'c+3':>8s} {'c+3-cap':>9s} {'p(paired)':>9s} {'c+3-core':>9s} {'looks core/cap/c+3':>22s}")
for mode in MODES:
    for lv in LEVELS:
        a, b, c = (vec(mode, lv, x, "build_per_look") for x in (CORE, CAP, C3))
        d, p = signflip(c - b, np.random.default_rng(31))
        lk = [np.mean(vec(mode, lv, x, "looks")) for x in (CORE, CAP, C3)]
        dc = np.nanmean(c) - np.nanmean(a)
        print(f"{mode:10s} {lv:5s} {np.nanmean(a):8.4f} {np.nanmean(b):8.4f} {np.nanmean(c):8.4f} {np.nanmean(c-b):+9.4f} {fp(p):>9s} {dc:+9.4f} {lk[0]:7.1f}/{lk[1]:5.1f}/{lk[2]:5.1f}")

print()
print("=" * 100)
print("EXPLORATORY (not in PLAN)")
print("=" * 100)
print("(a) Building per non-LOOK action: (builds + deposits) / non-LOOK actions")
print(f"{'mode':10s} {'level':5s} {'core':>8s} {'cap':>8s} {'c+3':>8s} {'c+3-cap':>9s} {'p(paired)':>9s} {'c+3-core':>9s}")
for mode in MODES:
    for lv in LEVELS:
        a, b, c = (vec(mode, lv, x, "build_per_nonlook") for x in (CORE, CAP, C3))
        d, p = signflip(c - b, np.random.default_rng(31))
        print(f"{mode:10s} {lv:5s} {np.mean(a):8.4f} {np.mean(b):8.4f} {np.mean(c):8.4f} {d:+9.4f} {fp(p):>9s} {np.mean(c-a):+9.4f}")
print()
print("(b) Leisure-index components on their own. Means per cell; paired gaps with sign-flip p (uncorrected, exploratory);")
print("    Hedges g for c+3 vs cap. Component 'builds' = builds + deposits (the index part); cache_eat_battery_gain = 0.10 x cache eats.")
comps = ["action_variety", "coverage", "builds_plus_deposits", "cache_eats", "cache_eat_battery_gain"]
for k in comps:
    print(f"\n-- {k}")
    print(f"{'mode':10s} {'level':5s} {'core':>8s} {'cap':>8s} {'c+3':>8s} | {'c+3-cap':>8s} {'p':>7s} {'g':>6s} | {'c+3-core':>8s} {'p':>7s}")
    for mode in MODES:
        for lv in LEVELS:
            a, b, c = (vec(mode, lv, x, k) for x in (CORE, CAP, C3))
            d1, p1 = signflip(c - b, np.random.default_rng(31))
            d2, p2 = signflip(c - a, np.random.default_rng(31))
            print(f"{mode:10s} {lv:5s} {a.mean():8.3f} {b.mean():8.3f} {c.mean():8.3f} | {d1:+8.3f} {fp(p1):>7s} {hedges_g(c, b):+6.2f} | {d2:+8.3f} {fp(p2):>7s}")
print()
print("Exploratory: condition x abundance interaction on each component (c+3 vs cap), same permutation method as H1")
for k in comps:
    out = []
    for mode in MODES:
        b, p = interaction(mode, k, rng=np.random.default_rng(31), nperm=2000)
        out.append(f"{mode}: slope {b:+.4f}, p {fp(p)}")
    print(f"  {k:24s} " + " | ".join(out))
