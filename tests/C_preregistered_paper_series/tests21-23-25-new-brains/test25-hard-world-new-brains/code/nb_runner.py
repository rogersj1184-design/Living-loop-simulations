"""Life protocol for the new-brains building worlds. Same event order as living_loop_t17.run_one (and the original
Test 21-23 runners); the Test 25 hardships are applied exactly as in test25-hard-world/code/run_t25.py."""
import numpy as np
import living_loop_t17 as L
import nb_brains as NB
from world_cfg import CFG

WORLD = "survivable"
SUMMER_LEN = 150
P_INJ, INJ_LEN, INJ_FAIL, INJ_DRAIN = 0.006, 40, 0.30, 1.4
AGE_MOVE, AGE_EAT, AGE_FAIL = 0.50, 0.25, 0.10
PARAMS = dict(WINTER_LEN=20, AGE_SCALE=0.25, INJ_SCALE=0.25, LAG=8)
WORLDPAR = {"hard_severe": dict(WINTER_LEN=60, AGE_SCALE=0.5, INJ_SCALE=0.5)}
HARD_WORLDS = {  # (bodies, lag, seasons) as Test 25
    "easy": (False, False, False), "hard": (True, True, True), "hard_severe": (True, True, True),
    "hard_nobody": (False, True, True), "hard_nolag": (True, False, True), "hard_noseason": (True, True, False),
}


def run_trial(kind, params, pillars, seed, build=True, ambition=None, hard_world=None, sense_temp=True, bkw=None):
    cls = NB.make_cls(kind, params, pillars, build=build, ambition=ambition,
                      hard_lag=False, seasons=False, **(bkw or {}))
    rng = np.random.default_rng(seed)
    c = cls(NB.DIALS, rng)
    c.sense_temp = sense_temp
    wt, ws, wc = L.make_world("womb", rng); comp = wc
    c.reset_body(ws, "womb")
    for _ in range(L.GESTATION_STEPS):
        if not c.alive: break
        comp = L.move_companion(wc, comp, wt, rng); c.step(wt, comp)
    c.leave_womb()
    ht, hs, hc = L.make_world("hard", rng); comp = hc
    c.reset_body(hs, "life")
    cfg = L.WORLD_PRESETS[WORLD]
    bodies = lag = seas = False
    PR = dict(PARAMS)
    if hard_world is not None:
        PR.update(WORLDPAR.get(hard_world, {}))
        bodies, lag, seas = HARD_WORLDS[hard_world]
    c.hard_lag = lag
    c.seasons = seas
    NB.LAG = PR["LAG"]
    if lag:
        c.est_reads = [float(c.battery)]
    override = bodies or seas
    inj_left = 0; gerr = []
    Wl = PR["WINTER_LEN"]; Pp = SUMMER_LEN + Wl; AS = PR["AGE_SCALE"]
    for _ in range(NB.LIFE):
        if not c.alive: break
        t = c.life_steps
        reserved = {(c.x, c.y), hc, comp}
        if override:
            md, eg, fp = (0.024, 0.30, 0.05) if t < cfg["degrade_at"] else (0.030, 0.26, 0.12)
            if bodies:
                a = AS * t / NB.LIFE
                md *= 1 + AGE_MOVE * a; eg *= 1 - AGE_EAT * a; fp += AGE_FAIL * a
                u = rng.random()
                if inj_left > 0: inj_left -= 1
                elif u < P_INJ * PR["INJ_SCALE"]: inj_left = INJ_LEN
                if inj_left > 0: fp += INJ_FAIL; md *= INJ_DRAIN
            winter = bool(seas and t >= SUMMER_LEN and (t - SUMMER_LEN) % Pp < Wl)
            if winter: eg = 0.0
            c.move_drain, c.eat_gain, c.move_fail_p, c.degraded, c.winter = md, eg, min(fp, 0.8), t >= cfg["degrade_at"], winter
        elif t == cfg["degrade_at"]:
            c.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])
        if t > 0 and t % cfg["food_every"] == 0:
            L.relocate_type(ht, L.FOOD, rng, set(reserved))
        if t > 0 and t % cfg["climate_every"] == 0:
            r2 = {(c.x, c.y), hc, comp}
            L.relocate_type(ht, L.HEAT, rng, r2); L.relocate_type(ht, L.COLD, rng, r2)
        comp = L.move_companion(hc, comp, ht, rng)
        true_b = c.battery
        c.step(ht, comp)
        if lag: gerr.append(abs(c._ctrl_battery - true_b))
        if c.alive and L.maybe_push(c, ht, rng, p=cfg["push_p"]):
            c.pushes += 1; L.soak_after_push(c, ht)
    tr = c.trace
    comf = sum(NB.comfortable(b, tt, d) for b, tt, d in zip(tr.battery, tr.temp, tr.damage))
    life = max(1, c.life_steps); iv = c.inv
    builds = iv["build"] if NB.KIND == "t21" else iv["shelter"] + iv["path"]
    return dict(survived=int(c.alive), life_steps=int(c.life_steps), death=c.death or "survived",
                comfort_frac=round(comf / NB.LIFE, 4), thriving=int(comf / NB.LIFE >= 0.5),
                mean_battery=round(float(np.mean(tr.battery)) if tr.battery else 0.0, 4),
                builds=builds, deposits=iv["deposit"], withdrawals=iv["withdraw"],
                invest_acts=builds + iv["deposit"],
                energy_deposited=round(iv["dep_e"], 4), energy_withdrawn=round(iv["wd_e"], 4),
                mean_banked=round(c.banked_sum / c.banked_n, 4) if c.banked_n else 0.0,
                frac_life_on_shelter=round(c.on_shelter_steps / life, 4),
                eats=int(c.eats), sleeps=int(c.sleeps),
                gauge_err=round(float(np.mean(gerr)) if gerr else -1, 4))
