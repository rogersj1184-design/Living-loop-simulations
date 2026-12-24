import time, sys, numpy as np, t33_base as B, t34_world as T
B.set_params(np.load("B_1.npy")); B.P4=True; B.BRAIN_TWO_PARENT=True
for arm in sys.argv[1:]:
    t=time.time(); w=T.T34World(34101, arm, gens=3); r=w.run(); print(arm, round(time.time()-t,1))
    for x in r: print({k:x[k] for k in ['gen','survived','deaths_battery','deaths_damage','deaths_temperature','strikes','food_stolen','pickups','pushes','pick_rock','max_stack_height','stack3_placements','object_hits_on_raiders','raid_hidden_steps','raid_creature_steps','creature_cracks','natural_cracks','sheltered_steps','raid_toward','raid_away','raid_moves']})
