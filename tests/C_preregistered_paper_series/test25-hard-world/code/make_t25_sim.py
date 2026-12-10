"""Builds living_loop_t25.py from living_loop_t23.py (Test 23/24 world and agents). Asserted exact-text edits.
All new behaviour is gated by dials (hard_lag, seasons) or runner flags, so with them off the code is Test 23/24."""
src = open("living_loop_t23.py").read()
def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:90])
    src = src.replace(a, b)

rep("from self_model_t22 import SelfModel", "from self_model_t25 import SelfModel25 as SelfModel")
rep("PLAN_MAX = 60", """LAG = 12                # Test 25: energy gauge delay (steps)
LAG_SIGMA = 0.02        # Test 25: gauge noise (battery units)
HOLD_MAX = 220          # Test 25: a HOLD plan may last through a whole winter
PLAN_MAX = 60""")
rep("""    ambition: bool = True        # Test 23: concave utility over body energy + banked reserve
""", """    ambition: bool = True        # Test 23: concave utility over body energy + banked reserve
    hard_lag: bool = False       # Test 25: energy gauge is delayed (LAG) and noisy (LAG_SIGMA) in life
    seasons: bool = False        # Test 25: winters (no food) and the winter cue; enables HOLD plans and season forecasting
""")
rep("""        self.plan = None
        self.pstats = self._new_pstats()
""", """        self.plan = None
        self.pstats = self._new_pstats()
        self.winter = False
        self._hist = [0.88]
        self._next_reading = 0.88
        self._ctrl_battery = 0.88
""")
# reset: new life -> reset gauge history and self-model life state
rep("""        self.phase = phase
""", """        self.phase = phase
        self.winter = False
        self._hist = [self.battery]
        self._next_reading = self.battery
        self.self_model.start_life(self.dials.hard_lag and phase == "life", LAG)
        if self.dials.hard_lag and phase == "life" and self.dials.use_self_model and self.dials.closed_loop:
            self.self_model.reads.append(float(self.battery))
""")
# gauge helpers + dispatch
rep("""    def _mask(self):
        \"\"\"Swap in what the controller can read about its own body (Pillar 1 switches).\"\"\"
        self._true_body = (self.battery, self.temp, self.damage)""", """    def _lag_active(self):
        return bool(self.dials.hard_lag and self.phase == "life")

    def _prep_reading(self):
        \"\"\"What the controller believes its battery is this step (Test 25 lagging hunger).
        Self-model on: dead-reckoned estimate from the delayed noisy gauge + its own recent actions.
        Self-model off: the raw delayed noisy gauge.\"\"\"
        if not self._lag_active():
            return
        if self.dials.use_self_model and self.dials.closed_loop:
            self._ctrl_battery = float(np.clip(self.self_model.estimate(), 0.0, 1.0))
        else:
            self._ctrl_battery = float(np.clip(self._next_reading, 0.0, 1.0))

    def _post_lag(self, action, on_food):
        \"\"\"After the physics: extend the true-battery history and draw the next delayed noisy reading.\"\"\"
        if not self._lag_active():
            return
        self._hist.append(float(self.battery))
        r = self._hist[max(0, len(self._hist) - 1 - LAG)] + float(self.rng.normal(0.0, LAG_SIGMA))
        self._next_reading = float(np.clip(r, 0.0, 1.0))
        if self.dials.use_self_model and self.dials.closed_loop:
            self.self_model.push_gauge(action, on_food, self.winter, self._next_reading)

    def _mask(self):
        \"\"\"Swap in what the controller can read about its own body (Pillar 1 switches).\"\"\"
        self._true_body = (self.battery, self.temp, self.damage)
        if self._lag_active():
            self.battery = self._ctrl_battery""")
rep("""        _masked = not (self.dials.sense_energy and self.dials.sense_damage and self.dials.sense_temp)""",
    """        _masked = (not (self.dials.sense_energy and self.dials.sense_damage and self.dials.sense_temp)) or self._lag_active()""")
rep("""    self.sense(tiles, companion)
    pain, _status, alarm = self.comfort_and_pain()
    self._mask()
    self.feel(pain, self.recent_pe)""", """    self.sense(tiles, companion)
    pain, _status, alarm = self.comfort_and_pain()
    self._prep_reading()
    self._mask()
    self.feel(pain, self.recent_pe)""")
rep("""    pe = self.update(tiles, feat, pred, action)
    self.sleep_if_needed()
    self._unmask()
    self.steps += 1""", """    pe = self.update(tiles, feat, pred, action)
    self.sleep_if_needed()
    self._unmask()
    self._post_lag(action, tile_at(tiles, x0, y0) == FOOD)
    self.steps += 1""")
# masks with lag when sense_energy off should not conflict: lag applied first, sense_energy off overrides below (unused combo)
# season-aware self-model call + HOLD plan
rep("""    def choose_action(self, tiles, companion):
        # Test 23: a committed plan (prediction pillar in use) takes the act until it ends""", """    def choose_action(self, tiles, companion):
        if self.dials.seasons and self.dials.use_self_model and self.dials.closed_loop and self.phase == "life":
            self.self_model.note_season(self.life_steps, self.winter)
        # Test 23: a committed plan (prediction pillar in use) takes the act until it ends""")
rep("""        if typ == "WITHDRAW":
            ta = min(H - 1, max(0, d - 1))""", """        if typ == "HOLD":
            # Test 25: stay put and rest through winter. Value = energy saved vs. wandering (no food in winter),
            # at the current marginal comfort of energy, plus what the site's reserve and shelter add, minus travel.
            steps = (self.self_model.winter_remaining() if (self.dials.use_self_model and self.dials.closed_loop)
                     else 100.0)
            steps = max(10.0, min(steps, 150.0))
            S = float(self.shelter[sy, sx]); St = float(self.store[sy, sx])
            c_rest = (self.self_model.cost_rest if (self.dials.use_self_model and self.dials.closed_loop) else 0.007)
            burn_hold = c_rest * (1.0 - SHELTER_SAVE * S)
            saved = max(0.0, c - burn_hold) * steps
            need = burn_hold * steps
            reserve_use = min(St, need) * 0.5
            E_end = max(0.0, self.battery + (RESERVE_BETA * float(self.store.sum()) if amb else 0.0) - c * steps)
            mu_h = float(self._mu(E_end))   # marginal comfort of energy where it would be needed: the end of a wandering winter
            return mu_h * (saved + reserve_use) - d * c * mu_h
        if typ == "WITHDRAW":
            ta = min(H - 1, max(0, d - 1))""")
rep("""            tend = min(H - 1, d + 3 * BANK_ROUNDS)
            return amt * RESERVE_BETA * float(g[tend] * mu[tend]) - travel - BANK_ROUNDS * 2 * OTHER_COST * mu0""",
    """            tend = min(H - 1, d + 3 * BANK_ROUNDS)
            val = amt * RESERVE_BETA * float(g[tend] * mu[tend])
            if self.dials.seasons:   # Test 25: value of energy needed later (zero extra when the projection is flat)
                later = g[tend:] * mu[tend:] - g[tend] * mu[tend]
                val += amt * 0.3 * float(max(0.0, later.max()))
            return val - travel - BANK_ROUNDS * 2 * OTHER_COST * mu0""")
rep("""        ys, xs = np.where(self.store > 0.05)
        st = [(int(x), int(y)) for x, y in zip(xs, ys) if dist[y, x] < 10 ** 6]""", """        if self.dials.seasons and self.winter and self.phase == "life":
            hs = [(self.x, self.y)]
            ys2, xs2 = np.where((self.store > 0.05) | (self.shelter > 0.1))
            hs += [(int(x), int(y)) for x, y in zip(xs2, ys2) if dist[y, x] < 10 ** 6]
            cands += [("HOLD", s) for s in hs]
        ys, xs = np.where(self.store > 0.05)
        st = [(int(x), int(y)) for x, y in zip(xs, ys) if dist[y, x] < 10 ** 6]""")
rep("""        if self.plan is None:
            if self.steps % PLAN_EVERY != 0 or self.battery < reserve or tile_at(tiles, self.x, self.y) == HAZARD:
                return None""", """        winter_now = bool(self.dials.seasons and self.winter and self.phase == "life")
        if self.plan is None:
            if (not winter_now and (self.steps % PLAN_EVERY != 0 or self.battery < reserve)) or tile_at(tiles, self.x, self.y) == HAZARD:
                return None""")
rep("""        if self.battery < reserve and p["typ"] != "WITHDRAW" and not (p["typ"] == "BANK" and at_site):
            return self._end_plan("emergency")
        if p["age"] > PLAN_MAX:
            return self._end_plan("timeout")
        if p["age"] % PLAN_REVAL == 0 and p["done"] == 0:""", """        if self.battery < reserve and p["typ"] not in ("WITHDRAW", "HOLD") and not (p["typ"] == "BANK" and at_site):
            return self._end_plan("emergency")
        if p["age"] > (HOLD_MAX if p["typ"] == "HOLD" else PLAN_MAX):
            return self._end_plan("timeout")
        if p["typ"] == "HOLD" and not winter_now:
            return self._end_plan("completed")
        if p["typ"] != "HOLD" and p["age"] % PLAN_REVAL == 0 and p["done"] == 0:""")
rep("""        typ = p["typ"]
        if typ in ("SHELTER", "PATH"):""", """        typ = p["typ"]
        if typ == "HOLD":
            if self.battery < 0.55 and self.store[sy, sx] > 0.02 and self.battery < 0.9:
                return WITHDRAW
            return 4
        if typ in ("SHELTER", "PATH"):""")
rep("""        return dict(typ=best[0], site=best[1], age=0, done=0, eats=0, target=None)""",
    """        return dict(typ=best[0], site=best[1], age=0, done=0, eats=0, target=None)""")
rep("""adopted={k: 0 for k in ("SHELTER", "PATH", "BANK", "WITHDRAW")},
                    completed={k: 0 for k in ("SHELTER", "PATH", "BANK", "WITHDRAW")},""",
    """adopted={k: 0 for k in ("SHELTER", "PATH", "BANK", "WITHDRAW", "HOLD")},
                    completed={k: 0 for k in ("SHELTER", "PATH", "BANK", "WITHDRAW", "HOLD")},""")
rep("""            if self.battery < 0.9 and p["eats"] < 3:
                p["eats"] += 1
                return 5
            p["done"] += 1; p["eats"] = 0
            return DEPOSIT""", """            if self.battery < 0.9 and p["eats"] < 3:
                p["eats"] += 1
                return 5
            if self.dials.seasons and self.battery < 0.6:   # Test 25: never deposit from a low battery
                return self._end_plan("emergency")
            p["done"] += 1; p["eats"] = 0
            return DEPOSIT""")
src = src.replace('"""Living Loop — Test 23', '"""Living Loop — Test 25 hard world (generated by make_t25_sim.py from living_loop_t23.py). Original: Test 23', 1)
open("living_loop_t25.py", "w").write(src)
print("ok")
