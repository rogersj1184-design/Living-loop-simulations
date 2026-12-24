"""Test 34b pre-lock sanity check (dry-run seed 99901, discarded; NOT a confirmatory seed).
Checks:
 1. both_real  == p5_on      (every recorded column identical, ignoring the arm label)
    both_scram == p5_placebo (same)
 2. Domain isolation in the split arms, audited at the memory-store level for every creature-life:
    - a REAL domain's placebo arrays (ep_plac_out/ep_plac_sal) are never touched: equal to the true ep_out/ep_sal
    - a SCRAMBLED domain's placebo arrays are a permutation of the true values (same multiset) and differ in order
    - recall reads placebo arrays iff that recall's domain is scrambled (logged)
    - the Fisher-Yates swap is only ever executed for scrambled domains (swap counter per domain)
"""
import os, sys, json, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import t33_base as B
import t34p3_world as P
import t34b_world as BW

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 99901
GENS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
AUDIT = {}   # arm -> list of per-life dicts
CUR = {"arm": None}

orig_close = BW.BWorld._close_episodes
orig_recall = BW.BWorld._recall_bias
orig_summ = P.P3World._summarize34

def close_audit(self, c, t, s_now=None, dying=False):
    before_n = c.ep_n
    snap_p = (c.ep_plac_out[:before_n].copy(), c.ep_plac_sal[:before_n].copy())
    orig_close(self, c, t, s_now, dying)
    if not hasattr(c, "_audit"):
        c._audit = dict(swaps=[0, 0], inserts=[0, 0])
    for n in range(before_n, c.ep_n):
        d = int(c.ep_dom[n]); c._audit["inserts"][d] += 1
    # count swaps: any change to earlier placebo slots or new slot differing from its true value
    # a swap inside domain d changes placebo slots of domain d only (domains never share slots)
    ch = np.flatnonzero((c.ep_plac_out[:before_n] != snap_p[0]) | (c.ep_plac_sal[:before_n] != snap_p[1]))
    touched = set(int(c.ep_dom[i]) for i in ch)
    for n in range(before_n, c.ep_n):
        d = int(c.ep_dom[n])
        if d in touched or c.ep_plac_out[n] != c.ep_out[n] or c.ep_plac_sal[n] != c.ep_sal[n]:
            c._audit["swaps"][d] += 1

def recall_audit(self, c, f, dom, dx, dy):
    r = orig_recall(self, c, f, dom, dx, dy)
    if not hasattr(c, "_raudit"):
        c._raudit = dict(calls=[0, 0], used_plac=[0, 0], used_real=[0, 0])
    c._raudit["calls"][dom] += 1
    (c._raudit["used_plac"] if self.scram[dom] else c._raudit["used_real"])[dom] += 1
    return r

def summ_audit(self, gen, stats):
    kids = list(self.kids)
    rec = orig_summ(self, gen, stats)   # closes remaining episodes inside
    for c in kids:
        if not hasattr(c, "ep_F"):
            continue
        n = c.ep_n
        row = dict(gen=gen, cid=int(getattr(c, "cid", -1)))
        for d, name in ((0, "forage"), (1, "threat")):
            idx = np.asarray([i for i in c.ep_dom_idx[d] if i < n], dtype=int)
            ro, rs = c.ep_out[idx], c.ep_sal[idx]
            po, ps = c.ep_plac_out[idx], c.ep_plac_sal[idx]
            row[name + "_n"] = int(len(idx))
            row[name + "_plac_equals_true"] = bool(np.array_equal(ro, po) and np.array_equal(rs, ps))
            row[name + "_plac_is_permutation"] = bool(sorted(zip(ro.tolist(), rs.tolist())) == sorted(zip(po.tolist(), ps.tolist())))
            a = getattr(c, "_audit", dict(swaps=[0, 0]))
            row[name + "_swaps"] = a["swaps"][d]
            ra = getattr(c, "_raudit", dict(calls=[0, 0], used_plac=[0, 0], used_real=[0, 0]))
            row[name + "_recall_calls"] = ra["calls"][d]
            row[name + "_recall_used_plac"] = ra["used_plac"][d]
            row[name + "_recall_used_real"] = ra["used_real"][d]
        AUDIT.setdefault(CUR["arm"], []).append(row)
    return rec

BW.BWorld._close_episodes = close_audit
BW.BWorld._recall_bias = recall_audit
P.P3World._summarize34 = summ_audit

def run(arm):
    CUR["arm"] = arm
    b1 = np.load(os.path.join(HERE, "..", "code", "B_1.npy"))
    B.set_params(P.pad_b1_params(b1)); B.P4 = True; B.BRAIN_TWO_PARENT = True
    w = BW.BWorld(SEED, arm, gens=GENS)
    recs = w.run()
    return recs, w.lineage

def canon(rows):
    out = []
    for r in rows:
        out.append({k: v for k, v in r.items() if k != "arm"})
    return json.dumps(out, sort_keys=True, default=str)

def h(rows): return hashlib.sha256(canon(rows).encode()).hexdigest()

res = {}
for arm in ["p5_on", "p5_placebo", "both_real", "both_scram", "forage_real_threat_scram", "threat_real_forage_scram"]:
    res[arm] = run(arm)

report = {"seed": SEED, "gens": GENS, "identity": {}, "domain_audit": {}}
for a, b in (("both_real", "p5_on"), ("both_scram", "p5_placebo")):
    same_g = canon(res[a][0]) == canon(res[b][0]); same_c = canon(res[a][1]) == canon(res[b][1])
    report["identity"][f"{a} == {b}"] = dict(generations_identical=same_g, creatures_identical=same_c,
        n_creature_rows=len(res[a][1]), sha_a=h(res[a][1]), sha_b=h(res[b][1]),
        survivors_a=sum(int(r["alive"]) for r in res[a][1]), survivors_b=sum(int(r["alive"]) for r in res[b][1]))
# arms differ from each other? (sanity that split arms are not trivially identical)
report["identity"]["both_real != both_scram"] = canon(res["both_real"][1]) != canon(res["both_scram"][1])

expect = {"both_real": (False, False), "both_scram": (True, True),
          "forage_real_threat_scram": (False, True), "threat_real_forage_scram": (True, False),
          "p5_on": (False, False), "p5_placebo": (True, True)}
for arm, (sf, st) in expect.items():
    rows = AUDIT[arm]; summ = {}
    ok = True
    for d, name, scr in ((0, "forage", sf), (1, "threat", st)):
        lives_with_eps = [r for r in rows if r[name + "_n"] > 0]
        eq = sum(r[name + "_plac_equals_true"] for r in lives_with_eps)
        perm = sum(r[name + "_plac_is_permutation"] for r in lives_with_eps)
        diff_order = sum(not r[name + "_plac_equals_true"] for r in lives_with_eps)
        swaps = sum(r[name + "_swaps"] for r in rows)
        rc = sum(r[name + "_recall_calls"] for r in rows)
        rp = sum(r[name + "_recall_used_plac"] for r in rows)
        rr = sum(r[name + "_recall_used_real"] for r in rows)
        if scr:
            dom_ok = (perm == len(lives_with_eps)) and (diff_order > 0) and rp == rc and rr == 0
        else:
            dom_ok = (eq == len(lives_with_eps)) and swaps == 0 and rr == rc and rp == 0
        ok &= dom_ok
        summ[name] = dict(scrambled_expected=scr, lives=len(lives_with_eps), plac_equals_true=eq, plac_is_permutation=perm,
                          plac_differs_in_order=diff_order, swaps=swaps, recall_calls=rc, recall_used_plac=rp, recall_used_real=rr, ok=bool(dom_ok))
    summ["arm_ok"] = bool(ok)
    report["domain_audit"][arm] = summ

report["all_pass"] = bool(all(v["generations_identical"] and v["creatures_identical"] for k, v in report["identity"].items() if isinstance(v, dict))
                          and report["identity"]["both_real != both_scram"] and all(v["arm_ok"] for v in report["domain_audit"].values()))
json.dump(report, open(os.path.join(HERE, "sanity_check.json"), "w"), indent=1)
print(json.dumps(report, indent=1))
