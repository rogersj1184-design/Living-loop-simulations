"""Living Loop Test 37 Pilot - PILOT / EXPLORATORY.
Predictive Foresight / Internal Low-Energy Warning ("Stomach Growl")
on the exact locked Test 36 Multi-Village Central Bounty World.

Strict "no sparking anything" design:
- Exact Test 36 world physics, geography, food layout, neutral heritable village tags,
  and 1-step Pillar 5 v2 baseline (T36World imported verbatim, zero world drift).
- ZERO scripted food coordinates, ZERO oracle maps, ZERO hardcoded navigation rules.
- Internal low-energy warning ("stomach growl") computed strictly from each creature's
  own bodily battery level and recent battery drain rate (EWMA -> estimated time-to-empty).
- Multi-step episodic self-lookahead simulates H_ROLL=3 episodic hops (30 steps) strictly
  through the creature's own recorded lived (start_pos -> end_pos, energy_outcome) episodes.
- Matched-compute placebo arm (p5_foresight_placebo) runs the identical 1-step Pillar 5
  baseline, identical internal warning trigger, and identical H_ROLL=3 rollout loop,
  but reads online Fisher-Yates shuffled episode endpoints and energy outcomes.
"""
import numpy as np
import living_loop_t17 as L
import t33_base as B
from t33_base import FOOD, SIZE
import t34_world as T
import t36_world as P36
from t36_world import (
    BUF_CAP, WINDOW, BIAS_CLIP, DIRS, pad_b1_params,
)

# ---------------- Test 37 Foresight / Internal Warning constants ----------------
DRAIN_INIT = 0.020          # initial battery drain EMA (matches move_drain)
DRAIN_EMA_ALPHA = 0.15      # EWMA smoothing factor for internal drain sensor
DRAIN_FLOOR = 0.005         # floor for TTE division

WARN_BAT_MAX = 0.60         # never trigger warning above 60% battery
WARN_BAT_MIN = 0.35         # always trigger warning at or below 35% battery
WARN_TTE = 22.0             # trigger warning when estimated steps-to-empty <= 22

H_ROLL = 3                  # multi-step episodic lookahead horizon (3 x WINDOW=10 = 30 steps)
GAMMA_ROLL = 0.85           # temporal discount per episodic hop
K_ROLL = 5                  # top-K nearest episodes queried per hop
ROLL_MAX_DIST = 0.18        # max normalized spatial match radius (0.18 * 50 = 9 tiles)
ROLL_MIN_MATCH = 2          # minimum matched episodes in hop 1 to score an action
FORESIGHT_GAIN = 0.90       # action-bias gain scaled by internal urgency
FORESIGHT_CLIP = 1.50       # clip magnitude for foresight action bias

ARMS = {
    "p5_on":                dict(raiders=False, curiosity=True, memory="on", foresight="off"),
    "p5_foresight_placebo": dict(raiders=False, curiosity=True, memory="on", foresight="placebo"),
    "p5_foresight":         dict(raiders=False, curiosity=True, memory="on", foresight="on"),
}
P36.ARMS.update(ARMS)
T.ARMS.update(ARMS)


class T37World(P36.T36World):
    def __init__(self, seed, arm, gens=6):
        super().__init__(seed, arm, gens=gens)
        self.foresight_mode = ARMS[arm]["foresight"]

    def _mem_init(self, c):
        super()._mem_init(c)
        c.prev_bat = float(c.battery)
        c.bat_drain_ema = DRAIN_INIT
        c.warn_steps = 0
        c.foresight_rollouts = 0
        c.foresight_bias_steps = 0
        c.foresight_changed = 0
        # Episodic transition buffers for multi-step self-lookahead (aligned with c.ep_n)
        c.fe_pos0 = np.zeros((BUF_CAP, 2), dtype=np.float32)
        c.fe_pos1 = np.zeros((BUF_CAP, 2), dtype=np.float32)
        c.fe_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.fe_sal = np.zeros(BUF_CAP, dtype=np.float32)
        c.fe_plac_pos1 = np.zeros((BUF_CAP, 2), dtype=np.float32)
        c.fe_plac_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.fe_plac_sal = np.zeros(BUF_CAP, dtype=np.float32)
        # Dedicated RNG for foresight placebo shuffling so p5_on RNG streams are untouched
        c.f5rng = np.random.default_rng([self.seed, int(getattr(c, "cid", 0)) + 37, 3737])

    def _close_episodes(self, c, t, s_now=None, dying=False):
        if not c.ep_open:
            return
        n0 = c.ep_n
        closing = [e for e in c.ep_open if (t - e["t"] >= WINDOW or dying)]
        super()._close_episodes(c, t, s_now=s_now, dying=dying)
        n1 = c.ep_n
        if n1 <= n0:
            return
        end_x = c.x / float(SIZE)
        end_y = c.y / float(SIZE)
        dead = not c.alive
        died_bat = dead and (getattr(c, "death_cause", "") == "battery" or c.battery <= 0.0)
        for idx, e in zip(range(n0, n1), closing):
            dbat = float(c.battery) - e["bat"]
            ate = c.food_eaten_t36 > e["eaten0"]
            e_out = 2.0 * dbat + (0.5 if ate else 0.0) - (1.5 if died_bat else 0.0)
            if died_bat:
                e_sal = 4.0
            elif dbat >= 0.15 or ate or e["bat"] < 0.25:
                e_sal = 2.5
            else:
                e_sal = 1.0
            c.fe_pos0[idx, 0] = e["f"][17]
            c.fe_pos0[idx, 1] = e["f"][18]
            c.fe_pos1[idx, 0] = end_x
            c.fe_pos1[idx, 1] = end_y
            c.fe_out[idx] = e_out
            c.fe_sal[idx] = e_sal
            c.fe_plac_pos1[idx, 0] = end_x
            c.fe_plac_pos1[idx, 1] = end_y
            c.fe_plac_out[idx] = e_out
            c.fe_plac_sal[idx] = e_sal
            if self.foresight_mode == "placebo" and idx > 0:
                j = int(c.f5rng.integers(0, idx + 1))
                if j != idx:
                    tmp_p = c.fe_plac_pos1[idx].copy()
                    c.fe_plac_pos1[idx] = c.fe_plac_pos1[j]
                    c.fe_plac_pos1[j] = tmp_p
                    c.fe_plac_out[idx], c.fe_plac_out[j] = c.fe_plac_out[j], c.fe_plac_out[idx]
                    c.fe_plac_sal[idx], c.fe_plac_sal[j] = c.fe_plac_sal[j], c.fe_plac_sal[idx]

    def _internal_warning(self, c):
        """Internal bodily low-energy warning ("stomach growl / 2-minute warning")."""
        bat = float(c.battery)
        drain = max(0.0, c.prev_bat - bat)
        c.bat_drain_ema = (1.0 - DRAIN_EMA_ALPHA) * c.bat_drain_ema + DRAIN_EMA_ALPHA * drain
        c.prev_bat = bat
        tte = bat / max(c.bat_drain_ema, DRAIN_FLOOR)
        warn_on = (bat <= WARN_BAT_MAX) and ((tte <= WARN_TTE) or (bat <= WARN_BAT_MIN))
        if not warn_on:
            return False, 0.0
        u_tte = (WARN_TTE - tte) / WARN_TTE if tte < WARN_TTE else 0.0
        u_bat = (WARN_BAT_MIN - bat) / WARN_BAT_MIN if bat < WARN_BAT_MIN else 0.0
        urgency = float(np.clip(max(u_tte, u_bat), 0.15, 1.0))
        return True, urgency

    def _foresight_bias(self, c, urgency):
        """Multi-step episodic self-lookahead over the creature's own lived episodes."""
        n = c.ep_n
        if n < ROLL_MIN_MATCH:
            return None
        cand_pos = np.empty((5, 2), dtype=np.float32)
        cx, cy = c.x, c.y
        inv_s = 1.0 / float(SIZE)
        for a in range(4):
            nx, ny = cx + DIRS[a][0], cy + DIRS[a][1]
            if self.in_bounds_in((nx, ny)):
                cand_pos[a, 0] = nx * inv_s
                cand_pos[a, 1] = ny * inv_s
            else:
                cand_pos[a, 0] = cx * inv_s
                cand_pos[a, 1] = cy * inv_s
        cand_pos[4, 0] = cx * inv_s
        cand_pos[4, 1] = cy * inv_s

        pos0 = c.fe_pos0[:n]
        if self.foresight_mode == "placebo":
            pos1 = c.fe_plac_pos1[:n]
            outs = c.fe_plac_out[:n]
            sals = c.fe_plac_sal[:n]
        else:
            pos1 = c.fe_pos1[:n]
            outs = c.fe_out[:n]
            sals = c.fe_sal[:n]

        vals = np.zeros(5, dtype=np.float64)
        valid = np.zeros(5, dtype=bool)
        cur_pos = cand_pos.copy()
        disc = 1.0

        for h in range(H_ROLL):
            diff = cur_pos[:, None, :] - pos0[None, :, :]
            dist = np.sqrt((diff * diff).sum(axis=2))
            for a in range(5):
                if h > 0 and not valid[a]:
                    continue
                da = dist[a]
                m_idx = np.flatnonzero(da <= ROLL_MAX_DIST)
                if h == 0:
                    if len(m_idx) < ROLL_MIN_MATCH:
                        continue
                    valid[a] = True
                elif len(m_idx) == 0:
                    continue
                if len(m_idx) > K_ROLL:
                    sub = np.argpartition(da[m_idx], K_ROLL)[:K_ROLL]
                    sel = m_idx[sub]
                else:
                    sel = m_idx
                dsel = da[sel]
                wts = sals[sel] / ((dsel + 0.02) ** 2)
                wsum = float(wts.sum())
                if wsum <= 1e-12:
                    continue
                r_h = float((wts * outs[sel]).sum() / wsum)
                vals[a] += disc * r_h
                best_k = sel[int(np.argmax(wts * (outs[sel] + 2.0)))]
                cur_pos[a] = pos1[best_k]
            disc *= GAMMA_ROLL

        if int(valid.sum()) < 2:
            return None
        v_valid = vals[valid]
        v_mean = float(v_valid.mean())
        v_scale = max(float(v_valid.std()), 0.15)
        fbias = np.zeros(7, dtype=np.float64)
        for a in range(5):
            if valid[a]:
                fbias[a] = float(np.clip(
                    FORESIGHT_GAIN * urgency * ((vals[a] - v_mean) / v_scale),
                    -FORESIGHT_CLIP, FORESIGHT_CLIP
                ))
        c.foresight_rollouts += 1
        return fbias

    def _creature_step(self, c, t, pending, stats, kids=None, raid_on=False):
        if getattr(self, "_spatial_t", -1) != t or getattr(self, "_spatial_gen", -1) != self._gen_cur:
            self._rebuild_spatial()
            self._spatial_t = t
            self._spatial_gen = self._gen_cur
        if not hasattr(c, "ep_F") or getattr(c, "_t36_gen", None) != self._gen_cur:
            self._mem_init(c)
            c._t36_gen = self._gen_cur
        c._t36_world = self
        is_kid = not getattr(c, "is_parent", False)

        # If foresight is off (p5_on baseline), track internal warning metric and delegate verbatim to T36World
        if self.foresight_mode == "off":
            if is_kid:
                warn_on, _ = self._internal_warning(c)
                if warn_on:
                    c.warn_steps += 1
            return super()._creature_step(c, t, pending, stats, kids=kids, raid_on=raid_on)

        old_p = (c.x, c.y)
        was_alive = c.alive

        s = self.other_sense(c)
        c._step_s = s
        self._close_episodes(c, t, s_now=s)
        self._step_view = None
        v_now = self.view()
        self._step_view = v_now
        food_pos = c.food_target(v_now)
        dom = 1 if ((s is not None and s["d"] <= P36.SOCIAL_RANGE) or (t - c.last_struck_t <= P36.RECENT_STRUCK)) else 0
        dx, dy = self._ref_delta(dom, c, s, food_pos)
        f = self.ctx_vec(c, s, food_pos, v_now, t)

        seq_bonus_vec = None
        replay_active = False
        if self.mem_mode != "off" and is_kid and c.ep_replay_q:
            interrupted = False
            if c._replay_dom == 0 and dom == 1:
                interrupted = True
            elif c._replay_dom == 1 and (s is None or (c.contacts_received + c.obj_hits_received) > c._replay_hits0):
                interrupted = True
            if interrupted:
                c.ep_replay_q.clear()
            else:
                e_next = c.ep_replay_q.pop(0)
                m = self.ego_to_abs_ref(dx, dy)
                cands = m.get(e_next, [])
                if cands:
                    seq_bonus_vec = np.zeros(7, dtype=np.float64)
                    sb = P36.SEQ_BONUS_SOCIAL if dom == 1 else P36.SEQ_BONUS_FORAGE
                    for a_c in cands:
                        seq_bonus_vec[a_c] = sb
                    replay_active = True

        bias, best_seq = (None, None)
        if self.mem_mode != "off" and is_kid:
            bias, best_seq = self._recall_bias(c, f, dom, dx, dy)
        if seq_bonus_vec is not None:
            bias = seq_bonus_vec if bias is None else np.clip(bias + seq_bonus_vec, -BIAS_CLIP - 1.0, BIAS_CLIP + 1.0)

        base_bias = bias.copy() if bias is not None else None
        fbias = None
        if is_kid:
            warn_on, urgency = self._internal_warning(c)
            if warn_on:
                c.warn_steps += 1
                if dom == 0 and L.tile_at(v_now, c.x, c.y) != FOOD:
                    fbias = self._foresight_bias(c, urgency)
                    if fbias is not None:
                        c.foresight_bias_steps += 1
                        bias = fbias if bias is None else np.clip(bias + fbias, -BIAS_CLIP - 1.0, BIAS_CLIP + 1.0)

        snap = dict(
            t=t, f=f, dom=dom, dx=dx, dy=dy,
            bat=float(c.battery), dmg=float(c.damage),
            eaten0=c.food_eaten_t36,
            was_vis=bool(s is not None and s["vis"]),
            d0=(s["d"] if s is not None else 99),
        ) if is_kid else None

        pre = dict(x=c.x, y=c.y, bat=float(c.battery), eats=c.eats_food + c.eats_cracked)
        chosen = {}
        orig_policy = c.policy

        def _wrapped_policy(ctx):
            if c.imit_queue:
                a_ = int(c.imit_queue.pop(0))
                chosen["a"] = a_
                return a_
            if bias is not None:
                if fbias is not None:
                    q0 = c.q(ctx["Phi"])
                    q_base = q0 if base_bias is None else (q0 + base_bias)
                    if c.repair_on(ctx["body"]):
                        q_base = q_base.copy(); q_base[B.NB.REST] += 0.5
                    a_base = int(np.flatnonzero(q_base >= q_base.max() - 1e-12)[0])
                    a_ = self._policy_with_bias(c, ctx, bias, chosen)
                    c.foresight_changed += int(a_ != a_base)
                else:
                    a_ = self._policy_with_bias(c, ctx, bias, chosen)
            else:
                a_ = int(orig_policy(ctx))
            chosen["a"] = a_
            return a_

        c.policy = _wrapped_policy
        try:
            T.T34World._creature_step(self, c, t, pending, stats, kids, raid_on=False)
        finally:
            del c.policy
            self._step_view = None
            c._step_s = None
            self._spatial_update(c, old_p, was_alive)

        a = chosen.get("a", c.acts[-1] if c.acts else None)
        if not is_kid:
            return

        c.bat_sum += float(c.battery)
        c.bat_steps += 1

        z, vid = P36.zone_of(c.x, c.y)
        dc = float(np.hypot(c.x - P36.CENTER[0], c.y - P36.CENTER[1]))
        if dc < c.min_dist_to_center:
            c.min_dist_to_center = dc
        if z == "bounty":
            c.bounty_steps += 1
            if not c.visited_bounty:
                c.visited_bounty = 1
                c.first_bounty_t = t
        elif z == "village":
            if vid == c.birth_village:
                c.home_steps += 1
            else:
                c.other_village_steps += 1
                c.visited_other_village = 1
        else:
            c.wild_steps += 1

        ate_now = (c.eats_food + c.eats_cracked) > pre["eats"]
        if ate_now:
            c.food_eaten_t36 += 1
            if z == "bounty":
                c.bounty_food_eaten += 1
            elif z == "village":
                if vid == c.birth_village:
                    c.home_food_eaten += 1
                else:
                    c.other_village_food_eaten += 1
            else:
                c.wild_food_eaten += 1

        if replay_active and seq_bonus_vec is not None and a is not None and seq_bonus_vec[a] > 0:
            c.ep_seq_replays += 1
            if dom == 1:
                c.ep_seq_replays_social += 1
            else:
                c.ep_seq_replays_forage += 1

        if s is not None:
            c.nn_dist_sum += s["d"]
            c.nn_steps += 1
            if s["d"] <= 1:
                c.adj_steps += 1
            if s["d"] <= 2:
                c.close_steps += 1
            if s["d"] <= P36.CREATURE_SIGHT:
                c.sight_steps += 1
            if s["vis"]:
                if s["same_village"]:
                    c.sight_villager_steps += 1
                else:
                    c.sight_outsider_steps += 1
                if a in L.MOVE_ACTS:
                    d0 = abs(s["x"] - pre["x"]) + abs(s["y"] - pre["y"])
                    d1 = abs(s["x"] - c.x) + abs(s["y"] - c.y)
                    c.other_moves += 1
                    is_away = d1 > d0
                    is_toward = d1 < d0
                    if is_away:
                        c.other_away += 1
                    elif is_toward:
                        c.other_toward += 1
                    if s["same_village"]:
                        c.moves_vis_villager += 1
                        if is_away: c.away_vis_villager += 1
                        elif is_toward: c.toward_vis_villager += 1
                    else:
                        c.moves_vis_outsider += 1
                        if is_away: c.away_vis_outsider += 1
                        elif is_toward: c.toward_vis_outsider += 1
                    if s["tag_diff"] >= P36.TAG_OUTSIDER_THRESH:
                        c.moves_vis_hightag += 1
                        if is_away: c.away_vis_hightag += 1
                    else:
                        c.moves_vis_lowtag += 1
                        if is_away: c.away_vis_lowtag += 1

        if a is not None:
            for oe in c.ep_open:
                if len(oe["seq"]) < P36.SEQ_LEN:
                    oe["seq"].append(self.ego_action_ref(a, oe["dx"], oe["dy"]))
            if snap is not None:
                ego_a = self.ego_action_ref(a, snap["dx"], snap["dy"])
                snap["ego"] = ego_a
                snap["seq"] = [ego_a]
                c.ep_open.append(snap)
                if self.mem_mode != "off" and not replay_active and best_seq is not None and not c.ep_replay_q:
                    if ego_a == best_seq[0] and best_seq[1]:
                        c.ep_replay_q = list(best_seq[1])
                        c._replay_dom = dom
                        c._replay_hits0 = c.contacts_received + c.obj_hits_received

        if not c.alive:
            self._close_episodes(c, t, s_now=s, dying=True)

    def _summarize34(self, gen, stats):
        rec = super()._summarize34(gen, stats)
        n = len(self.everyone)
        rows = self.lineage[-n:]
        for row, c in zip(rows, self.everyone):
            row["warn_steps"] = c.warn_steps
            row["foresight_rollouts"] = c.foresight_rollouts
            row["foresight_bias_steps"] = c.foresight_bias_steps
            row["foresight_changed"] = c.foresight_changed
        rec["warn_steps_mean"] = round(float(np.mean([c.warn_steps for c in self.everyone])), 2)
        rec["foresight_rollouts_mean"] = round(float(np.mean([c.foresight_rollouts for c in self.everyone])), 2)
        rec["foresight_changed_mean"] = round(float(np.mean([c.foresight_changed for c in self.everyone])), 2)
        return rec
