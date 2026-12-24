import sys, numpy as np, t33_base as B, t34_world as T
B.set_params(np.load("B_1.npy")); B.P4=True; B.BRAIN_TWO_PARENT=True
T.RAIDER_DMG=float(sys.argv[1]); T.STRIKE_COOLDOWN=int(sys.argv[2])
for arm in sys.argv[3:]:
  for seed in (34101,34102):
    w=T.T34World(seed, arm, gens=10); r=w.run()
    S=lambda k: sum(x[k] for x in r)
    print(arm, seed, 'surv', [x['survived'] for x in r], 'dmg', S('deaths_damage'), 'bat', S('deaths_battery'), 'temp', S('deaths_temperature'), 'strikes', S('strikes'), 'stolen', S('food_stolen'), S('cracked_stolen'), 'hitsR', S('object_hits_on_raiders'), 'hidden', S('raid_hidden_steps'), '/', S('raid_creature_steps'), 'covered', S('raid_covered_steps'), 'toward/away', S('raid_toward'), S('raid_away'), 'picks r/s/n', S('pick_rock'), S('pick_stick'), S('pick_nut'), 'stack3c', S('stack3_by_creature'), 'blocked', S('blocked_by_stack'))
