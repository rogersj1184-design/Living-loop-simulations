
p='t33_world.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n, (a, s.count(a))
    s=s.replace(a,b)
rep("COLD_TARGET = 0.0", """COLD_TARGET = 0.0
# pilot 3: lean seasons and cold snaps
LEAN = False               # lean seasons on/off
LEAN_EVERY, LEAN_LEN = 100, 50
LEAN_FOOD_TILES = 2        # ordinary food tiles that stay edible during a lean phase
LEAN_FOOD_GAIN = 0.10      # ordinary food value during a lean phase
LEAN_NUT_REGROW = 10       # uncracked nuts regrow faster
N_NUT_P3 = None            # optional override of nut count
SNAP_DRAIN = 0.0           # extra battery lost per unsheltered wind step (cold snap)""")
rep("""            if t > 0 and t % FOOD_REGROW == 0 and len(self.food) < N_FOOD:
                self._spawn(rng, self.food)""", """            if t > 0 and t % FOOD_REGROW == 0 and len(self.food) < N_FOOD:
                self._spawn(rng, self.food)
            lean = LEAN and (t % LEAN_EVERY) >= LEAN_EVERY - LEAN_LEN
            if lean != self.lean_now:
                self.lean_now = lean
                self._set_lean(lean, rng)
            if lean and t % LEAN_NUT_REGROW == 0 and len(self.nuts) + len(self.cracked) < self.n_nut:
                self._spawn(rng, self.nuts)""")
rep("""        if a == 5:   # EAT
            c.battery -= 0.010
            if p in self.food:
                c.battery = min(1.0, c.battery + c.eat_gain)
                c.eats_food += 1
                c.food_value += c.eat_gain""", """        if a == 5:   # EAT
            c.battery -= 0.010
            if p in self.food and not (self.lean_now and p in self.lean_hidden):
                g = LEAN_FOOD_GAIN if self.lean_now else c.eat_gain
                c.battery = min(1.0, c.battery + g)
                c.eats_food += 1
                c.food_value += g
                if self.lean_now:
                    c.lean_food_val += g
                else:
                    c.rich_food_val += g""")
rep("""                c.eats_cracked += 1
                c.food_value += NUT_GAIN""", """                c.eats_cracked += 1
                c.food_value += NUT_GAIN
                if self.lean_now:
                    c.lean_crack_val += NUT_GAIN; c.lean_eats_cracked += 1
                else:
                    c.rich_crack_val += NUT_GAIN""")
rep("""                        c.battery = float(max(0.0, c.battery - WIND_DRAIN))
""", """                        c.battery = float(max(0.0, c.battery - WIND_DRAIN - SNAP_DRAIN))
""")
rep("""        for (x, y) in self.food:
            v[y, x] = FOOD
        return v""", """        for (x, y) in self.food:
            if not (self.lean_now and (x, y) in self.lean_hidden):
                v[y, x] = FOOD
        return v""")
rep("""        self.tiles, self.objs, self.nuts, self.food, self.slopes, starts = self.make_world(rng)""", """        tiles, objs, nuts, food, slopes, starts = self.make_world(rng)
        self.lean_now = False
        self.lean_hidden = set()
        self.n_nut = N_NUT""")
# per-creature counters init
rep("""            c.wind_hits = 0
            c.sheltered = 0
""", """            c.wind_hits = 0
            c.sheltered = 0
            c.lean_food_val = c.lean_crack_val = c.rich_food_val = c.rich_crack_val = 0.0
            c.lean_eats_cracked = 0
""", 2)
# lineage parents
rep("""            c.parent_cid = p1.cid
""", """            c.parent_cid = p1.cid
            c.parent2_cid = p2.cid
""")
rep("""                                     food_value=round(c.food_value, 3)))""", """                                     food_value=round(c.food_value, 3), parent1=getattr(c, "parent_cid", -1),
                                     parent2=getattr(c, "parent2_cid", -1), tinker_base=f"{c.tinker_base:.5f}",
                                     lean_food_val=round(c.lean_food_val, 3), lean_crack_val=round(c.lean_crack_val, 3),
                                     rich_food_val=round(c.rich_food_val, 3), rich_crack_val=round(c.rich_crack_val, 3),
                                     strict_discoverer=int(c.cracks_made >= 5)))""")
rep("""                   discoverers=sum(1 for c in cs if is_discoverer(c)),""", """                   discoverers=sum(1 for c in cs if is_discoverer(c)),
                   strict_discoverers=sum(1 for c in cs if c.cracks_made >= 5),
                   lean_food_val=round(sum(c.lean_food_val for c in cs), 3),
                   lean_crack_val=round(sum(c.lean_crack_val for c in cs), 3),
                   rich_food_val=round(sum(c.rich_food_val for c in cs), 3),
                   rich_crack_val=round(sum(c.rich_crack_val for c in cs), 3),""")
# lean helper method
rep("""    def _sheltered(self, p):""", """    def _set_lean(self, lean, rng):
        if lean:
            fl = sorted(self.food)
            keep = set(fl[i] for i in rng.choice(len(fl), size=min(LEAN_FOOD_TILES, len(fl)), replace=False)) if fl else set()
            self.lean_hidden = set(fl) - keep
        else:
            self.lean_hidden = set()

    def _sheltered(self, p):""")
open(p,'w').write(s)
print('ok')
