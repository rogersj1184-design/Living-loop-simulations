"""Test 34 Pilot 1 analysis - PILOT / EXPLORATORY. Descriptive arm comparison over 3 pilot seeds."""
import csv, collections, math
from scipy.stats import fisher_exact
G = list(csv.DictReader(open("results/pilot1_generations.csv")))
C = list(csv.DictReader(open("results/pilot1_creatures.csv")))
arms = ["base_curio", "base_nocurio", "raid_curio", "raid_nocurio"]
def f(x): return float(x)
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (c-h, c+h)
P("TEST 34 PILOT 1 - PILOT / EXPLORATORY - pilot seeds 34101-34103, 15 generations x 8 creatures per lineage")
P("")
agg = {}
for arm in arms:
    rows = [r for r in G if r["arm"] == arm]
    late = [r for r in rows if int(r["gen"]) >= 5]
    S = lambda k, rr=rows: sum(f(r[k]) for r in rr)
    n = 8 * len(rows)
    a = dict(n=n, surv=S("survived"), dmg=S("deaths_damage"), bat=S("deaths_battery"), temp=S("deaths_temperature"))
    agg[arm] = a
    lo, hi = wilson(a["surv"], n)
    P(f"== {arm}: survival {int(a['surv'])}/{n} = {a['surv']/n:.3f} (Wilson {lo:.3f}-{hi:.3f}); deaths battery {int(a['bat'])}, damage {int(a['dmg'])}, temperature {int(a['temp'])}")
    per_seed = []
    for s in sorted(set(r["seed"] for r in rows)):
        rr = [r for r in rows if r["seed"] == s]
        per_seed.append(round(sum(f(r["survived"]) for r in rr) / (8*len(rr)), 3))
    P(f"   per-seed survival {per_seed}; gens 0-4 {sum(f(r['survived']) for r in rows if int(r['gen'])<5)/(8*5*3):.3f}, gens 5-14 {sum(f(r['survived']) for r in late)/(8*len(late)):.3f}")
    lives = 8 * len(rows)
    keys = ["pickups", "drops", "pushes", "pick_rock", "pick_stick", "pick_nut", "carry_steps", "carry_rock_steps",
            "blocked_by_stack", "climbs", "stack3_by_creature", "end_stacks_h3plus", "sheltered_steps", "creature_cracks",
            "natural_cracks", "eats_cracked", "strikes", "food_stolen", "cracked_stolen", "object_hits_on_raiders",
            "object_hits_on_raiders_by_creature", "raiders_driven_off_by_objects", "raid_hidden_steps", "raid_creature_steps",
            "raid_covered_steps", "raid_moves", "raid_toward", "raid_away", "imitations"]
    P("   per creature-life: " + ", ".join(f"{k} {S(k)/lives:.2f}" for k in keys[:15]))
    P("   raid totals: " + ", ".join(f"{k} {int(S(k))}" for k in keys[15:]))
    rs = S("raid_creature_steps")
    if rs:
        P(f"   during raids: hidden from all raiders {S('raid_hidden_steps')/rs:.3f} of creature-steps; near cover {S('raid_covered_steps')/rs:.3f}; moves toward raider {S('raid_toward')/max(1,S('raid_moves')):.3f}, away {S('raid_away')/max(1,S('raid_moves')):.3f}")
        ra = {nm: S("raidact_"+nm) for nm in ["N","E","S","W","REST","EAT","LOOK"]}
        tot_all = {nm: S("act_"+nm) for nm in ra}
        sr = sum(ra.values()); sa = sum(tot_all.values())
        P("   action mix overall: " + ", ".join(f"{k} {v/sa:.3f}" for k, v in tot_all.items()) + " | during raids: " + ", ".join(f"{k} {v/max(1,sr):.3f}" for k, v in ra.items()))
    else:
        tot_all = {nm: S("act_"+nm) for nm in ["N","E","S","W","REST","EAT","LOOK"]}
        sa = sum(tot_all.values())
        P("   action mix overall: " + ", ".join(f"{k} {v/sa:.3f}" for k, v in tot_all.items()))
    cur = [f(r["curiosity_mean"]) for r in rows]
    g0 = [f(r["curiosity_mean"]) for r in rows if r["gen"] == "0"]; gl = [f(r["curiosity_mean"]) for r in rows if int(r["gen"]) >= 12]
    P(f"   curiosity mean gen0 {sum(g0)/len(g0):.4f} -> gens 12-14 {sum(gl)/len(gl):.4f}; discoverers/life {S('discoverers')/lives:.3f}")
    P("")
P("Rough Fisher exact tests (pilot, uncorrected guides only):")
for x, y in [("base_curio", "raid_curio"), ("base_nocurio", "raid_nocurio"), ("base_curio", "base_nocurio"), ("raid_curio", "raid_nocurio")]:
    ax, ay = agg[x], agg[y]
    t = [[ax["surv"], ax["n"]-ax["surv"]], [ay["surv"], ay["n"]-ay["surv"]]]
    P(f"   survival {x} {ax['surv']/ax['n']:.3f} vs {y} {ay['surv']/ay['n']:.3f}: Fisher p = {fisher_exact(t)[1]:.4g}")
# creature level: do creatures that handled rocks survive raids more? (correlation, pilot)
P("")
for arm in ["raid_curio", "raid_nocurio"]:
    cc = [c for c in C if c["arm"] == arm]
    for key in ["pick_rock", "pushes", "carry_rock_steps", "raid_covered"]:
        hi = [c for c in cc if f(c[key]) > 0]; lo = [c for c in cc if f(c[key]) == 0]
        sh = sum(int(c["alive"]) for c in hi)/max(1, len(hi)); sl = sum(int(c["alive"]) for c in lo)/max(1, len(lo))
        P(f"   {arm}: survival when {key}>0: {sh:.3f} (n={len(hi)}) vs {key}==0: {sl:.3f} (n={len(lo)})")
    dd = collections.Counter(c["death"] for c in cc)
    P(f"   {arm}: deaths by cause {dict(dd)}; creatures struck >=1: {sum(1 for c in cc if int(c['strikes_taken'])>0)}/{len(cc)}; mean strikes among struck {sum(int(c['strikes_taken']) for c in cc)/max(1,sum(1 for c in cc if int(c['strikes_taken'])>0)):.2f}")
open("results/pilot1_analysis.txt", "w").write("\n".join(out) + "\n")
