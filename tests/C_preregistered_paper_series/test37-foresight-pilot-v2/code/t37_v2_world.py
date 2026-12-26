"""Living Loop Test 37 Pilot v2 - PILOT / EXPLORATORY.
Global Self-Recall Homing on Internal Low-Energy Warning ("Stomach Growl")
on the exact locked Test 36 Multi-Village Central Bounty World.

Strict "no sparking anything" design:
- Exact Test 36 world physics, geography, food layout, neutral heritable village tags,
  and 1-step Pillar 5 v2 baseline (T36World imported verbatim, zero world drift).
- ZERO scripted food coordinates, ZERO oracle maps, ZERO hardcoded navigation rules.
- Internal low-energy warning ("stomach growl") computed strictly from each creature's
  own bodily battery level and recent battery drain EWMA (estimated time-to-empty).
- When warning fires in calm foraging (dom == 0) with no visible food in sight, the
  creature scans its ENTIRE own lived episodic buffer for its best positive-energy
  lived foraging episode (scored strictly from its own recorded energy outcome,
  salience, and distance) and sustains a homing bias toward that self-experienced
  coordinate until it eats / recovers, danger interrupts (dom == 1), it arrives
  without finding food (marking that spot stale for the current warning bout), or
  HOME_MAX_STEPS elapses.
- Matched-compute placebo (p5_foresight_placebo) runs the identical 1-step Pillar 5
  baseline, identical internal warning, identical global buffer scan, and identical
  sustained homing + staleness-clear loop, but reads online Fisher-Yates shuffled
  episode endpoints and energy outcomes.
"""
import math
import numpy as np
import living_loop_t17 as L
import t33_base as B
from t33_base import FOOD, SIZE
import t34_world as T
import t36_world as P36
from t36_world import (
    BUF_CAP, WINDOW, BIAS_CLIP, DIRS, pad_b1_params,
)

# ---------------- Test 37 Pilot v2 Foresight / Internal Warning constants ----------------
DRAIN_INIT = 0.020          # initial battery drain EMA (matches move_drain)
DRAIN_EMA_ALPHA = 0.15      # EWMA smoothing factor for internal drain sensor
DRAIN_FLOOR = 0.005         # floor for TTE division

WARN_BAT_MAX = 0.60         # never trigger warning above 60% battery
WARN_BAT_MIN = 0.35         # always trigger warning at or below 35% battery
WARN_TTE = 22.0             # trigger warning when estimated steps-to-empty <= 22
URGENCY_FLOOR = 0.35        # minimum urgency once warning triggers

MIN_EP_OUT = 0.25           # minimum positive energy outcome to qualify as a homing target
DIST_DECAY = 0.12           # normalized spatial decay (0.12 * 50 = 6 tiles)
ARRIVE_RADIUS = 1.5         # tiles: arrival radius for staleness check
STALE_CLUSTER_R = 2.5       # tiles: mark nearby episodes at a depleted spot stale for current bout
HOME_MAX_STEPS = 25         # max consecutive homing steps on one target before marking stale
HOME_GAIN = 1.60            # directional homing bias gain (scaled by urgency)
HOME_CLIP = 1.80            # clip magnitude for homing action bias

ARMS = {
    "p5_on":                dict(raiders=False, curiosity=True, memory="on", foresight="off"),
    "p5_foresight_placebo": dict(raiders=False, curiosity=True, memory="on", foresight="placebo"),
    "p5_foresight":         dict(raiders=False, curiosity=True, memory="on", foresight="on"),
}
P36.ARMS.update(ARMS)
T.ARMS.update(ARMS)


class T37V2World(P36.T36World):
    def __init__(self, seed, arm, gens=6):
        super().__init__(seed, arm, gens=gens)
        self.foresight_mode = ARMS[arm]["foresight"]

    def _mem_init(self, c):
        super()._mem_init(c)
        c.prev_bat = float(c.battery)
        c.bat_drain_ema = DRAIN_INIT
        c.last_eat_pos = None
        c.warn_steps = 0
        c.homing_scans = 0
        c.homing_steps = 0
        c.homing_changed = 0
        c.homing_stale_clears = 0
        c.home_goal = None          # (ep_idx, gx_tile, gy_tile, steps_on_goal)
        c.home_stale = set()
        # Global episodic foraging buffers (aligned with c.ep_n)
        c.fe_pos1 = np.zeros((BUF_CAP, 2), dtype=np.float32)
        c.fe_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.fe_sal = np.zeros(BUF_CAP, dtype=np.float32)
        c.fe_plac_pos1 = np.zeros((BUF_CAP, 2), dtype=np.float32)
        c.fe_plac_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.fe_plac_sal = np.zeros(BUF_CAP, dtype=np.float32)
        # Dedicated RNG for foresight placebo shuffling so p5_on RNG streams are untouched
        c.f5rng = np.random.default_rng([self.seed, int(getattr(c, "cid", 0)) + 37, 37201])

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
            # Record where the creature actually experienced the energy gain if it ate during this episode
            if ate and e.get("eat_pos") is not None:
                px, py = e["eat_pos"]
            else:
                px, py = end_x, end_y
            c.fe_pos1[idx, 0] = px
            c.fe_pos1[idx, 1] = py
            c.fe_out[idx] = e_out
            c.fe_sal[idx] = e_sal
            c.fe_plac_pos1[idx, 0] = px
            c.fe_plac_pos1[idx, 1] = py
            c.fe_plac_out[idx] = e_out
            c.fe_plac_sal[idx] = e_sal
            if self.foresight_mode == "placebo" and idx > 0:
                j = int(c.f5rng.integers(0, idx + 1))
                if j != idx:
                    # Keep visited coordinates in place; shuffle outcomes & saliences across episodes
                    # so placebo homes toward real visited coordinates with scrambled payoff links.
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
        urgency = float(np.clip(max(u_tte, u_bat), URGENCY_FLOOR, 1.0))
        return True, urgency

    def _mark_goal_stale(self, c, gx, gy, pos1, n):
        """Mark the reached/timed-out goal and clustered episodes within STALE_CLUSTER_R stale for this warning bout."""
        inv_s = 1.0 / float(SIZE)
        r_norm2 = (STALE_CLUSTER_R * inv_s) ** 2
        dx = pos1[:n, 0] - gx * inv_s
        dy = pos1[:n, 1] - gy * inv_s
        near = np.flatnonzero(dx * dx + dy * dy <= r_norm2)
        for k in near:
            c.home_stale.add(int(k))
        if c.home_goal is not None:
            c.home_stale.add(int(c.home_goal[0]))
        c.home_goal = None
        c.homing_stale_clears += 1

    def _select_global_goal(self, c):
        """Scan the creature's entire own lived episode buffer for the best non-stale positive-energy episode."""
        n = c.ep_n
        if n <= 0:
            return None
        if self.foresight_mode == "placebo":
            pos1 = c.fe_plac_pos1[:n]
            outs = c.fe_plac_out[:n]
            sals = c.fe_plac_sal[:n]
        else:
            pos1 = c.fe_pos1[:n]
            outs = c.fe_out[:n]
            sals = c.fe_sal[:n]

        c.homing_scans += 1
        cand = np.flatnonzero(outs >= MIN_EP_OUT)
        if len(cand) == 0:
            return None
        if c.home_stale:
            cand = np.array([k for k in cand if int(k) not in c.home_stale], dtype=np.int32)
            if len(cand) == 0:
                return None

        cx_n = c.x / float(SIZE)
        cy_n = c.y / float(SIZE)
        dx = pos1[cand, 0] - cx_n
        dy = pos1[cand, 1] - cy_n
        dist = np.sqrt(dx * dx + dy * dy)
        # Skip episodes already within ARRIVE_RADIUS of current position (creature is already here and sees no food)
        far_mask = dist > (ARRIVE_RADIUS / float(SIZE))
        if not np.any(far_mask):
            return None
        cand = cand[far_mask]
        dist = dist[far_mask]
        scores = (outs[cand] * sals[cand]) / (dist + DIST_DECAY)
        best_i = int(np.argmax(scores))
        best_idx = int(cand[best_i])
        gx = int(round(float(pos1[best_idx, 0]) * SIZE))
        gy = int(round(float(pos1[best_idx, 1]) * SIZE))
        return (best_idx, gx, gy, 0)

    def _homing_bias(self, c, urgency):
        """Sustained directional homing bias toward the creature's own recalled lived episode."""
        n = c.ep_n
        if n <= 0:
            return None
        pos1 = c.fe_plac_pos1 if self.foresight_mode == "placebo" else c.fe_pos1

        # Check existing sustained goal for arrival or timeout
        if c.home_goal is not None:
            g_idx, gx, gy, g_steps = c.home_goal
            d_tile = math.hypot(gx - c.x, gy - c.y)
            if d_tile <= ARRIVE_RADIUS or g_steps >= HOME_MAX_STEPS:
                self._mark_goal_stale(c, gx, gy, pos1, n)

        # Acquire a new goal from the entire lived buffer if needed
        if c.home_goal is None:
            c.home_goal = self._select_global_goal(c)
            if c.home_goal is None:
                return None

        g_idx, gx, gy, g_steps = c.home_goal
        c.home_goal = (g_idx, gx, gy, g_steps + 1)

        d0 = abs(gx - c.x) + abs(gy - c.y)
        if d0 <= 0:
            self._mark_goal_stale(c, gx, gy, pos1, n)
            return None

        hbias = np.zeros(7, dtype=np.float64)
        for a in range(4):
            nx, ny = c.x + DIRS[a][0], c.y + DIRS[a][1]
            if not self.in_bounds_in((nx, ny)):
                delta = -1.0
            else:
                d1 = abs(gx - nx) + abs(gy - ny)
                delta = float(d0 - d1)   # +1 closer, -1 farther, 0 equal
            hbias[a] = float(np.clip(HOME_GAIN * urgency * delta, -HOME_CLIP, HOME_CLIP))
        hbias[4] = float(np.clip(-0.4 * HOME_GAIN * urgency, -HOME_CLIP, HOME_CLIP))
        c.homing_steps += 1
        return hbias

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
        hbias = None
        if is_kid:
            warn_on, urgency = self._internal_warning(c)
            if not warn_on:
                c.home_goal = None
                c.home_stale.clear()
            else:
                c.warn_steps += 1
                if dom == 1:
                    # Immediate danger interrupts homing without losing stale memory
                    c.home_goal = None
                elif L.tile_at(v_now, c.x, c.y) != FOOD:
                    hbias = self._homing_bias(c, urgency)
                    if hbias is not None:
                        bias = hbias if bias is None else np.clip(bias + hbias, -BIAS_CLIP - 1.5, BIAS_CLIP + 1.5)

        snap = dict(
            t=t, f=f, dom=dom, dx=dx, dy=dy,
            bat=float(c.battery), dmg=float(c.damage),
            eaten0=c.food_eaten_t36,
            was_vis=bool(s is not None and s["vis"]),
            d0=(s["d"] if s is not None else 99),
            eat_pos=None,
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
                if hbias is not None:
                    q0 = c.q(ctx["Phi"])
                    q_base = q0 if base_bias is None else (q0 + base_bias)
                    if c.repair_on(ctx["body"]):
                        q_base = q_base.copy(); q_base[B.NB.REST] += 0.5
                    a_base = int(np.flatnonzero(q_base >= q_base.max() - 1e-12)[0])
                    a_ = self._policy_with_bias(c, ctx, bias, chosen)
                    c.homing_changed += int(a_ != a_base)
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
            eat_p = (c.x / float(SIZE), c.y / float(SIZE))
            c.last_eat_pos = eat_p
            for oe in c.ep_open:
                oe["eat_pos"] = eat_p
            if snap is not None:
                snap["eat_pos"] = eat_p
            # Eating satisfies the current homing goal
            c.home_goal = None
            c.home_stale.clear()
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
            row["homing_scans"] = c.homing_scans
            row["homing_steps"] = c.homing_steps
            row["homing_changed"] = c.homing_changed
            row["homing_stale_clears"] = c.homing_stale_clears
        rec["warn_steps_mean"] = round(float(np.mean([c.warn_steps for c in self.everyone])), 2)
        rec["homing_steps_mean"] = round(float(np.mean([c.homing_steps for c in self.everyone])), 2)
        rec["homing_changed_mean"] = round(float(np.mean([c.homing_changed for c in self.everyone])), 2)
        rec["homing_stale_clears_mean"] = round(float(np.mean([c.homing_stale_clears for c in self.everyone])), 2)
        return rec
