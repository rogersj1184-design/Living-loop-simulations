
"""Test 34b - Pillar 5 v2 domain dissection (2x2 factorial).
Subclass of the confirmatory Pilot-3 world (t34p3_world.py, unmodified, sha256 ecd9b1b1...).
The ONLY change: the memory scramble switch is extended from "scramble both domains" (placebo)
to per-domain flags. The two overridden methods are generated from the ORIGINAL source text of
t34p3_world.P3World by replacing exactly two condition lines (verified in logs/override_diff.txt):
  _close_episodes:  if self.mem_mode == "placebo" and len(dlist) > 1:
                 -> if self.scram[dom] and len(dlist) > 1:
  _recall_bias:     if self.mem_mode == "placebo":
                 -> if self.scram[dom]:
Domain index: 0 = foraging/energy, 1 = threat/safety (as in t34p3_world).
"""
import inspect, textwrap
import t34_world as T
import t34p3_world as P

ARMS_B = {
    "both_real":                dict(raiders=True, curiosity=True, memory="split", scram={0: False, 1: False}),
    "forage_real_threat_scram": dict(raiders=True, curiosity=True, memory="split", scram={0: False, 1: True}),
    "threat_real_forage_scram": dict(raiders=True, curiosity=True, memory="split", scram={0: True,  1: False}),
    "both_scram":               dict(raiders=True, curiosity=True, memory="split", scram={0: True,  1: True}),
    # reference arms from the confirmatory run (for identity checks only)
    "p5_on":      dict(raiders=True, curiosity=True, memory="on",      scram={0: False, 1: False}),
    "p5_placebo": dict(raiders=True, curiosity=True, memory="placebo", scram={0: True,  1: True}),
    "p5_off":     dict(raiders=True, curiosity=True, memory="off",     scram={0: False, 1: False}),
}
T.ARMS.update(ARMS_B)
P.ARMS.update(ARMS_B)
DISSECTION_ARMS = ["both_real", "forage_real_threat_scram", "threat_real_forage_scram", "both_scram"]

REPL = [
    ('if self.mem_mode == "placebo" and len(dlist) > 1:', 'if self.scram[dom] and len(dlist) > 1:'),
    ('if self.mem_mode == "placebo":', 'if self.scram[dom]:'),
]


def _derive(fn, old, new):
    src = textwrap.dedent(inspect.getsource(fn))
    assert src.count(old) == 1, (fn.__name__, src.count(old))
    return src, src.replace(old, new)


class BWorld(P.P3World):
    def __init__(self, seed, arm, gens=25):
        super().__init__(seed, arm, gens=gens)
        self.scram = dict(ARMS_B[arm]["scram"])


_ns = dict(vars(P))
DERIVED_SRC = {}
for _name, (_old, _new) in zip(("_close_episodes", "_recall_bias"), REPL):
    _orig, _new_src = _derive(getattr(P.P3World, _name), _old, _new)
    DERIVED_SRC[_name] = (_orig, _new_src)
    exec(_new_src, _ns)
    setattr(BWorld, _name, _ns[_name])
