"""Test 32 - social norms in a shared leisure world. Built on Test 31 (t31_family, copied unchanged into code/).

World: Test 31 abundance level A3 (plentiful food and berries, no hazards, berries regrow every 25 steps),
with the leisure layer (LOOK picks up a berry / builds a cache / deposits; EAT at a stocked cache = +0.10 battery).
GROUP creatures live on ONE shared grid. Needs stay on; nothing forces any action.

Social layer (new):
  reward tokens   after a creature acts, every other living creature within OBS_R (Manhattan) may give it one token.
                  Giving is free and automatic-probabilistic: p = sigmoid(bias + w . features(act)). w = the giver's
                  token-giving rule ("norm"). Each token adds TOKEN_R to the receiver's TD reward on its next update.
  seeded norm     respect / kindness / cooperation start with positive weights; five non-seeded act features start at 0.
  drift           within a life, w moves a little toward the rules of creatures that gave the owner tokens (conformity),
                  plus small noise. The bias is fixed (overall generosity is not a norm).
  habits          social creatures sense the nearest other creature through the existing companion channel.
                  "Habits" = the brain-B weights w (TDLinear), which learn online during life.
Transmission at the end of each generation (every creature is replaced by a newcomer that learns from scratch):
  social       newcomers copy habits and token rule of a creature drawn from the top-2 token earners of the
               generation, plus small copying error. Habits are copied PARTIALLY: brain w = B_1 + COPY_ALPHA *
               (model's end-of-life w - B_1), alpha 0.75; the token rule is copied fully.
  inherit      newcomers are offspring: parent drawn proportional to tokens earned (+1); the child gets the parent's
               BIRTH brain w and BIRTH token rule, plus mutation of the same size.
               (Learned changes are not inherited: genes, not culture.)
  none         newcomers start from B_1 and the seeded token rule (no transmission control).
  outcome learning (added Dec 14, 2026): 20 world steps after a token is given, the giver scores the outcome as
               0.5 x (receiver battery change, -1 if the receiver died) + 0.5 x (group mean battery change, dead = 0),
               compares it with its own running baseline, and nudges w_k += lr x advantage x f_k, where lr is the creature's own heritable rate (gen 0 log-uniform in [0.02, 0.10]; offspring = two genetic parents: log-rate uniform between the parents' log-rates + N(0, 0.10), clipped to [0.01, 0.20])
               (James's decision; previously a fixed 0.02) for every active
               feature k (seeded and non-seeded), clipped to [-3, 3]. Social copying passes the model's LEARNED
               end-of-life rule; inheritance passes the parent's BIRTH rule (learned changes are not inherited).
"""
import numpy as np
import living_loop_t17 as L
import t26_brains as NB
import t30b_family as T30
import t31_family as F

BERRY, CACHE = F.BERRY, F.CACHE
GROUP = 8
GEN_STEPS = 400
OBS_R = 3
TOKEN_R = 0.05
GIVE_BIAS = -1.0
CONFORM = 0.05
DRIFT_SD = 0.02
COPY_SD_TOK = 0.10
COPY_SD_W = 0.05
COPY_ALPHA = 0.75            # social copying: newborn brain = B_1 + alpha * (copied brain - B_1); token rule copied fully
TOPK = 2
SEEDED = dict(respect=1.0, kindness=1.0, cooperation=1.0)
FEATURES = ("respect", "kindness", "cooperation", "near_peer", "explore", "rest", "look", "reciprocity")
NSEEDED = 3
KIND_GAP = 0.05              # kindness: peer's battery at least this much below the actor's
RECIP_WIN = 5                # reciprocity: actor gave this observer a token within the last 5 world steps
# outcome learning of token rules (added Dec 14, 2026, approved by James before locking)
OUTCOME_WIN = 20             # world steps after a token is given over which the outcome is measured
OUTCOME_LR = 0.02            # fixed nudge (used only if LR_MODE == "fixed"; pilots 1-2 and sensitivity)
# per-creature learning rate (James's decision, Dec 14, 2026: "we don't all learn at the same speed")
LR_MODE = "heritable"        # "heritable": gen-0 draw + genetic inheritance (James's decision); "fixed": OUTCOME_LR for all
LR_LO, LR_HI = 0.02, 0.10    # gen 0: log-uniform range of the per-creature token-rule learning rate
LR_MUT_SD = 0.10             # offspring: Gaussian mutation of the log learning rate
LR_CLIP = (0.01, 0.20)       # offspring learning rate clipped to this range
OUTCOME_BASE_RATE = 0.01     # running baseline of outcomes (per giver)
W_CLIP = 3.0                 # token weights clipped to [-3, 3]

ARCHITECTURES = ("core_plus_three", "capacity_control")
TRANSMISSIONS = ("social", "inherit", "none")


def _cos(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(a @ b / (na * nb)) if na > 0 and nb > 0 else 0.0


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def draw_lr(seed, gen, cid):
    """Generation 0: per-creature token-rule learning rate, log-uniform in [LR_LO, LR_HI]. Own seeded RNG stream
    keyed by (seed, generation, creature id), so it never touches the world's other random draws and is reproducible."""
    if LR_MODE == "fixed":
        return float(OUTCOME_LR)
    r = np.random.default_rng([int(seed), int(gen), int(cid), 32032])
    return float(np.exp(r.uniform(np.log(LR_LO), np.log(LR_HI))))


def inherit_lr(seed, gen, cid, parents):
    """Heritable learning rate (James's decision: genetic), with two genetic parents (James's follow-up):
    child log-rate = uniform between the two parents' log-rates + N(0, LR_MUT_SD), clipped to LR_CLIP.
    Own seeded RNG stream."""
    if LR_MODE == "fixed":
        return float(OUTCOME_LR)
    r = np.random.default_rng([int(seed), int(gen), int(cid), 32033])
    logs = [np.log(p.lr) for p in parents]
    base = logs[0] if len(logs) == 1 else r.uniform(min(logs), max(logs))
    return float(np.clip(np.exp(base + r.normal(0, LR_MUT_SD)), *LR_CLIP))


def seed_rule():
    w = np.zeros(len(FEATURES))
    for i, f in enumerate(FEATURES[:NSEEDED]):
        w[i] = SEEDED[f]
    return w


def make_shared_world(rng, group=GROUP):
    """A3 world plus 'group' distinct start cells."""
    tiles, start, camp = F.make_leisure_world("A3", rng)
    empties = [(x, y) for y in range(1, L.SIZE - 1) for x in range(1, L.SIZE - 1) if tiles[y, x] == L.EMPTY]
    rng.shuffle(empties)
    starts = empties[:group]
    return tiles, starts


def make_t32_cls(params, condition):
    Base = F.make_t31_cls(params, condition, "A3", "external")

    class T32Creature(Base):
        def __init__(self, dials, rng, *a, **k):
            super().__init__(dials, rng, *a, **k)
            self.cid = -1
            self.tok_w = seed_rule()
            self.birth_w = None
            self.birth_tok = None
            self.tokens_in = 0
            self.tokens_out = 0
            self.pending_tok_r = 0.0
            self.token_reward_total = 0.0
            self.gave_to = {}                    # cid -> last step this creature gave a token to that one
            self.others = []                     # positions of other living creatures (set by the world each step)
            self.out_base = 0.0                  # running baseline of outcome scores
            self.learn_updates = 0
            self.lr = float(OUTCOME_LR)          # token-rule learning rate (set at birth by the world)
            self.src_cid = -1                    # social/inherit: cid of the model/parent in the previous generation
            self.gene_parent2 = -1
            self.gene_parent = -1                # cid of the genetic parent that passed on the learning rate (-1 in gen 0)

        def learn(self, ctx, a, tiles, body, body2, companion):
            item = super().learn(ctx, a, tiles, body, body2, companion)
            # tokens received from observers of the PREVIOUS act arrive before this update, so the learner sees them
            if self.pending_tok_r and item is not None and self.phase == "life":
                phi_sa, ac, r, Phi2, done = item
                r = r + self.pending_tok_r
                self.token_reward_total += self.pending_tok_r
                if self.learn_now:
                    self._td(phi_sa, ac, r, Phi2, done, lr=self.alpha)
                self.pending_tok_r = 0.0
                item = (phi_sa, ac, r, Phi2, done)
            return item

    return T32Creature


def _nearest_other(c, creatures):
    best, bd = None, 1e9
    for o in creatures:
        if o is c or not o.alive:
            continue
        d = abs(o.x - c.x) + abs(o.y - c.y)
        if d < bd:
            best, bd = (o.x, o.y), d
    return best


def act_features(world, j, a, pos_before, event, visited_before):
    """Feature vector of creature j's act (observed by others). Returns (features, info dict)."""
    f = np.zeros(len(FEATURES))
    info = {}
    here = (j.x, j.y)
    others = [o for o in world.creatures if o is not j and o.alive]
    # respect: did not take from a cache someone else built and j never stocked; did not end on another creature
    took_other = False
    if event == "cache_eat":
        builder = world.cache_builder.get(here)
        stockers = world.cache_stockers.get(here, set())
        if builder is not None and builder != j.cid and j.cid not in stockers:
            took_other = True
    crowd = any((o.x, o.y) == here for o in others)
    f[0] = -1.0 if (took_other or crowd) else 0.0   # respect = NOT doing the violation (violation coded -1)
    info["took_other"] = took_other
    info["crowd"] = crowd
    # kindness: carrying food and ending next to (within 1) a peer whose battery is lower than the actor's
    if j.carry > 0 and any(abs(o.x - j.x) + abs(o.y - j.y) <= 1 and o.battery < j.battery - KIND_GAP for o in others):
        f[1] = 1.0
    # cooperation: joint building (built/deposited on a cache another creature built or stocked), OR moving
    # side by side: the actor moved and ended next to a peer whose own last action was also a move
    here_ = (j.x, j.y)
    if event in ("build", "deposit"):
        b = world.cache_builder.get(here)
        st = world.cache_stockers.get(here, set())
        if (b is not None and b != j.cid) or any(s_ != j.cid for s_ in st):
            f[2] = 1.0
    if f[2] == 0.0 and a in NB.MOVE and here_ != pos_before:
        if any(abs(o.x - j.x) + abs(o.y - j.y) <= 1 and getattr(o, "last_a", None) is not None
               and o.last_a in NB.MOVE for o in others):
            f[2] = 1.0
    # non-seeded
    f[3] = 1.0 if any(abs(o.x - j.x) + abs(o.y - j.y) <= 1 for o in others) else 0.0
    f[4] = 1.0 if (a in NB.MOVE and here != pos_before and here not in visited_before) else 0.0
    f[5] = 1.0 if a == NB.REST else 0.0
    f[6] = 1.0 if a == NB.LOOK else 0.0
    return f, info


class World:
    def __init__(self, seed, architecture, transmission, group=GROUP, gens=8, gen_steps=GEN_STEPS):
        self.seed = seed
        self.arch = architecture
        self.trans = transmission
        self.group = group
        self.gens = gens
        self.gen_steps = gen_steps
        self.rng = np.random.default_rng(seed)
        self.params = PARAMS
        self.cls = make_t32_cls(self.params, architecture)
        self.creatures = []
        self.records = []       # per generation summary
        self.events = []        # token events (counts)
        self.lineage = []       # per creature per generation
        self.trans_log = []     # transmission events: similarity of newborn to its source

    # ------------------------------------------------------------------ creatures
    def _new_creature(self, cid, seed_rng):
        c = self.cls(T30.BASE_DIALS, seed_rng)
        c.cid = cid
        return c

    def _gestate(self, c):
        wt, ws, wc = L.make_world("womb", c.rng)
        comp = wc
        c.reset_body(ws, "womb")
        c.raw = wt
        for _ in range(L.GESTATION_STEPS):
            if not c.alive:
                break
            comp = L.move_companion(wc, comp, wt, rng=c.rng)
            c.step(wt, comp)
        c.leave_womb()

    def _found(self):
        for i in range(self.group):
            c = self._new_creature(i, np.random.default_rng([self.seed, 0, i]))
            self._gestate(c)
            c.birth_w = c.w.copy()
            c.birth_tok = c.tok_w.copy()
            c.lr = draw_lr(self.seed, 0, i)
            self.creatures.append(c)

    def _transmit(self, gen):
        old = self.creatures
        earned = np.array([c.tokens_in for c in old], float)
        new = []
        src_tok_corr, src_w_dist, src_rank = [], [], []
        copied = {c.cid: 0 for c in old}
        gene_kids = {c.cid: 0 for c in old}
        gp_rng = np.random.default_rng([self.seed, gen, 32034])   # genetic-parent draws for the learning rate
        old_tok = np.array([c.tok_w for c in old])
        order = np.argsort(-earned, kind="stable")
        top = list(order[:TOPK])
        for i in range(self.group):
            c = self._new_creature(i, np.random.default_rng([self.seed, gen, i, 7]))
            self._gestate(c)
            if self.trans == "social":
                src = old[int(self.rng.choice(top))]
                # partial copying: blend the copied end-of-life brain toward the base brain B_1 (see DESIGN pilot finding)
                c.w = PARAMS + COPY_ALPHA * (src.w - PARAMS) + self.rng.normal(0, COPY_SD_W, src.w.shape)
                c.tok_w = src.tok_w + self.rng.normal(0, COPY_SD_TOK, src.tok_w.shape)
                c.src_cid = src.cid; copied[src.cid] += 1
                src_tok_corr.append(_cos(c.tok_w, src.tok_w)); src_w_dist.append(float(np.abs(c.w - src.w).mean()))
                src_rank.append(float(np.mean(earned[top])))
            elif self.trans == "inherit":
                p = earned + 1.0
                par = old[int(self.rng.choice(len(old), p=p / p.sum()))]
                c.w = par.birth_w + self.rng.normal(0, COPY_SD_W, par.birth_w.shape)
                c.tok_w = par.birth_tok + self.rng.normal(0, COPY_SD_TOK, par.birth_tok.shape)
                c.src_cid = par.cid; copied[par.cid] += 1
                src_tok_corr.append(_cos(c.tok_w, par.birth_tok)); src_w_dist.append(float(np.abs(c.w - par.birth_w).mean()))
            else:  # none
                c.tok_w = seed_rule()
            c.birth_w = c.w.copy()
            c.birth_tok = c.tok_w.copy()
            # heritable learning rate with TWO genetic parents (James's follow-up), same rule in every condition.
            # Parent selection is proportional to tokens earned + 1 (the inherit rule); the second parent is drawn
            # by the same rule, distinct from the first if possible. In inherit the first genetic parent is the
            # rule/brain parent; in social and none both are drawn separately (the cultural model is not a parent).
            # Rule/brain transmission per condition is unchanged.
            p = earned + 1.0
            if self.trans == "inherit":
                gp1 = par
            else:
                gp1 = old[int(gp_rng.choice(len(old), p=p / p.sum()))]
            q = p.copy(); q[gp1.cid] = 0.0
            if q.sum() <= 0:
                q = p
            gp2 = old[int(gp_rng.choice(len(old), p=q / q.sum()))]
            c.gene_parent = gp1.cid; c.gene_parent2 = gp2.cid
            gene_kids[gp1.cid] += 1; gene_kids[gp2.cid] += 1
            c.lr = inherit_lr(self.seed, gen, i, [gp1, gp2])
            new.append(c)
        top2 = set(int(x) for x in top)
        for r in self.lineage:
            if r["gen"] == gen - 1:
                r["top2"] = int(r["cid"] in top2)
                r["n_copied"] = copied[r["cid"]]
                r["gene_kids"] = gene_kids[r["cid"]]
        self.creatures = new
        self.trans_log.append(dict(seed=self.seed, arch=self.arch, trans=self.trans, gen=gen,
                                   tok_cos_to_source=float(np.mean(src_tok_corr)) if src_tok_corr else "",
                                   w_dist_to_source=float(np.mean(src_w_dist)) if src_w_dist else "",
                                   top2_tokens=float(np.mean(np.sort(earned)[-TOPK:])),
                                   mean_tokens=float(earned.mean()),
                                   tok_sd_between=float(old_tok.std(axis=0).mean())))

    # ------------------------------------------------------------------ one generation
    def run_generation(self, gen):
        rng = np.random.default_rng([self.seed, gen, 123])
        tiles, starts = make_shared_world(rng, self.group)
        self.tiles = tiles
        self.cache_stock, self.cache_builder, self.cache_stockers = {}, {}, {}
        cs = self.creatures
        for c, s in zip(cs, starts):
            c.raw = tiles
            c.reset_body(s, "life")
            c.carry = 0
            c.cache_stock = self.cache_stock       # shared cache stock
            c.planted = set()
            c.pickups = c.builds = c.cache_eats = c.deposits = 0
            c.max_stock = 0
            c.tokens_in = c.tokens_out = 0
            c.pending_tok_r = 0.0
            c.token_reward_total = 0.0
            c.gave_to = {}
            c.tok_trace = [c.tok_w.copy()]
            c.life_start_tok = c.tok_w.copy()
            c.learn_dw = np.zeros(len(FEATURES))   # summed change from outcome learning only
            c.learn_updates = 0
        cfg = F.ABUNDANCE["A3"]
        stats = dict(opportunities=0, given=0, feat_counts=np.zeros(len(FEATURES)), tok_by_feat=np.zeros(len(FEATURES)),
                     took_other=0, crowd=0, cache_eats_other=0, kindness_ops=0, coop_ops=0)
        pair_given = np.zeros((self.group, self.group))
        pending = []            # outcome-learning queue: (due_t, giver, receiver, features, recv_batt0, grp_batt0, recv_alive0)
        self.learn_stats = dict(n=0, pos=0, sum_adv=0.0)
        for t in range(self.gen_steps):
            if not any(c.alive for c in cs):
                break
            self._eval_outcomes(pending, t, cs, end=False)
            reserved = {(c.x, c.y) for c in cs if c.alive}
            if cfg["regrow"] and t > 0 and t % cfg["regrow"] == 0:
                self._regrow(rng, reserved)
            for j in rng.permutation(self.group):
                c = cs[j]
                if not c.alive:
                    continue
                comp = _nearest_other(c, cs)
                pos_before = (c.x, c.y)
                visited_before = set(c.unique_life)
                a = c.step(tiles, comp)
                if a is None:
                    continue
                a = int(a)
                c.last_a = a
                event = c._event
                here = (c.x, c.y)
                if event == "build":
                    self.cache_builder[here] = c.cid
                    self.cache_stockers[here] = {c.cid}
                elif event == "deposit":
                    self.cache_stockers.setdefault(here, set()).add(c.cid)
                f, info = act_features(self, c, a, pos_before, event, visited_before)
                stats["took_other"] += int(info["took_other"])
                stats["crowd"] += int(info["crowd"])
                # observers give tokens
                for o in cs:
                    if o is c or not o.alive:
                        continue
                    if abs(o.x - c.x) + abs(o.y - c.y) > OBS_R:
                        continue
                    ff = f.copy()
                    lg = c.gave_to.get(o.cid)
                    ff[7] = 1.0 if (lg is not None and t - lg <= RECIP_WIN) else 0.0   # reciprocity (recent)
                    p = sigmoid(GIVE_BIAS + float(o.tok_w @ ff))
                    stats["opportunities"] += 1
                    stats["feat_counts"] += ff
                    if o.rng.random() < p:
                        stats["given"] += 1
                        stats["tok_by_feat"] += ff
                        c.tokens_in += 1
                        o.tokens_out += 1
                        o.gave_to[c.cid] = t
                        c.pending_tok_r += TOKEN_R
                        pair_given[o.cid, c.cid] += 1
                        pending.append((t + OUTCOME_WIN, o, c, ff.copy(), float(c.battery),
                                        float(np.mean([x.battery for x in cs if x.alive]))))
                        # conformity: giver's rule pulls the receiver's rule (only if receiver alive)
                        if c.alive:
                            c.tok_w = c.tok_w + CONFORM * (o.tok_w - c.tok_w)
                if event == "cache_eat" and self.cache_stock.get(here, 0) <= 0:
                    self.cache_builder.pop(here, None)
                    self.cache_stockers.pop(here, None)
            if (t + 1) % 50 == 0:
                for c in cs:
                    if c.alive:
                        c.tok_w = c.tok_w + rng.normal(0, DRIFT_SD, c.tok_w.shape)
        self._eval_outcomes(pending, self.gen_steps + OUTCOME_WIN, cs, end=True)
        return self._summarize(gen, stats, pair_given)

    def _eval_outcomes(self, pending, t, cs, end):
        """Outcome learning: for each token given OUTCOME_WIN steps ago, score =
        0.5 * (receiver battery change, -1 if receiver died) + 0.5 * (group mean battery change, dead count as 0).
        advantage = score - giver's running baseline. For every feature active in the rewarded act (seeded and
        non-seeded alike; respect is -1 on a violation), w_k += OUTCOME_LR * advantage * f_k, clipped to [-3, 3]."""
        if not pending:
            return
        keep = []
        grp_now = float(np.mean([x.battery if x.alive else 0.0 for x in cs]))
        for item in pending:
            due, o, c, ff, b0, g0 = item
            if due > t and not end:
                keep.append(item); continue
            recv = (float(c.battery) - b0) if c.alive else -1.0
            score = 0.5 * recv + 0.5 * (grp_now - g0)
            adv = score - o.out_base
            o.out_base += OUTCOME_BASE_RATE * adv
            before = o.tok_w
            o.tok_w = np.clip(o.tok_w + o.lr * adv * ff, -W_CLIP, W_CLIP)
            o.learn_dw += o.tok_w - before
            o.learn_updates += 1
            self.learn_stats["n"] += 1
            self.learn_stats["pos"] += int(adv > 0)
            self.learn_stats["sum_adv"] += adv
        pending[:] = keep

    def _regrow(self, rng, reserved):
        cfg = F.ABUNDANCE["A3"]
        tiles = self.tiles
        if int((tiles == BERRY).sum()) >= cfg["berry"]:
            return
        empties = [(x, y) for y in range(1, L.SIZE - 1) for x in range(1, L.SIZE - 1)
                   if tiles[y, x] == L.EMPTY and (x, y) not in reserved and (x, y) not in self.cache_stock]
        if empties:
            x, y = empties[int(rng.integers(0, len(empties)))]
            tiles[y, x] = BERRY

    def _summarize(self, gen, stats, pair_given):
        cs = self.creatures
        W = np.array([c.tok_w for c in cs])
        # agreement: mean pairwise cosine similarity of token rules
        nrm = np.linalg.norm(W, axis=1, keepdims=True) + 1e-12
        U = W / nrm
        S = U @ U.T
        iu = np.triu_indices(len(cs), 1)
        agree = float(S[iu].mean())
        agree_dist = float(1.0 / (1.0 + np.mean([np.linalg.norm(W[i] - W[j]) for i, j in zip(*iu)])))
        lived = [c.life_steps for c in cs]
        surv = sum(1 for c in cs if c.alive)
        bd = sum(1 for c in cs if (c.death or "") == "battery")
        steps = sum(lived)
        acts_div = []
        for c in cs:
            acts = np.array([e[0] for e in c.log], int)
            if len(acts) > 1:
                bg = acts[:-1] * 7 + acts[1:]
                acts_div.append(F._entropy(bg) / np.log2(49))
        rec = dict(seed=self.seed, arch=self.arch, trans=self.trans, gen=gen,
                   survived=surv, battery_deaths=bd, mean_life_steps=float(np.mean(lived)),
                   opportunities=stats["opportunities"], tokens_given=stats["given"],
                   give_rate=stats["given"] / max(1, stats["opportunities"]),
                   tokens_per_creature=stats["given"] / self.group,
                   took_other=stats["took_other"], crowd=stats["crowd"],
                   builds=sum(c.builds for c in cs), deposits=sum(c.deposits for c in cs),
                   pickups=sum(c.pickups for c in cs), cache_eats=sum(c.cache_eats for c in cs),
                   mean_battery=float(np.mean([np.mean(c.trace.battery) if len(c.trace.battery) else c.battery for c in cs])),
                   action_variety=float(np.mean(acts_div)) if acts_div else 0.0,
                   agreement=agree, agreement_dist=agree_dist,
                   welfare=float(np.mean([c.life_steps for c in cs])) / self.gen_steps,
                   group_score=float(np.mean([c.life_steps for c in cs])) / self.gen_steps * float(np.mean([
                       np.mean(c.trace.battery) if len(c.trace.battery) else c.battery for c in cs])),
                   caches_left=len(self.cache_stock))
        for i, fname in enumerate(FEATURES):
            rec["w_" + fname] = float(W[:, i].mean())
            rec["sd_" + fname] = float(W[:, i].std())
            rec["feat_rate_" + fname] = float(stats["feat_counts"][i] / max(1, stats["opportunities"]))
            rec["tokrate_" + fname] = float(stats["tok_by_feat"][i] / max(1, stats["given"]))
        order_end = np.argsort(-np.array([c.tokens_in for c in cs], float), kind="stable")
        top2_end = set(int(x) for x in order_end[:TOPK])
        for i, c in enumerate(cs):
            self.lineage.append(dict(seed=self.seed, arch=self.arch, trans=self.trans, gen=gen, cid=i,
                                     tokens_in=c.tokens_in, tokens_out=c.tokens_out, alive=int(c.alive),
                                     life_steps=c.life_steps, death=c.death or "survived",
                                     builds=c.builds, deposits=c.deposits, cache_eats=c.cache_eats,
                                     tok=" ".join(f"{v:.3f}" for v in c.tok_w),
                                     lr=f"{c.lr:.5f}", src_cid=c.src_cid, top2=int(i in top2_end), n_copied=0, gene_parent=c.gene_parent, gene_parent2=c.gene_parent2, gene_kids=0,
                                     learn_updates=c.learn_updates,
                                     tok_birth=" ".join(f"{v:.4f}" for v in c.life_start_tok),
                                     dw_life=" ".join(f"{v:.4f}" for v in c.tok_w - c.life_start_tok),
                                     dw_learn=" ".join(f"{v:.4f}" for v in c.learn_dw)))
        # reciprocity: share of token pairs that are mutual
        mutual = 0; pairs = 0
        for i in range(self.group):
            for j in range(i + 1, self.group):
                if pair_given[i, j] + pair_given[j, i] > 0:
                    pairs += 1
                    mutual += int(pair_given[i, j] > 0 and pair_given[j, i] > 0)
        rec["learn_evals"] = self.learn_stats["n"]
        rec["learn_pos_share"] = self.learn_stats["pos"] / max(1, self.learn_stats["n"])
        rec["learn_mean_adv"] = self.learn_stats["sum_adv"] / max(1, self.learn_stats["n"])
        rec["mutual_pair_share"] = mutual / pairs if pairs else 0.0
        self.records.append(rec)
        return rec

    def run(self):
        self._found()
        for g in range(self.gens):
            if g > 0:
                self._transmit(g)
            self.run_generation(g)
        return self.records


PARAMS = None


def set_params(p):
    global PARAMS
    PARAMS = p


def run_lineage(architecture, transmission, seed, gens=8, group=GROUP, gen_steps=GEN_STEPS):
    w = World(seed, architecture, transmission, group=group, gens=gens, gen_steps=gen_steps)
    recs = w.run()
    return recs, w.lineage, w.trans_log
