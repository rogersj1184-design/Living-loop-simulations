"""Test 34 Pilot 3 analysis - PILOT / EXPLORATORY."""
import csv, os, sys, math
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
ARMS = ["p5_off", "p5_on", "p5_placebo"]

def rd(p):
    return list(csv.DictReader(open(p)))

G = rd(os.path.join(RES, "pilot3_generations.csv"))
C = rd(os.path.join(RES, "pilot3_creatures.csv"))
f = lambda r, k: float(r[k]) if r.get(k, "") != "" else 0.0

def fisher(a, b, c, d):
    def lf(n): return math.lgamma(n + 1)
    def p(a, b, c, d):
        return math.exp(lf(a+b)+lf(c+d)+lf(a+c)+lf(b+d)-lf(a+b+c+d)-lf(a)-lf(b)-lf(c)-lf(d))
    p0 = p(a, b, c, d); tot = 0.0
    r1, r2, c1 = a + b, c + d, a + c
    for x in range(max(0, c1 - r2), min(r1, c1) + 1):
        pp = p(x, r1 - x, c1 - x, r2 - (c1 - x))
        if pp <= p0 * (1 + 1e-9): tot += pp
    return min(1.0, tot)

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    ph = k / n; d = 1 + z*z/n
    ctr = (ph + z*z/(2*n)) / d; h = z*math.sqrt(ph*(1-ph)/n + z*z/(4*n*n)) / d
    return ctr - h, ctr + h

def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); adj = [0.0]*m; run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj

out = []
P = out.append
P("TEST 34 PILOT 3 - PILOT / EXPLORATORY - Complete Whole-Life Pillar 5 (v2) + Dedicated Predator Perception")
P("pilot seeds 34301-34303, 25 generations x 8 creatures per lineage = 600 creature-lives per arm; raiders ON, curiosity ON, dedicated predator perception ON in all arms")
P("")

surv = {}
for arm in ARMS:
    d = [r for r in C if r["arm"] == arm]; g = [r for r in G if r["arm"] == arm]
    n = len(d); k = sum(int(r["alive"]) for r in d); surv[arm] = (k, n)
    lo, hi = wilson(k, n)
    dc = Counter(r["death"] for r in d)
    seeds = [sum(int(r["alive"]) for r in d if r["seed"] == s) / sum(1 for r in d if r["seed"] == s) for s in ("34301", "34302", "34303")]
    early = [r for r in d if int(r["gen"]) < 5]; late = [r for r in d if int(r["gen"]) >= 5]
    surv_rows = [r for r in d if int(r["alive"]) == 1]
    P(f"== {arm}: survival {k}/{n} = {k/n:.3f} (Wilson {lo:.3f}-{hi:.3f}); deaths battery {dc.get('battery',0)}, damage {dc.get('damage',0)}, temperature {dc.get('temperature',0)}")
    P(f"   per-seed survival {[round(x,3) for x in seeds]}; gens 0-4 {sum(int(r['alive']) for r in early)/len(early):.3f}, gens 5-24 {sum(int(r['alive']) for r in late)/len(late):.3f}; mean life steps {sum(f(r,'life_steps') for r in d)/n:.1f}")
    per = lambda key: sum(f(r, key) for r in g) / n
    P(f"   per creature-life: strikes {per('strikes'):.2f}, food_eaten {per('food_eaten'):.2f}, food_stolen {per('food_stolen'):.2f}, pickups {per('pickups'):.2f}, pushes {per('pushes'):.2f}, pick_rock {per('pick_rock'):.2f}, pick_stick {per('pick_stick'):.2f}, carry_rock_steps {per('carry_rock_steps'):.2f}, stack3_by_creature {per('stack3_by_creature'):.2f}, object_hits_on_raiders_by_creature {per('object_hits_on_raiders_by_creature'):.3f}, raiders_driven_off {sum(f(r,'raiders_driven_off_by_objects') for r in g):.0f}")
    rcs = sum(f(r, "raid_creature_steps") for r in g)
    rm = sum(f(r, "raid_moves") for r in g)
    P(f"   during raids: hidden from all live raiders {sum(f(r,'raid_hidden_steps') for r in g)/max(rcs,1):.3f} of creature-steps; near cover {sum(f(r,'raid_covered_steps') for r in g)/max(rcs,1):.3f}; moves toward raider {sum(f(r,'raid_toward') for r in g)/max(rm,1):.3f}, away {sum(f(r,'raid_away') for r in g)/max(rm,1):.3f}")
    tot = sum(sum(f(r, "act_" + a) for a in "NESW") + f(r, "act_REST") + f(r, "act_EAT") + f(r, "act_LOOK") for r in g)
    rtot = sum(f(r, "raidact_" + a) for r in g for a in ["N", "E", "S", "W", "REST", "EAT", "LOOK"])
    mix = lambda pre, tt: ", ".join(f"{a} {sum(f(r, pre + a) for r in g)/max(tt,1):.3f}" for a in ["N", "E", "S", "W", "REST", "EAT", "LOOK"])
    P(f"   action mix overall: {mix('act_', tot)} | during raids: {mix('raidact_', rtot)}")
    ep_surv = sum(f(r, "episodes_stored") for r in surv_rows) / max(len(surv_rows), 1)
    P(f"   whole-life memory: episodes/life {per('episodes_stored'):.1f} (survivors {ep_surv:.1f}; threat {per('episodes_threat'):.1f}, forage {per('episodes_forage'):.1f}); recalls/life {per('recall_steps'):.1f} (threat {per('recall_threat'):.1f}, forage {per('recall_forage'):.1f}); changed action/life {per('recall_changed_action'):.2f}; seq replays/life {per('seq_replays'):.2f} (threat {per('seq_replays_threat'):.2f}, forage {per('seq_replays_forage'):.2f})")
    afs = sum(f(r, "after_first_strike_steps") for r in g)
    aff = sum(f(r, "after_first_food_steps") for r in g)
    P(f"   site habits: near own past strike site (<=2 tiles) {sum(f(r,'near_strike_site_steps') for r in g)/max(afs,1):.3f}; near own past food site (<=2 tiles) {sum(f(r,'near_food_site_steps') for r in g)/max(aff,1):.3f}")
    for w in range(1, 5):
        pre = f"w{w}_"
        st = sum(f(r, pre + "alive_start") for r in g)
        P(f"   wave {w}: alive_start {st:.0f}; survived {sum(f(r,pre+'alive_end') for r in g)/max(st,1):.3f}; unharmed {sum(f(r,pre+'unharmed') for r in g)/max(st,1):.3f}; strikes/alive {sum(f(r,pre+'strikes') for r in g)/max(st,1):.3f}; hidden {sum(f(r,pre+'hidden') for r in g)/max(sum(f(r,pre+'steps') for r in g),1):.3f}; away {sum(f(r,pre+'away') for r in g)/max(sum(f(r,pre+'moves') for r in g),1):.3f}; toward {sum(f(r,pre+'toward') for r in g)/max(sum(f(r,pre+'moves') for r in g),1):.3f}; rest {sum(f(r,pre+'rest') for r in g)/max(sum(f(r,pre+'steps') for r in g),1):.3f}")
    both = [r for r in d if int(f(r, "w1_alive_start")) and int(f(r, "w4_alive_start"))]
    if both:
        s1 = sum(f(r, "w1_strikes") for r in both) / len(both); s4 = sum(f(r, "w4_strikes") for r in both) / len(both)
        u1 = sum(f(r, "w1_unharmed") for r in both) / len(both); u4 = sum(f(r, "w4_unharmed") for r in both) / len(both)
        h1 = sum(f(r, "w1_hidden") for r in both) / max(sum(f(r, "w1_steps") for r in both), 1); h4 = sum(f(r, "w4_hidden") for r in both) / max(sum(f(r, "w4_steps") for r in both), 1)
        a1 = sum(f(r, "w1_away") for r in both) / max(sum(f(r, "w1_moves") for r in both), 1); a4 = sum(f(r, "w4_away") for r in both) / max(sum(f(r, "w4_moves") for r in both), 1)
        P(f"   WITHIN-LIFE (same creatures alive at start of wave 1 and wave 4, n={len(both)}): strikes w1 {s1:.3f} -> w4 {s4:.3f}; unharmed w1 {u1:.3f} -> w4 {u4:.3f}; hidden {h1:.3f} -> {h4:.3f}; away-moves {a1:.3f} -> {a4:.3f}")
        st1 = [r for r in both if f(r, "w1_strikes") > 0]
        if st1:
            P(f"      subset struck in wave 1 (n={len(st1)}): unharmed w4 {sum(f(r,'w4_unharmed') for r in st1)/len(st1):.3f}; strikes w4 {sum(f(r,'w4_strikes') for r in st1)/len(st1):.3f}")
    P("")

pairs = [("p5_on", "p5_off"), ("p5_placebo", "p5_off"), ("p5_on", "p5_placebo")]
P("Rough Fisher exact tests on survival (pilot guides):")
ps = [fisher(surv[a][0], surv[a][1]-surv[a][0], surv[b][0], surv[b][1]-surv[b][0]) for a, b in pairs]
hp = holm(ps)
for (a, b), p, h in zip(pairs, ps, hp):
    ka, na = surv[a]; kb, nb = surv[b]
    P(f"   survival {a} {ka/na:.3f} vs {b} {kb/nb:.3f}: diff {100*(ka/na-kb/nb):+.1f} pts, Fisher p = {p:.4f}, Holm p = {h:.4f}")

P("Rough Fisher exact tests on damage deaths (pilot guides):")
dd = {arm: sum(1 for r in C if r["arm"] == arm and r["death"] == "damage") for arm in ARMS}
ps = [fisher(dd[a], 600 - dd[a], dd[b], 600 - dd[b]) for a, b in pairs]
hp = holm(ps)
for (a, b), p, h in zip(pairs, ps, hp):
    P(f"   damage deaths {a} {dd[a]}/600 vs {b} {dd[b]}/600: diff {dd[a]-dd[b]:+d}, Fisher p = {p:.4f}, Holm p = {h:.4f}")

P("Rough Fisher exact tests on battery deaths (pilot guides):")
bd = {arm: sum(1 for r in C if r["arm"] == arm and r["death"] == "battery") for arm in ARMS}
ps = [fisher(bd[a], 600 - bd[a], bd[b], 600 - bd[b]) for a, b in pairs]
hp = holm(ps)
for (a, b), p, h in zip(pairs, ps, hp):
    P(f"   battery deaths {a} {bd[a]}/600 vs {b} {bd[b]}/600: diff {bd[a]-bd[b]:+d}, Fisher p = {p:.4f}, Holm p = {h:.4f}")

P("")
P("Wave 1 vs wave 4 unharmed rate (same creatures alive at start of both):")
for arm in ARMS:
    both = [r for r in C if r["arm"] == arm and int(f(r, "w1_alive_start")) and int(f(r, "w4_alive_start"))]
    u1 = int(sum(f(r, "w1_unharmed") for r in both)); u4 = int(sum(f(r, "w4_unharmed") for r in both)); n = len(both)
    P(f"   {arm}: n={n}, unharmed w1 {u1}/{n} = {u1/max(n,1):.3f}, w4 {u4}/{n} = {u4/max(n,1):.3f}, Fisher p = {fisher(u1, n-u1, u4, n-u4):.4f}")

P("")
P("Survival by generation block (0-4, 5-9, 10-14, 15-19, 20-24):")
for arm in ARMS:
    d = [r for r in C if r["arm"] == arm]
    bl = []
    for lo_, hi_ in ((0, 5), (5, 10), (10, 15), (15, 20), (20, 25)):
        dd_ = [r for r in d if lo_ <= int(r["gen"]) < hi_]
        bl.append(round(sum(int(r["alive"]) for r in dd_) / len(dd_), 3))
    P(f"   {arm}: {bl}")

txt = "\n".join(out)
open(os.path.join(RES, "pilot3_analysis.txt"), "w").write(txt + "\n")
print(txt)
