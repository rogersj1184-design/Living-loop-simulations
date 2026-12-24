import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
import numpy as np, t33_base as B, t34p2_world as P
B.set_params(np.load(os.path.join(os.path.dirname(__file__), "..", "code", "B_1.npy")))
B.P4 = True; B.BRAIN_TWO_PARENT = True
arm = sys.argv[1]; gens = int(sys.argv[2]); seed = int(sys.argv[3])
t0 = time.time()
w = P.P2World(seed, arm, gens=gens)
recs = w.run()
print(arm, seed, "gens", gens, "secs", round(time.time() - t0, 1))
for r in recs:
    print({k: r[k] for k in r if k in ("gen", "survived", "deaths_damage", "deaths_battery", "strikes", "episodes_stored", "recall_steps", "bias_steps", "recall_changed_action", "w1_alive_start", "w1_alive_end", "w1_unharmed", "w1_strikes", "w4_alive_start", "w4_alive_end", "w4_unharmed", "w4_strikes", "raid_hidden_steps", "raid_creature_steps")})
