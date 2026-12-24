"""3-generation smoke test for Test 34 Pilot 3 (not counted as results)."""
import os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import t33_base as B
import t34p3_world as P

b1 = np.load(os.path.join(HERE, "..", "code", "B_1.npy"))
for arm in ("p5_off", "p5_on", "p5_placebo"):
    B.set_params(P.pad_b1_params(b1))
    B.P4 = True; B.BRAIN_TWO_PARENT = True
    t0 = time.time()
    w = P.P3World(34391, arm, gens=3)
    recs = w.run()
    dt = time.time() - t0
    lin = w.lineage
    n = len(lin)
    surv = [r for r in lin if r["alive"] == 1]
    ep_all = sum(r["episodes_stored"] for r in lin) / n
    ep_surv = sum(r["episodes_stored"] for r in surv) / max(len(surv), 1)
    ep_t = sum(r["episodes_threat"] for r in lin) / n
    ep_f = sum(r["episodes_forage"] for r in lin) / n
    rec_all = sum(r["recall_steps"] for r in lin) / n
    rec_t = sum(r["recall_threat"] for r in recs) / n
    rec_f = sum(r["recall_forage"] for r in recs) / n
    chg = sum(r["recall_changed_action"] for r in lin) / n
    seq_all = sum(r["seq_replays"] for r in lin) / n
    seq_t = sum(r["seq_replays_threat"] for r in recs) / n
    seq_f = sum(r["seq_replays_forage"] for r in recs) / n
    print(f"SMOKE {arm:10s} ({dt:.1f}s): surv={len(surv)}/{n}, ep/life={ep_all:.1f} (surv={ep_surv:.1f}; T={ep_t:.1f}, F={ep_f:.1f}), "
          f"recalls/life={rec_all:.1f} (T={rec_t:.1f}, F={rec_f:.1f}), chg/life={chg:.1f}, seq_replays/life={seq_all:.1f} (T={seq_t:.1f}, F={seq_f:.1f})")
    if arm == "p5_off":
        assert rec_all == 0 and chg == 0 and seq_all == 0, "p5_off must have 0 recalls/replays!"
    else:
        assert ep_surv >= 200, f"Expected >=200 episodes/survivor, got {ep_surv}"
        assert rec_t > 0 and rec_f > 0, "Expected recalls in both threat and forage domains"
        assert seq_all > 0, "Expected sequence replays > 0"
print("SMOKE TEST PASSED ALL CHECKS.")
