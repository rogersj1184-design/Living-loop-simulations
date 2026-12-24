import sys, numpy as np, nb_brains as NB, nb_runner as R, t26_brains as TB
from world_cfg import CFG
seeds = list(range(int(sys.argv[1]), int(sys.argv[1]) + 40))
hw = sys.argv[2:] or [None]
for b in 'AB':
    p = np.load(f'../pilot/pilot{b}.npy')
    for w in hw:
        for cond, build in (('FULL', True), ('FULL_NOBUILD', False)):
            kw = dict(hard_world=w) if w else {}
            out = [R.run_trial(b, p, TB.pillars_for('FULL'), s, build=build, **kw) for s in seeds]
            sv = sum(o['survived'] for o in out); th = sum(o['thriving'] for o in out)
            bl = np.mean([o['builds'] for o in out]); dep = np.mean([o['deposits'] for o in out]); wd = np.mean([o['withdrawals'] for o in out])
            sh = np.mean([o['frac_life_on_shelter'] for o in out])
            print(b, w, cond, f'surv {sv}/40 thrive {th}/40 builds {bl:.1f} dep {dep:.1f} wd {wd:.1f} on_shelter {sh:.3f} life {np.mean([o["life_steps"] for o in out]):.0f}')
