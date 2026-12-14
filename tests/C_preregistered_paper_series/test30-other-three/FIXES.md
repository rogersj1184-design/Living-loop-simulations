Test 30 setup notes (Dec 14, 2026) - fixes to Gem's revised t30_family.py / t30_run.py

1. L.make_world returns (tiles, start, camp), not just tiles. Unpacked it; womb and life now use run_one's real start and companion camp.
2. Companion: move_companion(comp, comp, ...) made the companion its own camp. Now move_companion(camp, comp, ...). Pushes: L.maybe_push returns True/False (it does not note anything itself); added soak_after_push like run_one. Preset degrade now uses the survivable preset's own values.
3. life_steps: the base creature already counts life_steps. Her extra counter doubled it. Removed; probe timing uses the base counter (1-based step about to run).
4. self.last_action does not exist in the base class (step returns the action). Now captured from the return value. Without this, probe C never fired and probe A recorded no actions.
5. Tile underfoot: tiles are indexed [y, x]; her code used [x, y]. Now uses L.tile_at.
6. Probe A cue: sense_cue() was never called and nothing put the cue into the input. The cue now sets phi column 35 (the bias feature, normally 1.0) to 2.0 during life steps 35-49. Checked: it changes some chosen actions in the cue window.
7. Probe C bonus: was added after the step, so the TD reward never saw it. Now added inside apply_action, so the reward includes it. Checked: bonus on vs off changes combo use.
8. Probe B replay: synthetic items were added on every step (sleep_check runs every step), flooding the buffer. Now added only when a sleep actually happens (3 per sleep). The TD replay item (features + reward) is blended too, not only dobs, so the recombined item reaches the learner. Buffer cap is L.EPISODE_CAP = 80.
9. capacity_control: cap_store was only counted, never used. It now stores (position, action, battery change), keeps the last 24, and adds the remembered mean outcome per action to that position's action scores.
10. self_ratio is a property on sm; fine. Kept.
11. Brain: kind B with params=None is untrained and dies around life step 45, before the events at 45/50. The pilot uses trained B_1 from Test 27/28 (copied to ../models/B_1.npy).
12. With probes off, the new loop reproduces NB.run_trial exactly (same life steps, eats, sleeps) for core_only and core_plus_three.
