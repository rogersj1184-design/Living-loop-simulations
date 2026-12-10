"""Builds living_loop_t17.py from the frozen Study 2 simulator (living_loop_v2.py) by
minimal, asserted text edits. With every new switch at its default (True) the code path
is identical to Study 2 (checked by check_repro.py)."""
src = open("living_loop_v2.py").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (old, src.count(old))
    src = src.replace(old, new)

# 1. new pillar switches (defaults = Study 2 behaviour)
rep("""    hunger_rule: bool = True
""", """    hunger_rule: bool = True
    # Tests 16-17 pillar switches (all True = Study 2 behaviour)
    sense_energy: bool = True    # Pillar 1a: controller can read its battery level
    sense_damage: bool = True    # Pillar 1b: controller can read its damage level
    sense_temp: bool = True      # Pillar 1c: controller can read its body temperature
    use_prediction: bool = True  # Pillar 2: forecasts guide action and perception
    repair_rule: bool = True     # hand-coded "rest when hurt or off set point" bonus
""")

# 2. Pillar 2 off: perception is the raw signal (no expectation/prediction prior)
rep("""        self.skin_perceived = np.clip(mix * prior + (1.0 - mix) * self.skin_actual, 0.0, 1.0)
""", """        self.skin_perceived = np.clip(mix * prior + (1.0 - mix) * self.skin_actual, 0.0, 1.0)
        if not self.dials.use_prediction:
            self.skin_perceived = self.skin_actual.copy()
""")
# Pillar 2 off: action scoring uses a 'nothing changes' forecast (same for every action)
rep("""        for a in range(N_ACT):
            pred, _ = self.predict(tiles, a)
""", """        for a in range(N_ACT):
            if self.dials.use_prediction:
                pred, _ = self.predict(tiles, a)
            else:
                pred = np.concatenate([self.skin_perceived, [self.battery, self.temp, self.damage]])
""")
# repair rule switch
rep("""                if self.damage > 0.15 or abs(self.temp - 0.5) > 0.12:
                    scores[a] += 0.7 + 0.5 * self.dials.caution""",
"""                if self.dials.repair_rule and (self.damage > 0.15 or abs(self.temp - 0.5) > 0.12):
                    scores[a] += 0.7 + 0.5 * self.dials.caution""")

# 3. Pillar 1 off: the controller reads fixed gauge values; physics uses the true body.
rep("""    def step(self, tiles, companion):
        if not self.alive:
            return
        # SENSE
        self.sense(tiles, companion)
        pain, _status, alarm = self.comfort_and_pain()
""", """    def _mask(self):
        \"\"\"Swap in what the controller can read about its own body (Pillar 1 switches).\"\"\"
        self._true_body = (self.battery, self.temp, self.damage)
        if not self.dials.sense_energy:
            self.battery = 0.88   # gauge stuck at the starting charge
        if not self.dials.sense_temp:
            self.temp = 0.50      # gauge stuck at set point
        if not self.dials.sense_damage:
            self.damage = 0.0     # gauge stuck at 'unhurt'

    def _unmask(self):
        self.battery, self.temp, self.damage = self._true_body

    def step(self, tiles, companion):
        if not self.alive:
            return
        _masked = not (self.dials.sense_energy and self.dials.sense_damage and self.dials.sense_temp)
        if _masked:
            return self._step_masked(tiles, companion)
        # SENSE
        self.sense(tiles, companion)
        pain, _status, alarm = self.comfort_and_pain()
""")
rep("""def move_companion(camp, pos, tiles, rng):""", """def _step_masked(self, tiles, companion):
    \"\"\"Same as Creature.step, but every controller read of battery/temp/damage goes through
    the masked gauges; ACT physics, death checks and logs use the true body.\"\"\"
    self.sense(tiles, companion)
    pain, _status, alarm = self.comfort_and_pain()
    self._mask()
    self.feel(pain, self.recent_pe)
    if self.dials.scripted_act:
        action = self.scripted_action(tiles)
    else:
        action = self.choose_action(tiles, companion)
    pred, feat = self.predict(tiles, action)
    x0, y0, bat0, temp0 = self.x, self.y, self.battery, self.temp
    if self.dials.use_self_model and self.dials.closed_loop:
        if action in MOVE_ACTS:
            dx, dy = DIRS[action]
            nxt = tile_at(tiles, self.x + dx, self.y + dy)
            blocked = nxt == WALL
        else:
            nxt = tile_at(tiles, self.x, self.y)
            blocked = False
        self.self_model.predict(action, self.x, self.y, self.battery, self.temp, nxt, blocked)
    self._unmask()
    self.apply_action(tiles, action, companion)
    self.check_alive()
    self._mask()
    if self.dials.use_self_model and self.dials.closed_loop:
        if action in MOVE_ACTS:
            dx, dy = DIRS[action]
            blocked = tile_at(tiles, x0 + dx, y0 + dy) == WALL
        else:
            blocked = False
        self.self_model.observe(
            action, x0, y0, bat0, temp0,
            self.x, self.y, self.battery, self.temp,
            tile_at(tiles, self.x, self.y), blocked,
        )
    pe = self.update(tiles, feat, pred, action)
    self.sleep_if_needed()
    self._unmask()
    self.steps += 1
    if self.phase == "life":
        self.life_steps += 1
        if companion is not None:
            if abs(self.x - companion[0]) + abs(self.y - companion[1]) <= 2:
                self.near_other += 1
        tr = self.trace
        tr.battery.append(self.battery)
        tr.temp.append(self.temp)
        tr.damage.append(self.damage)
        tr.valence.append(self.valence)
        tr.arousal.append(self.arousal)
        tr.pe.append(pe)
    return action


Creature._step_masked = _step_masked


def move_companion(camp, pos, tiles, rng):""")
open("living_loop_t17.py", "w").write(src)
print("ok")
