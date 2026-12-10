"""Test 21 runner.  python run_t21.py [smoke]  -> ../data/raw_trials.csv (+ seeds.json)"""
import csv, json, sys, time
from multiprocessing import Pool
import numpy as np
import living_loop_t21 as L
import baselines as B

N_SEEDS = int(sys.argv[2]) if len(sys.argv) > 2 else 60
SEEDS = list(range(6001, 6001 + N_SEEDS))
SMOKE_SEEDS = [9901, 9902]            # exploratory timing/bug check only; never analysed
PROFILES = {"Scout": (0.90, 0.20, 0.25), "Guardian": (0.20, 0.90, 0.25), "Buddy": (0.40, 0.40, 0.90)}
ABL = {
    "FULL": {},
    # single-pillar ablations that had no effect in Test 17
    "NO_SELF": {"use_self_model": False}, "NO_PREDICT": {"use_prediction": False},
    "NO_FEEL": {"feelings": False}, "NO_DAMAGE_SENSE": {"sense_damage": False},
    "NO_REPLAY": {"replay": False}, "NO_REPAIR": {"repair_rule": False},
    # Test 17 essentials (reference)
    "OPEN": {"closed_loop": False}, "NO_MEMORY": {"memory": False},
    "NO_ENERGY_SENSE": {"sense_energy": False},
    "NO_BODY_SENSE": {"sense_energy": False, "sense_damage": False, "sense_temp": False},
    # tie-back: same full loop, building impossible
    "FULL_NOBUILD": {"build_world": False},
}
WORLD = "survivable"   # Test 17's changing world

class Reactive21(L.Creature):
    choose_action = B.Reactive.choose_action   # same fixed policy as Tests 16-17; never builds

def comfortable(b, t, d):
    return b >= 0.5 and d < 0.2 and abs(t - 0.5) <= 0.12

def run_trial(dials, seed, agent_cls=None):
    """Identical event order to living_loop_t17.run_one; adds structure/comfort logging."""
    rng = np.random.default_rng(seed)
    c = (agent_cls or L.Creature)(dials, rng)
    wt, ws, wc = L.make_world("womb", rng); comp = wc
    c.reset_body(ws, "womb")
    for _ in range(L.GESTATION_STEPS):
        if not c.alive: break
        comp = L.move_companion(wc, comp, wt, rng); c.step(wt, comp)
    womb_ok = c.alive and c.steps >= L.GESTATION_STEPS * 0.9
    womb_builds = c.builds
    c.leave_womb()
    ht, hs, hc = L.make_world("hard", rng); comp = hc
    c.reset_body(hs, "life")
    cfg = L.WORLD_PRESETS[WORLD]
    tot_sh, on_sh, peak = [], 0, 0.0
    for _ in range(L.LIFE_STEPS):
        if not c.alive: break
        reserved = {(c.x, c.y), hc, comp}
        if c.life_steps == cfg["degrade_at"]:
            c.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])
        if c.life_steps > 0 and c.life_steps % cfg["food_every"] == 0:
            L.relocate_type(ht, L.FOOD, rng, set(reserved))
        if c.life_steps > 0 and c.life_steps % cfg["climate_every"] == 0:
            r2 = {(c.x, c.y), hc, comp}
            L.relocate_type(ht, L.HEAT, rng, r2); L.relocate_type(ht, L.COLD, rng, r2)
        comp = L.move_companion(hc, comp, ht, rng)
        c.step(ht, comp)
        if c.alive and L.maybe_push(c, ht, rng, p=cfg["push_p"]):
            c.pushes += 1; L.soak_after_push(c, ht)
            if c.dials.use_self_model and c.dials.closed_loop:
                c.self_model.note_external()
        s = float(c.shelter.sum()); tot_sh.append(s); peak = max(peak, s)
        if c.shelter[c.y, c.x] >= 0.25: on_sh += 1
    tr = c.trace
    comf = sum(comfortable(b, t, d) for b, t, d in zip(tr.battery, tr.temp, tr.damage))
    life = max(1, c.life_steps)
    return dict(survived=int(c.alive), life_steps=c.life_steps, death=c.death or "survived",
                womb_survived=int(womb_ok), comfort_frac=round(comf / L.LIFE_STEPS, 4),
                thriving=int(comf / L.LIFE_STEPS >= 0.5),
                mean_battery=round(float(np.mean(tr.battery)) if tr.battery else 0.0, 4),
                builds=c.builds, womb_builds=womb_builds,
                mean_shelter=round(float(np.mean(tot_sh)) if tot_sh else 0.0, 4),
                end_shelter=round(float(c.shelter.sum()), 4), peak_shelter=round(peak, 4),
                steps_on_shelter=on_sh, frac_life_on_shelter=round(on_sh / life, 4),
                eats=c.eats, sleeps=c.sleeps, unique_cells=len(c.unique_life))

def run(job):
    code, prof, seed = job
    if code == "REACTIVE":
        d = L.Dials(code, 0.5, 0.5, 0.5, feelings=False, closed_loop=False, use_self_model=False)
        r = run_trial(d, seed, Reactive21)
    else:
        cu, ca, so = PROFILES[prof]
        kw = dict(feelings=True, use_self_model=True); kw.update(ABL[code])
        r = run_trial(L.Dials(prof, cu, ca, so, **kw), seed)
    return dict(cond=code, profile=prof, seed=seed, **r)

def jobs(seeds):
    J = [(code, prof, s) for prof in PROFILES for code in ABL for s in seeds]
    J += [("REACTIVE", "-", s) for s in seeds]
    return J

if __name__ == "__main__":
    smoke = len(sys.argv) > 1 and sys.argv[1] == "smoke"
    J = jobs(SMOKE_SEEDS if smoke else SEEDS)
    t = time.time()
    with Pool(6) as p: out = p.map(run, J, chunksize=4)
    el = time.time() - t
    name = "smoke_EXPLORATORY.csv" if smoke else "raw_trials.csv"
    with open("../data/" + name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    if not smoke:
        json.dump({"seeds": SEEDS, "profiles": PROFILES, "conditions": ABL, "baseline": "REACTIVE (60 seeds, no temperament)",
                   "world": WORLD, "elapsed_s": round(el)}, open("../data/seeds.json", "w"), indent=1)
    print(len(out), "trials in", round(el, 1), "s; per trial", round(el / len(out), 3))
