"""Builds living_loop_t21.py from the frozen Tests 16-17 simulator (living_loop_t17.py).
Every edit is an exact-match replacement (asserted), so the diff is fully documented here.
Test 21 adds ONE new action (BUILD), ONE per-tile structure layer (shelter), and ONE
documented foresight term. All three are identical in every condition."""
src = open("living_loop_t17.py").read()
def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:80])
    src = src.replace(a, b)

# 1. the new action
rep('ACTIONS = ["N", "E", "S", "W", "REST", "EAT", "LOOK"]',
    'ACTIONS = ["N", "E", "S", "W", "REST", "EAT", "LOOK", "BUILD"]\nBUILD = 7')
# 2. constants of the structure physics (fixed before any run; see PLAN.md)
rep("SIZE = 12\n", """SIZE = 12
# ---- Test 21 building physics (pre-registered, never tuned) ----
BUILD_COST = 0.030      # battery spent on one BUILD act (more than a step)
BUILD_ADD = 0.25        # shelter level added to the current tile (cap 1.0)
SHELTER_DECAY = 0.002   # every tile loses this much shelter per step unless rebuilt
SHELTER_SAVE = 0.60     # fraction of an act's battery cost refunded at shelter level 1
SHELTER_HEAL = 0.010    # extra damage healed per step at shelter level 1
SHELTER_COOL = 0.15     # extra pull of body temperature toward 0.5 at shelter level 1
SHELTER_SHIELD = 0.70   # fraction of hazard damage blocked at shelter level 1
FORESIGHT_SPAN = 125    # steps one BUILD_ADD lasts (BUILD_ADD / SHELTER_DECAY)
""")
# 3. predictor input gets the shelter level of the current tile
rep("""    + 1  # on food
    + N_ACT  # action""", """    + 1  # on food
    + 1  # shelter level of the current tile (Test 21)
    + N_ACT  # action""")
# 4. dial: can this world be built in?
rep("""    repair_rule: bool = True     # hand-coded "rest when hurt or off set point" bonus
""", """    repair_rule: bool = True     # hand-coded "rest when hurt or off set point" bonus
    build_world: bool = True     # Test 21: BUILD is possible (False = Test 17 world)
""")
# 5. state
rep("""        self.cause_of_numb = [""] * 4

    def reset_body""", """        self.cause_of_numb = [""] * 4
        self.shelter = np.zeros((SIZE, SIZE))
        self.builds = 0

    def reset_body""")
rep("""        self.known[:] = -1
        self.visits[:] = 0""", """        self.known[:] = -1
        self.shelter[:] = 0.0   # a new world starts with no structures
        self.visits[:] = 0""")
rep("""            self.looks = 0
            self.eats = 0
            self.numb_alarms = 0""", """            self.looks = 0
            self.eats = 0
            self.builds = 0
            self.numb_alarms = 0""")
# 6. features: shelter level as input
rep("""    def features(self, tiles, action: int, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None):""",
    """    def features(self, tiles, action: int, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None, shelter=None):""")
rep("""        on_food = 1.0 if tile_at(tiles, x, y) == FOOD else 0.0
        return np.concatenate(
            [
                self._adj_types(tiles, x, y),
                np.asarray(skin, dtype=float),
                [bat, temp, dmg],
                np.asarray(numb, dtype=float),
                [on_food],
                act,""", """        on_food = 1.0 if tile_at(tiles, x, y) == FOOD else 0.0
        sh = float(self.shelter[y, x]) if shelter is None else float(shelter)
        return np.concatenate(
            [
                self._adj_types(tiles, x, y),
                np.asarray(skin, dtype=float),
                [bat, temp, dmg],
                np.asarray(numb, dtype=float),
                [on_food],
                [sh],
                act,""")
# 7. foresight term (the one documented extension) + BUILD scored by the same machinery
rep("""        scores = np.zeros(N_ACT)
        for a in range(N_ACT):
            if self.dials.use_prediction:""", """        scores = np.zeros(N_ACT)
        foresight = self.build_foresight(tiles) if self.dials.build_world else 0.0
        for a in range(N_ACT):
            if a == BUILD and not self.dials.build_world:
                scores[a] = -1e9   # building is impossible in this world
                continue
            if self.dials.use_prediction:""")
rep("""            scores[a] += via_w * via
            scores[a] += cur_w * novelty""", """            scores[a] += via_w * via
            if a == BUILD:
                # Test 21 foresight: the act's own forecast (cost now) plus the forecast
                # per-step gain of the structure, times the steps it is expected to be used.
                scores[a] += via_w * foresight
            scores[a] += cur_w * novelty""")
rep("""    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()""", """    def build_foresight(self, tiles):
        \"\"\"Test 21 foresight term F = H * D (same code in every condition).
        D (Pillar 2, prediction): the learned predictor's forecast of how much more viable the
          body is after one REST step here with shelter s+BUILD_ADD than with shelter s.
          With prediction unused the forecast is 'nothing changes', so D = 0.
        H (place memory): expected steps spent on this tile during the FORESIGHT_SPAN steps the
          added shelter lasts = FORESIGHT_SPAN * (share of my visits in this world spent here).
          With memory off / open loop, visits stay 0, so H = 0.\"\"\"
        if not self.dials.use_prediction:
            return 0.0
        tot = float(self.visits.sum())
        if tot <= 0:
            return 0.0
        H = FORESIGHT_SPAN * float(self.visits[self.y, self.x]) / tot
        if H <= 0:
            return 0.0
        s = float(self.shelter[self.y, self.x])
        vias = []
        for sh in (s, min(1.0, s + BUILD_ADD)):
            y, _h = self.model.forward(self.features(tiles, 4, shelter=sh))
            vias.append(viability(*[float(np.clip(y[k], 0, 1)) for k in (4, 5, 6)]))
        return H * (vias[1] - vias[0])

    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()""")
# 8. physics
rep("""        cause = None
        if action in MOVE_ACTS:""", """        cause = None
        paid = {4: 0.007, 5: 0.010, 6: 0.010, BUILD: BUILD_COST}.get(action, self.move_drain)
        if action == BUILD and self.dials.build_world:
            self.battery -= BUILD_COST
            self.temp += 0.008
            self.shelter[self.y, self.x] = min(1.0, self.shelter[self.y, self.x] + BUILD_ADD)
            self.builds += 1
        elif action in MOVE_ACTS:""")
rep("""        # environment soaks into temperature and damage
        here = tile_at(tiles, self.x, self.y)
        if here == HEAT:
            self.temp += 0.045
        elif here == COLD:
            self.temp -= 0.045
        else:
            self.temp += (0.5 - self.temp) * 0.08
        if here == HAZARD:
            self.damage = min(1.0, self.damage + 0.09)""", """        # Test 21: a shelter on the tile the body ends on cuts drain, heals, steadies temp
        S = float(self.shelter[self.y, self.x])
        if S > 0:
            self.battery += SHELTER_SAVE * S * paid
            self.damage = max(0.0, self.damage - SHELTER_HEAL * S)
            self.temp += (0.5 - self.temp) * SHELTER_COOL * S
        # environment soaks into temperature and damage
        here = tile_at(tiles, self.x, self.y)
        if here == HEAT:
            self.temp += 0.045
        elif here == COLD:
            self.temp -= 0.045
        else:
            self.temp += (0.5 - self.temp) * 0.08
        if here == HAZARD:
            self.damage = min(1.0, self.damage + 0.09 * (1.0 - SHELTER_SHIELD * S))""")
rep("""        self.battery = float(np.clip(self.battery, 0, 1))
        self.temp = float(np.clip(self.temp, 0, 1))
        self.damage = float(np.clip(self.damage, 0, 1))
        return cause""", """        # structures decay unless maintained
        np.subtract(self.shelter, SHELTER_DECAY, out=self.shelter)
        np.clip(self.shelter, 0.0, 1.0, out=self.shelter)
        self.battery = float(np.clip(self.battery, 0, 1))
        self.temp = float(np.clip(self.temp, 0, 1))
        self.damage = float(np.clip(self.damage, 0, 1))
        return cause""")
src = src.replace('"""Living Loop — Stage 1 prototype.', '"""Living Loop — Test 21 building world (generated by make_t21_sim.py from living_loop_t17.py).', 1)
open("living_loop_t21.py", "w").write(src)
sm = open("self_model.py").read()
assert sm.count("N_ACT = 7\n") == 1
open("self_model.py", "w").write(sm.replace("N_ACT = 7\n", "N_ACT = 8  # Test 21: BUILD added; self-model treats it like any 'other' act\n"))
print("ok")
