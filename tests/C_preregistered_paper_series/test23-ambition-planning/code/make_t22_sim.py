"""Builds living_loop_t22.py + self_model_t22.py from the frozen Tests 16-17 simulator.
Every edit is an asserted exact-text replacement. All edits apply to every condition."""
src = open("living_loop_t17.py").read()
def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:90])
    src = src.replace(a, b)

rep('ACTIONS = ["N", "E", "S", "W", "REST", "EAT", "LOOK"]',
    'ACTIONS = ["N", "E", "S", "W", "REST", "EAT", "LOOK", "SHELTER", "PATH", "DEPOSIT", "WITHDRAW"]\n'
    'SHELTER, PATH, DEPOSIT, WITHDRAW = 7, 8, 9, 10\nINVEST = (7, 8, 9, 10)')
rep("LIFE_STEPS = 800\n", "LIFE_STEPS = 1200  # Test 22: longer life so durable payoffs can show up\n")
rep("from self_model import SelfModel", "from self_model_t22 import SelfModel")
rep("SIZE = 12\n", """SIZE = 12
NCELL = SIZE * SIZE
# ---- Test 22 structure physics (pre-registered, never tuned) ----
BUILD_COST = 0.030      # battery per SHELTER or PATH act
BUILD_ADD = 0.25        # level added per act (cap 1.0)
SHELTER_DECAY = 0.002   # per step (as Test 21)
SHELTER_SAVE = 0.60     # refund of any act's battery cost at shelter 1
SHELTER_HEAL = 0.010
SHELTER_COOL = 0.15
SHELTER_SHIELD = 0.70
PATH_DECAY = 0.001      # paths are durable: one act lasts 250 steps, full path 1000
PATH_SAVE = 0.80        # refund of a move's cost when the move ends on a path of level 1
REFUND_CAP = 0.90       # total refund never exceeds 90% of the act's cost
DEP_AMT = 0.20          # battery moved into the store per DEPOSIT (never below 0.10 left)
DEP_EFF = 0.95          # 5% lost on deposit
WD_AMT = 0.30           # max battery taken out per WITHDRAW
STORE_CAP = 3.0         # per tile
STORE_KEEP = 0.9995     # stores leak 0.05% per step (half-life ~1400 steps); they never relocate
OTHER_COST = 0.010      # DEPOSIT / WITHDRAW act cost
GAMMA = 0.98            # planner discount per step
""")
rep("""    + 1  # on food
    + N_ACT  # action""", """    + 1  # on food
    + 3  # shelter, path, store level here (Test 22)
    + N_ACT  # action""")
rep("""    repair_rule: bool = True     # hand-coded "rest when hurt or off set point" bonus
""", """    repair_rule: bool = True     # hand-coded "rest when hurt or off set point" bonus
    build_world: bool = True     # Test 22: SHELTER/PATH/DEPOSIT/WITHDRAW possible
    horizon: int = 100           # Test 22: planner horizon (steps); planner = Pillar 2 in use
""")
rep("""        self.cause_of_numb = [""] * 4

    def reset_body""", """        self.cause_of_numb = [""] * 4
        self.shelter = np.zeros((SIZE, SIZE))
        self.path = np.zeros((SIZE, SIZE))
        self.store = np.zeros((SIZE, SIZE))
        self.trans = np.zeros((NCELL, NCELL))   # learned place-transition counts (place memory)
        self._prev_cell = None
        self.inv = dict(shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, path_moves=0, moves=0)

    def reset_body""")
rep("""        self.known[:] = -1
        self.visits[:] = 0""", """        self.known[:] = -1
        self.shelter[:] = 0.0; self.path[:] = 0.0; self.store[:] = 0.0   # new world: no structures
        self.trans[:] = 0.0; self._prev_cell = None
        self.visits[:] = 0""")
rep("""            self.looks = 0
            self.eats = 0
            self.numb_alarms = 0""", """            self.looks = 0
            self.eats = 0
            self.inv = dict(shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, path_moves=0, moves=0)
            self.numb_alarms = 0""")
rep("""            self.visits[self.y, self.x] += 1""", """            self.visits[self.y, self.x] += 1
            cell = self.y * SIZE + self.x
            if self._prev_cell is not None:
                self.trans[self._prev_cell, cell] += 1.0
            self._prev_cell = cell""")
rep("""    def features(self, tiles, action: int, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None):""",
    """    def features(self, tiles, action: int, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None):  # noqa""")
rep("""        on_food = 1.0 if tile_at(tiles, x, y) == FOOD else 0.0
        return np.concatenate(
            [
                self._adj_types(tiles, x, y),
                np.asarray(skin, dtype=float),
                [bat, temp, dmg],
                np.asarray(numb, dtype=float),
                [on_food],
                act,""", """        on_food = 1.0 if tile_at(tiles, x, y) == FOOD else 0.0
        return np.concatenate(
            [
                self._adj_types(tiles, x, y),
                np.asarray(skin, dtype=float),
                [bat, temp, dmg],
                np.asarray(numb, dtype=float),
                [on_food],
                [self.shelter[y, x], self.path[y, x], min(1.0, self.store[y, x])],
                act,""")
rep("""        scores = np.zeros(N_ACT)
        for a in range(N_ACT):
            if self.dials.use_prediction:""", """        scores = np.zeros(N_ACT)
        plan = self.plan_values() if self.dials.build_world else np.zeros(N_ACT)
        self._last_plan = plan
        for a in range(N_ACT):
            if a in INVEST and not self.dials.build_world:
                scores[a] = -1e9   # building/storing impossible in this world
                continue
            if self.dials.use_prediction:""")
rep("""            scores[a] += via_w * via
            scores[a] += cur_w * novelty""", """            scores[a] += via_w * via
            scores[a] += via_w * plan[a]   # Test 22 planner value (0 for non-investment acts)
            scores[a] += cur_w * novelty""")
rep("""    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()""", '''    def plan_values(self):
        """Test 22 multi-step planner (Pillar 2 in use). Returns a value per action, in the
        creature's own viability units (energy x marginal viability, discounted), for the four
        investment acts; 0 for all others. Exactly what it gets:
          * WORLD MODEL (learned): place-transition matrix from its own moves in this world
            (place memory). Rolled out H steps -> p_here[t] = chance of being on this tile at t.
            No place memory / open loop -> no transitions -> it assumes it stays put.
          * SELF PROJECTION (self-model, Pillar 3): projected battery trajectory b[t] from the
            learned per-step cost, meal interval and meal gain (sawtooth). Self-model off ->
            no projection: b[t] = current battery for the whole horizon.
          * GIVEN: the structure rules (refund rates, decay, store amounts) -- the creature
            knows what its building does; it must foresee WHEN and WHERE it pays.
        Prediction off -> planner unused -> all zeros (Test 17/21 behaviour)."""
        H = int(self.dials.horizon)
        vals = np.zeros(N_ACT)
        if not self.dials.use_prediction or H <= 0:
            return vals
        here = self.y * SIZE + self.x
        # world-model rollout
        if self.dials.closed_loop and self.dials.memory and self.trans.sum() > 0:
            T = self.trans.copy()
            rs = T.sum(axis=1)
            empty = rs == 0
            T[empty, :] = 0.0
            T[empty, np.where(empty)[0]] = 1.0
            rs[empty] = 1.0
            T /= rs[:, None]
            d = np.zeros(NCELL); d[here] = 1.0
            p_here = np.empty(H)
            for t in range(H):
                d = d @ T
                p_here[t] = d[here]
        else:
            p_here = np.ones(H)
        # self projection
        sm_on = self.dials.use_self_model and self.dials.closed_loop
        if sm_on:
            b, meal = self.self_model.project(self.battery, H)
            c_move = self.self_model.cost_move
        else:
            b, meal = np.full(H, self.battery), H
            c_move = 0.020
        t1 = np.arange(1, H + 1)
        g = GAMMA ** t1
        MV = 0.5 / 0.45
        mv = np.where(b < 0.45, MV, 0.0)
        low = b < 0.45
        hurt = 1.0 if self.damage > 0.02 else 0.0
        # SHELTER: refunds + healing while the added level lasts, weighted by being here
        S = float(self.shelter[self.y, self.x])
        dS = np.clip(min(BUILD_ADD, 1.0 - S) - SHELTER_DECAY * t1, 0, None)
        vals[SHELTER] = float(np.sum(g * p_here * dS * (SHELTER_SAVE * c_move * mv + SHELTER_HEAL * 0.25 * hurt)))
        # PATH: cheaper moves onto this tile while the added level lasts
        P = float(self.path[self.y, self.x])
        dP = np.clip(min(BUILD_ADD, 1.0 - P) - PATH_DECAY * t1, 0, None)
        vals[PATH] = float(np.sum(g * p_here * dP * PATH_SAVE * c_move * mv))
        # chance-weighted use of stored energy here in a future low moment
        E_use = float(min(1.0, np.sum(g * p_here * low)))
        # DEPOSIT: bank now, use later when low here; cost = deeper trough before the next meal
        D = min(DEP_AMT, max(0.0, self.battery - 0.10))
        if D > 0 and float(self.store[self.y, self.x]) < STORE_CAP:
            m = max(1, min(H, int(meal)))
            trough = float(np.max(g[:m] * np.where(b[:m] - D < 0.45, MV, 0.0)))
            vals[DEPOSIT] = DEP_EFF * D * MV * E_use - D * trough
        # WITHDRAW: lift the trough now/before next meal vs keep it for a later low moment
        W = min(WD_AMT, float(self.store[self.y, self.x]), 1.0 - self.battery)
        if W > 0:
            m = max(1, min(H, int(meal)))
            now_mv = MV if self.battery < 0.45 else 0.0
            lift = max(now_mv, float(np.max(g[:m] * mv[:m])))
            vals[WITHDRAW] = W * lift - W * MV * E_use * 0.5
        return vals

    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()''')
rep("""        cause = None
        if action in MOVE_ACTS:""", """        cause = None
        paid = {4: 0.007, 5: 0.010, 6: 0.010, SHELTER: BUILD_COST, PATH: BUILD_COST,
                DEPOSIT: OTHER_COST, WITHDRAW: OTHER_COST}.get(action, self.move_drain)
        bw = self.dials.build_world
        if action in (SHELTER, PATH, DEPOSIT, WITHDRAW):
            self.battery -= paid
            if action in (SHELTER, PATH):
                self.temp += 0.008
            if bw and action == SHELTER:
                self.shelter[self.y, self.x] = min(1.0, self.shelter[self.y, self.x] + BUILD_ADD)
                self.inv["shelter"] += 1
            elif bw and action == PATH:
                self.path[self.y, self.x] = min(1.0, self.path[self.y, self.x] + BUILD_ADD)
                self.inv["path"] += 1
            elif bw and action == DEPOSIT:
                D = min(DEP_AMT, max(0.0, self.battery - 0.10), (STORE_CAP - self.store[self.y, self.x]) / DEP_EFF)
                if D > 0:
                    self.battery -= D
                    self.store[self.y, self.x] += DEP_EFF * D
                    self.inv["deposit"] += 1; self.inv["dep_e"] += D
            elif bw and action == WITHDRAW:
                W = min(WD_AMT, self.store[self.y, self.x], 1.0 - self.battery)
                if W > 0:
                    self.battery += W
                    self.store[self.y, self.x] -= W
                    self.inv["withdraw"] += 1; self.inv["wd_e"] += W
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
            self.damage = min(1.0, self.damage + 0.09)""", """        # Test 22 structures on the tile the body ends on
        S = float(self.shelter[self.y, self.x])
        P = float(self.path[self.y, self.x])
        refund = SHELTER_SAVE * S
        if action in MOVE_ACTS:
            self.inv["moves"] += 1
            refund += PATH_SAVE * P
            if P >= 0.25:
                self.inv["path_moves"] += 1
        if refund > 0:
            self.battery += min(REFUND_CAP, refund) * paid
        if S > 0:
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
        return cause""", """        # decay / leak
        np.subtract(self.shelter, SHELTER_DECAY, out=self.shelter); np.clip(self.shelter, 0, 1, out=self.shelter)
        np.subtract(self.path, PATH_DECAY, out=self.path); np.clip(self.path, 0, 1, out=self.path)
        self.store *= STORE_KEEP
        self.battery = float(np.clip(self.battery, 0, 1))
        self.temp = float(np.clip(self.temp, 0, 1))
        self.damage = float(np.clip(self.damage, 0, 1))
        return cause""")
src = src.replace('"""Living Loop — Stage 1 prototype.', '"""Living Loop — Test 22 foresight building world (generated by make_t22_sim.py).', 1)
open("living_loop_t22.py", "w").write(src)

sm = open("self_model.py").read()
def srep(a, b):
    global sm
    assert sm.count(a) == 1, a[:80]
    sm = sm.replace(a, b)
srep("N_ACT = 7\n", "N_ACT = 11  # Test 22: SHELTER, PATH, DEPOSIT, WITHDRAW\n")
srep("""        self._pred = None  # (x, y, bat, temp)
""", """        self._pred = None  # (x, y, bat, temp)
        # Test 22: projected model of its own future needs
        self.act_dbat = {7: -0.03, 8: -0.03, 9: -0.11, 10: 0.0}  # learned battery change of new acts
        self.cost_step = 0.020   # learned battery cost per ordinary step
        self.meal_m = 30.0       # learned steps between eating bouts
        self.meal_g = 0.50       # learned battery gained per eating bout
        self.t = 0
        self.last_eat_t = -99
        self.last_bout_t = None
        self.cur_bout = 0.0

    def project(self, b0: float, H: int):
        \"\"\"Projected battery trajectory over H steps (sawtooth: drain per step, refill per bout).
        Returns (trajectory, steps until the next expected meal).\"\"\"
        since = (self.t - self.last_bout_t) if self.last_bout_t is not None else 0
        nxt = max(1.0, self.meal_m - since)
        first = int(np.ceil(nxt))
        b = b0
        out = np.empty(H)
        for k in range(1, H + 1):
            b -= self.cost_step
            if k >= nxt:
                b = min(1.0, b + self.meal_g)
                nxt += max(1.0, self.meal_m)
            out[k - 1] = max(0.0, b)
        return out, first
""")
srep("""        elif action == 5:  # EAT
            nbat = max(0.0, bat - self.cost_other)
            if next_tile == FOOD:
                nbat = min(1.0, nbat + self.gain_eat)
        else:  # LOOK""", """        elif action == 5:  # EAT
            nbat = max(0.0, bat - self.cost_other)
            if next_tile == FOOD:
                nbat = min(1.0, nbat + self.gain_eat)
        elif action >= 7:  # Test 22 investment acts: learned battery change
            nbat = float(np.clip(bat + self.act_dbat[action], 0, 1))
        else:  # LOOK""")
srep("""        alpha = 0.12
        if action in MOVE_ACTS:""", """        alpha = 0.12
        # Test 22: learn the quantities the projection needs
        self.t += 1
        dbat = bat1 - bat0
        if action >= 7:
            self.act_dbat[action] = (1 - alpha) * self.act_dbat[action] + alpha * dbat
        elif action != 5:
            self.cost_step = 0.95 * self.cost_step + 0.05 * max(0.0, -dbat)
        elif dbat > 0:
            if self.t - self.last_eat_t > 3:
                if self.last_bout_t is not None:
                    self.meal_m = 0.85 * self.meal_m + 0.15 * (self.t - self.last_bout_t)
                    self.meal_g = 0.85 * self.meal_g + 0.15 * self.cur_bout
                self.cur_bout = 0.0
                self.last_bout_t = self.t
            self.cur_bout += dbat
            self.last_eat_t = self.t
        if action in MOVE_ACTS:""")
open("self_model_t22.py", "w").write(sm)
print("ok")
