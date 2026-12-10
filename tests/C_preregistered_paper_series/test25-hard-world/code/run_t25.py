"""Test 25 runner (hard world). Importable; main is run via run_main.py / pilot.py."""
import numpy as np
import living_loop_t25 as L
import baselines as B

PROFILES = {"Scout": (0.90, 0.20, 0.25), "Guardian": (0.20, 0.90, 0.25), "Buddy": (0.40, 0.40, 0.90)}
# ---- hard-world constants (set before the pilot; only WINTER_LEN / AGE_SCALE may be chosen by the pilot, by the stated rule) ----
SUMMER_LEN = 150
P_INJ, INJ_LEN, INJ_FAIL, INJ_DRAIN = 0.006, 40, 0.30, 1.4
AGE_MOVE, AGE_EAT, AGE_FAIL = 0.50, 0.25, 0.10        # at the end of an 800-step life (x AGE_SCALE)
# LAG fixed before the pilot (8 steps = ~25% of a charge of walking). The other three values were chosen by the pilot rule (see PLAN.md).
PARAMS = dict(WINTER_LEN=20, AGE_SCALE=0.25, INJ_SCALE=0.25, LAG=8)
WORLDPAR = {"hard_severe": dict(WINTER_LEN=60, AGE_SCALE=0.5, INJ_SCALE=0.5)}   # pre-registered secondary, outside the calibration range
WORLDS = {            # (bodies = aging+injury, lag, seasons)
    "easy": (False, False, False), "hard": (True, True, True), "hard_severe": (True, True, True),
    "hard_nobody": (False, True, True), "only_bodies": (True, False, False), "only_lag": (False, True, False), "only_season": (False, False, True), "hard_nolag": (True, False, True), "hard_noseason": (True, True, False),
}
ARMS = {"FULL": {}, "NO_SELF": {"use_self_model": False}}
WORLD = "survivable"

def comfortable(b, t, d):
    return b >= 0.5 and d < 0.2 and abs(t - 0.5) <= 0.12

def run_trial(wname, arm, prof, seed, params=None):
    PR = dict(PARAMS); PR.update(WORLDPAR.get(wname, {})); PR.update(params or {})
    L.LAG = PR["LAG"]
    bodies, lag, seas = WORLDS[wname]
    cu, ca, so = PROFILES[prof]
    kw = dict(feelings=True, use_self_model=True, hard_lag=lag, seasons=seas); kw.update(ARMS[arm])
    dials = L.Dials(prof, cu, ca, so, **kw)
    rng = np.random.default_rng(seed)
    c = L.Creature(dials, rng)
    wt, ws, wc = L.make_world("womb", rng); comp = wc
    c.reset_body(ws, "womb")
    for _ in range(L.GESTATION_STEPS):
        if not c.alive: break
        comp = L.move_companion(wc, comp, wt, rng); c.step(wt, comp)
    womb_ok = c.alive and c.steps >= L.GESTATION_STEPS * 0.9
    c.leave_womb()
    ht, hs, hc = L.make_world("hard", rng); comp = hc
    c.reset_body(hs, "life")
    cfg = L.WORLD_PRESETS[WORLD]
    Wl = PR["WINTER_LEN"]; P = SUMMER_LEN + Wl; AS = PR["AGE_SCALE"]
    override = bodies or seas
    inj_left = 0; banked = []; on_sh = 0; gerr = []; winter_steps = 0; onset_bank = None; onset_bat = None
    inj_events = 0
    for _ in range(L.LIFE_STEPS):
        if not c.alive: break
        t = c.life_steps
        reserved = {(c.x, c.y), hc, comp}
        if override:
            md, eg, fp = (0.024, 0.30, 0.05) if t < cfg["degrade_at"] else (0.030, 0.26, 0.12)
            if bodies:
                a = AS * t / L.LIFE_STEPS
                md *= 1 + AGE_MOVE * a; eg *= 1 - AGE_EAT * a; fp += AGE_FAIL * a
                u = rng.random()
                if inj_left > 0: inj_left -= 1
                elif u < P_INJ * PR["INJ_SCALE"]: inj_left = INJ_LEN; inj_events += 1
                if inj_left > 0: fp += INJ_FAIL; md *= INJ_DRAIN
            winter = bool(seas and t >= SUMMER_LEN and (t - SUMMER_LEN) % P < Wl)
            if winter: eg = 0.0; winter_steps += 1
            if seas and onset_bank is None and t == SUMMER_LEN:
                onset_bank, onset_bat = float(c.store.sum()), float(c.battery)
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
            if c.dials.use_self_model and c.dials.closed_loop: c.self_model.note_external()
        banked.append(float(c.store.sum()))
        if c.shelter[c.y, c.x] >= 0.25: on_sh += 1
    tr = c.trace
    comf = sum(comfortable(b, tt, d) for b, tt, d in zip(tr.battery, tr.temp, tr.damage))
    life = max(1, c.life_steps); iv = c.inv
    winters_done = sum(1 for k in range(4) if seas and SUMMER_LEN + k * P + Wl <= c.life_steps)
    return dict(world=wname, cond=arm, profile=prof, seed=seed, survived=int(c.alive), life_steps=c.life_steps, death=c.death or "survived",
                comfort_frac=round(comf / L.LIFE_STEPS, 4), thriving=int(comf / L.LIFE_STEPS >= 0.5),
                shelters=iv["shelter"], paths=iv["path"], deposits=iv["deposit"], withdrawals=iv["withdraw"],
                invest_acts=iv["shelter"] + iv["path"] + iv["deposit"],
                mean_banked=round(float(np.mean(banked)) if banked else 0.0, 4), frac_life_on_shelter=round(on_sh / life, 4),
                plans_adopted=sum(c.pstats["adopted"].values()), adopt_HOLD=c.pstats["adopted"]["HOLD"], adopt_BANK=c.pstats["adopted"]["BANK"],
                winters_done=winters_done, bank_at_onset=round(onset_bank if onset_bank is not None else -1, 3),
                bat_at_onset=round(onset_bat if onset_bat is not None else -1, 3),
                gauge_err=round(float(np.mean(gerr)) if gerr else -1, 4), injuries=inj_events)

def run(job):
    return run_trial(*job)
