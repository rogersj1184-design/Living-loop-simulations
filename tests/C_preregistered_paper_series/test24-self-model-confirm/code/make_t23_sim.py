"""Builds living_loop_t23.py from living_loop_t22.py (itself generated from the frozen Tests 16-17 simulator).
Every edit is an asserted exact-text replacement. All edits apply to every condition; the two
new dials (ambition, committed planner via use_prediction) are what conditions switch."""
src = open("living_loop_t22.py").read()
def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:90])
    src = src.replace(a, b)

rep("LIFE_STEPS = 1200  # Test 22: longer life so durable payoffs can show up\n",
    "LIFE_STEPS = 800  # Test 23: back to 800 (1,200 left only 9-19% survivors in Test 22: floor effect)\n")
rep("GAMMA = 0.98            # planner discount per step\n", """GAMMA = 0.98            # planner discount per step
# ---- Test 23: ambition utility and committed planner (pre-registered, never tuned) ----
U_TAU = 0.35            # curvature of the energy utility u(E) = (1-exp(-E/tau)) / (1-exp(-1/tau))
RESERVE_BETA = 0.5      # banked energy counts half as much as energy in the body (it must be fetched)
E_MAX = 1.5             # utility stops rising above this total
PLAN_EVERY = 10         # steps between planning attempts when no plan is active
PLAN_REVAL = 10         # steps between re-valuations of an active plan
PLAN_MAX = 60           # a plan older than this is dropped
N_SITES = 6             # candidate build sites = most-expected future cells
BANK_ROUNDS = 3         # a bank plan = up to 3 x (eat to >= 0.9, then deposit)


def u_amb(E):
    E = np.clip(E, 0.0, E_MAX)
    return (1.0 - np.exp(-E / U_TAU)) / (1.0 - np.exp(-1.0 / U_TAU))


def du_amb(E):
    E = np.asarray(E, dtype=float)
    d = np.exp(-np.clip(E, 0, E_MAX) / U_TAU) / U_TAU / (1.0 - np.exp(-1.0 / U_TAU))
    return np.where(E < E_MAX, d, 0.0)
""")
rep("""    horizon: int = 100           # Test 22: planner horizon (steps); planner = Pillar 2 in use
""", """    horizon: int = 100           # Test 22: planner horizon (steps); planner = Pillar 2 in use
    ambition: bool = True        # Test 23: concave utility over body energy + banked reserve
""")
rep("""        self.inv = dict(shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, path_moves=0, moves=0)

    def reset_body""", """        self.inv = dict(shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, path_moves=0, moves=0)
        self.plan = None
        self.pstats = self._new_pstats()

    @staticmethod
    def _new_pstats():
        return dict(adopted={k: 0 for k in ("SHELTER", "PATH", "BANK", "WITHDRAW")},
                    completed={k: 0 for k in ("SHELTER", "PATH", "BANK", "WITHDRAW")},
                    aborted={k: 0 for k in ("emergency", "timeout", "value_collapse", "unreachable", "site_gone", "hazard")},
                    plan_acts=0, plan_invest=0)

    def via(self, bat, temp, dmg, R=None):
        \"\"\"The creature's comfort ('okay') signal. Ambition on: the battery term is a concave utility of
        body energy plus half the banked reserve. Ambition off: the Test 17-22 viability (flat above 0.45).\"\"\"
        if not self.dials.ambition:
            return viability(bat, temp, dmg)
        if R is None:
            R = float(self.store.sum())
        temp_ok = 1.0 - float(np.clip((abs(temp - 0.5) - 0.06) / 0.35, 0, 1))
        dmg_ok = 1.0 - float(np.clip(dmg, 0, 1))
        return 0.5 * float(u_amb(bat + RESERVE_BETA * R)) + 0.25 * temp_ok + 0.25 * dmg_ok

    def reset_body""")
rep("""            self.inv = dict(shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, path_moves=0, moves=0)
            self.numb_alarms = 0""", """            self.inv = dict(shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, path_moves=0, moves=0)
            self.pstats = self._new_pstats()
            self.numb_alarms = 0""")
rep("""        self.trans[:] = 0.0; self._prev_cell = None""", """        self.trans[:] = 0.0; self._prev_cell = None
        self.plan = None   # Test 23: a new world cancels any plan""")
rep("""        via = viability(self.battery, self.temp, self.damage)""", """        via = self.via(self.battery, self.temp, self.damage)""")
rep("""        plan = self.plan_values() if self.dials.build_world else np.zeros(N_ACT)""",
    """        plan = np.zeros(N_ACT)  # Test 23: no per-step planner bonus; the planner commits to plans instead""")
rep("""            via = viability(p_bat, p_temp, p_dmg)""", """            R_after = float(self.store.sum())
            if self.dials.use_prediction and self.dials.build_world:
                if a == DEPOSIT:
                    R_after += DEP_EFF * min(DEP_AMT, max(0.0, self.battery - 0.10))
                elif a == WITHDRAW:
                    R_after -= min(WD_AMT, float(self.store[self.y, self.x]), 1.0 - self.battery)
            via = self.via(p_bat, p_temp, p_dmg, R_after)""")
# committed planner
rep("""    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()""", '''    # ---------------- Test 23 committed planner ----------------
    def _bfs(self):
        """Distances and first moves over the remembered map (known, not wall/hazard)."""
        INF = 10 ** 6
        dist = np.full((SIZE, SIZE), INF, dtype=int)
        first = np.full((SIZE, SIZE), -1, dtype=int)
        dist[self.y, self.x] = 0
        q = deque([(self.x, self.y)])
        while q:
            x, y = q.popleft()
            for a, (dx, dy) in enumerate(DIRS):
                nx, ny = x + int(dx), y + int(dy)
                if not in_bounds(nx, ny) or dist[ny, nx] < INF:
                    continue
                k = self.known[ny, nx]
                if k < 0 or k == WALL or k == HAZARD:
                    continue
                dist[ny, nx] = dist[y, x] + 1
                first[ny, nx] = a if (x, y) == (self.x, self.y) else first[y, x]
                q.append((nx, ny))
        return dist, first

    def _rollout(self, H):
        """Learned place-transition model rolled out H steps: D[t, cell] (Test 22 world model)."""
        here = self.y * SIZE + self.x
        D = np.zeros((H, NCELL))
        if self.trans.sum() <= 0:
            D[:, here] = 1.0
            return D
        T = self.trans.copy(); rs = T.sum(axis=1); empty = rs == 0
        T[empty, :] = 0.0; T[empty, np.where(empty)[0]] = 1.0; rs[empty] = 1.0; T /= rs[:, None]
        d = np.zeros(NCELL); d[here] = 1.0
        for t in range(H):
            d = d @ T
            D[t] = d
        return D

    def _mu(self, E):
        """Marginal comfort of one unit of energy (the slope of its own via in the battery term)."""
        if self.dials.ambition:
            return 0.5 * du_amb(E)
        return np.where(np.asarray(E) < 0.45, 0.5 / 0.45, 0.0)

    def _project(self, H):
        if self.dials.use_self_model and self.dials.closed_loop:
            b, _meal = self.self_model.project(self.battery, H)
            return b, self.self_model.cost_move
        return np.full(H, self.battery), 0.020   # no projected self: energy stays as it is now

    def _value(self, typ, site, D, b, c, dist):
        """Net value of a plan in comfort units: future energy/health gains, discounted and weighted by
        where it expects to be (world model) and how much energy will matter then (projected self), minus
        what it costs now (travel + acts)."""
        H = len(b); t1 = np.arange(1, H + 1); g = GAMMA ** t1
        R = float(self.store.sum()); amb = self.dials.ambition
        E = b + (RESERVE_BETA * R if amb else 0.0)
        mu = self._mu(E)
        mu0 = float(self._mu(self.battery + (RESERVE_BETA * R if amb else 0.0)))
        sx, sy = site
        d = int(dist[sy, sx])
        if d >= 10 ** 6:
            return -1e9
        travel = d * c * mu0
        cell = sy * SIZE + sx
        if typ in ("SHELTER", "PATH"):
            lvl = float(self.shelter[sy, sx] if typ == "SHELTER" else self.path[sy, sx])
            k = int(np.ceil((1.0 - lvl) / BUILD_ADD - 1e-9))
            if k < 1:
                return -1e9
            add = min(1.0, lvl + BUILD_ADD * k) - lvl
            if typ == "SHELTER":
                hurt = 1.0 if self.damage > 0.02 else 0.0
                dS = np.clip(add - SHELTER_DECAY * t1, 0, None)
                ben = float(np.sum(g * D[:, cell] * dS * (SHELTER_SAVE * c * mu + SHELTER_HEAL * 0.25 * hurt)))
            else:
                dP = np.clip(add - PATH_DECAY * t1, 0, None)
                ben = float(np.sum(g * D[:, cell] * dP * PATH_SAVE * c * mu))
            return ben - travel - k * BUILD_COST * mu0
        if typ == "BANK":
            amt = min(BANK_ROUNDS * DEP_AMT * DEP_EFF, STORE_CAP - float(self.store[sy, sx]))
            if amt <= 0 or not amb:
                return -1e9 if amt <= 0 else -travel   # without ambition a reserve has no value to it
            tend = min(H - 1, d + 3 * BANK_ROUNDS)
            return amt * RESERVE_BETA * float(g[tend] * mu[tend]) - travel - BANK_ROUNDS * 2 * OTHER_COST * mu0
        if typ == "WITHDRAW":
            ta = min(H - 1, max(0, d - 1))
            b_arr = max(0.0, self.battery - d * c)
            W = min(2 * WD_AMT, float(self.store[sy, sx]), 1.0 - b_arr)
            if W <= 0:
                return -1e9
            keep = RESERVE_BETA if amb else 0.0
            return (1.0 - keep) * W * float(g[ta] * mu[ta]) - travel - 2 * OTHER_COST * mu0
        return -1e9

    def _candidates(self, D, dist):
        g = GAMMA ** np.arange(1, D.shape[0] + 1)
        occ = (g[:, None] * D).sum(axis=0).reshape(SIZE, SIZE)
        occ = np.where(dist < 10 ** 6, occ, -1.0)
        order = np.argsort(occ.ravel())[::-1][:N_SITES]
        sites = [(int(i % SIZE), int(i // SIZE)) for i in order if occ.ravel()[i] > 0]
        cands = [("SHELTER", s) for s in sites] + [("PATH", s) for s in sites]
        foods = [p for p in self._remembered(FOOD) if dist[p[1], p[0]] < 10 ** 6]
        if foods:
            cands.append(("BANK", min(foods, key=lambda p: dist[p[1], p[0]])))
        ys, xs = np.where(self.store > 0.05)
        st = [(int(x), int(y)) for x, y in zip(xs, ys) if dist[y, x] < 10 ** 6]
        if st:
            cands.append(("WITHDRAW", min(st, key=lambda p: dist[p[1], p[0]])))
        return cands

    def _make_plan(self):
        H = max(1, int(self.dials.horizon))
        dist, _ = self._bfs()
        D = self._rollout(H)
        b, c = self._project(H)
        best, bv = None, 0.0
        for typ, site in self._candidates(D, dist):
            v = self._value(typ, site, D, b, c, dist)
            if v > bv:
                best, bv = (typ, site), v
        if best is None:
            return None
        self.pstats["adopted"][best[0]] += 1
        return dict(typ=best[0], site=best[1], age=0, done=0, eats=0, target=None)

    def _end_plan(self, how):
        if how == "completed":
            self.pstats["completed"][self.plan["typ"]] += 1
        else:
            self.pstats["aborted"][how] += 1
        self.plan = None
        return None

    def _plan_step(self, tiles):
        reserve = 0.28 + 0.30 * self.dials.caution
        if self.plan is None:
            if self.steps % PLAN_EVERY != 0 or self.battery < reserve or tile_at(tiles, self.x, self.y) == HAZARD:
                return None
            self.plan = self._make_plan()
            if self.plan is None:
                return None
        p = self.plan
        p["age"] += 1
        sx, sy = p["site"]
        at_site = (self.x, self.y) == (sx, sy)
        if tile_at(tiles, self.x, self.y) == HAZARD:
            return self._end_plan("hazard")
        if self.battery < reserve and p["typ"] != "WITHDRAW" and not (p["typ"] == "BANK" and at_site):
            return self._end_plan("emergency")
        if p["age"] > PLAN_MAX:
            return self._end_plan("timeout")
        if p["age"] % PLAN_REVAL == 0 and p["done"] == 0:
            H = max(1, int(self.dials.horizon))
            dist, _ = self._bfs()
            b, c = self._project(H)
            if self._value(p["typ"], p["site"], self._rollout(H), b, c, dist) <= 0:
                return self._end_plan("value_collapse")
        if not at_site:
            dist, first = self._bfs()
            a = int(first[sy, sx])
            if a < 0:
                return self._end_plan("unreachable")
            return a
        typ = p["typ"]
        if typ in ("SHELTER", "PATH"):
            lvl = self.shelter[sy, sx] if typ == "SHELTER" else self.path[sy, sx]
            if lvl >= 1.0 - 1e-9 or p["done"] >= 4:
                return self._end_plan("completed")
            p["done"] += 1
            return SHELTER if typ == "SHELTER" else PATH
        if typ == "BANK":
            if tile_at(tiles, sx, sy) != FOOD:
                return self._end_plan("site_gone")
            if p["done"] >= BANK_ROUNDS:
                return self._end_plan("completed")
            if self.battery < 0.9 and p["eats"] < 3:
                p["eats"] += 1
                return 5
            p["done"] += 1; p["eats"] = 0
            return DEPOSIT
        if typ == "WITHDRAW":
            if self.store[sy, sx] < 0.01 or self.battery >= 0.95 or p["done"] >= 2:
                return self._end_plan("completed")
            p["done"] += 1
            return WITHDRAW
        return self._end_plan("timeout")

    def choose_action(self, tiles, companion):
        # Test 23: a committed plan (prediction pillar in use) takes the act until it ends
        if (self.dials.use_prediction and self.dials.build_world and self.dials.closed_loop
                and self.dials.memory and self.dials.horizon > 0):
            a = self._plan_step(tiles)
            if a is not None:
                self.pstats["plan_acts"] += 1
                if a in INVEST:
                    self.pstats["plan_invest"] += 1
                return int(a)
        pain, _status, alarm = self.comfort_and_pain()''')
src = src.replace('"""Living Loop — Test 22 foresight building world (generated by make_t22_sim.py).',
                  '"""Living Loop — Test 23 ambition + committed planning (generated by make_t23_sim.py from living_loop_t22.py).', 1)
open("living_loop_t23.py", "w").write(src)
print("ok")
