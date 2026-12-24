import sys, numpy as np, t33_base as B, t34_world as T
B.set_params(np.load("B_1.npy")); B.P4=True; B.BRAIN_TWO_PARENT=True
T.RAIDER_DMG=float(sys.argv[1]); T.N_RAIDERS=int(sys.argv[2]); T.RAIDER_STEP_EVERY=int(sys.argv[3]); T.RAID_LEN=int(sys.argv[4])
for arm in sys.argv[5:]:
  for seed in (34101,34102):
    w=T.T34World(seed, arm, gens=10); r=w.run()
    print(arm, seed, 'surv', [x['survived'] for x in r], 'dmgdeaths', sum(x['deaths_damage'] for x in r), 'bat', sum(x['deaths_battery'] for x in r), 'temp', sum(x['deaths_temperature'] for x in r), 'strikes', sum(x['strikes'] for x in r))
