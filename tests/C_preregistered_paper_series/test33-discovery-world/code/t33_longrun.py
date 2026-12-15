"""Test 33 long open-ended run with checkpoints.
Usage:
  start:  python t33_longrun.py OUTDIR --seed 33501 --chunk 250 --target 4000 [--p4]
  extend: python t33_longrun.py OUTDIR --seed 33501 --chunk 250 --target 8000   (resumes from checkpoint)
Each chunk appends generation and creature rows and rewrites checkpoint.pkl atomically."""
import csv, os, sys, time, pickle, copy
import numpy as np
import t33_world as W

SKIP = set()
CREATURE_CLS = None

def dump_obj(o, depth=0):
    d = {}
    for k, v in vars(o).items():
        if isinstance(v, type):
            d[k] = ("__cls__",)      # creature class is rebuilt on load
        else:
            d[k] = pack(v)
    return d

def pack(v):
    if isinstance(v, np.random.Generator):
        return ("__rng__", v.bit_generator.state)
    if hasattr(v, "__dict__") and not isinstance(v, type):
        q = type(v).__qualname__
        if "<locals>" in q:
            return ("__creature__", dump_obj(v))
        return ("__obj__", type(v).__module__, q, dump_obj(v))
    if isinstance(v, dict):
        return {k: pack(x) for k, x in v.items()}
    if isinstance(v, list):
        return [pack(x) for x in v]
    if isinstance(v, tuple):
        return ("__tuple__", [pack(x) for x in v])
    return v

def unpack(v):
    if isinstance(v, tuple) and v and v[0] == "__creature__":
        o = CREATURE_CLS.__new__(CREATURE_CLS)
        for k, x in v[1].items():
            setattr(o, k, unpack(x))
        return o
    if isinstance(v, tuple) and v and v[0] == "__cls__":
        return "__cls__"
    if isinstance(v, tuple) and v and v[0] == "__rng__":
        g = np.random.default_rng(); g.bit_generator.state = v[1]; return g
    if isinstance(v, tuple) and v and v[0] == "__obj__":
        import importlib
        cls = getattr(importlib.import_module(v[1]), v[2])
        o = cls.__new__(cls)
        for k, x in v[3].items():
            setattr(o, k, unpack(x))
        return o
    if isinstance(v, dict):
        return {k: unpack(x) for k, x in v.items()}
    if isinstance(v, list):
        return [unpack(x) for x in v]
    if isinstance(v, tuple) and v and v[0] == "__tuple__":
        return tuple(unpack(x) for x in v[1])
    return v

def save_ckpt(path, w, gen_next, wall):
    state = dict(gen_next=gen_next, wall=wall, world=pack(w), P4=W.P4, BRAIN_TWO_PARENT=W.BRAIN_TWO_PARENT)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)
    os.replace(tmp, path)

def append(path, rows):
    if not rows:
        return
    exists = os.path.exists(path)
    keys = []
    if exists:
        with open(path) as f:
            keys = next(csv.reader(f))
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    if exists:
        # rewrite header if new keys appeared
        with open(path) as f:
            old = list(csv.DictReader(f))
        with open(path, "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=keys); wr.writeheader(); wr.writerows(old); wr.writerows(rows)
    else:
        with open(path, "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=keys); wr.writeheader(); wr.writerows(rows)

def main():
    a = sys.argv[1:]
    out = a[0]
    seed = int(a[a.index("--seed") + 1])
    chunk = int(a[a.index("--chunk") + 1]) if "--chunk" in a else 250
    target = int(a[a.index("--target") + 1])
    p4 = "--p4" in a
    os.makedirs(out, exist_ok=True)
    global CREATURE_CLS
    W.set_params(np.load(os.path.join(os.path.dirname(__file__), "../models/B_1.npy")))
    CREATURE_CLS = W.make_cls("core_plus_three")
    ck = os.path.join(out, "checkpoint.pkl")
    wall = 0.0
    if os.path.exists(ck):
        st = pickle.load(open(ck, "rb"))
        w = unpack(st["world"]); gen = st["gen_next"]; wall = st["wall"]
        cls = W.make_cls(w.arch)
        w.cls = cls
        for c in list(w.everyone) + list(w.prev_adults or []):
            c.__class__ = cls
        W.P4 = st["P4"]; W.BRAIN_TWO_PARENT = st["BRAIN_TWO_PARENT"]
        print(f"resumed at generation {gen}", flush=True)
    else:
        W.P4 = p4; W.BRAIN_TWO_PARENT = p4
        w = W.World(seed, "full", gens=target)
        w._found(); gen = 0
    t0 = time.time()
    while gen < target:
        end = min(target, gen + chunk)
        recs, lins, evs, cas = [], [], [], []
        for g in range(gen, end):
            if g > 0:
                w._transmit(g)
            w.gains = []
            n_ev = len(w.events)
            w.run_generation(g)
            recs.append(w.records[-1]); lins += [r for r in w.lineage if r["gen"] == g]
            evs += w.events[n_ev:]
            w.events = w.events[n_ev:]  # keep memory bounded
            w.lineage = [r for r in w.lineage if r["gen"] == g]
            w.cascade_log = []
        gen = end
        wall += time.time() - t0; t0 = time.time()
        append(os.path.join(out, "long_generations.csv"), recs)
        append(os.path.join(out, "long_creatures.csv"), lins)
        append(os.path.join(out, "long_events.csv"), evs)
        save_ckpt(ck, w, gen, wall)
        with open(os.path.join(out, "progress.log"), "a") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} gen {gen} wall_total {wall:.1f}s\n")
        print(f"gen {gen} wall_total {wall:.1f}s", flush=True)

if __name__ == "__main__":
    main()
