#!/usr/bin/env python3
"""Check the pre-registration (PLAN.md / PREREGISTRATION.md) hashes and the frozen-code
hashes (CODE_HASHES*.txt) recorded for the pre-registered paper series."""
import hashlib, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "C_preregistered_paper_series")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def resolve(d, f):
    cands = [os.path.join(d, f), os.path.join(d, "code", f), os.path.join(d, "models", f)]
    return [c for c in cands if os.path.isfile(c)]

ok = bad = 0
for d in sorted(os.listdir(ROOT)):
    td = os.path.join(ROOT, d)
    if not os.path.isdir(td):
        continue
    for hf in sorted(os.listdir(td)):
        if not (hf.endswith(".sha256") or hf.startswith("CODE_HASHES")):
            continue
        for line in open(os.path.join(td, hf)):
            parts = line.split()
            if len(parts) < 2 or len(parts[0]) != 64:
                continue
            want, f = parts[0], parts[1]
            cands = resolve(td, f)
            good = any(sha(c) == want for c in cands)
            ok += good; bad += not good
            print(("OK       " if good else "MISMATCH ") + os.path.relpath(cands[0] if cands else os.path.join(td, f), ROOT))
print(f"\n{ok} matched, {bad} mismatched")
sys.exit(1 if bad else 0)
