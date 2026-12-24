#!/usr/bin/env bash
# Living Loop smoke test: 1 discarded-style seed (99901), 2 generations, 4 Test 34b arms.
# Usage: ./smoke_test.sh            (uses .venv/bin/python if present, else python3)
set -euo pipefail
cd "$(dirname "$0")"
PY=".venv/bin/python"; [ -x "$PY" ] || PY="${PYTHON:-python3}"
"$PY" -c "import numpy, matplotlib" || { echo "Need numpy and matplotlib: pip install numpy matplotlib"; exit 1; }
rm -rf smoke_out
"$PY" code/t34b_run.py smoke_out 2 99901
"$PY" - <<'EOF'
import csv
rows = list(csv.DictReader(open("smoke_out/dissection_creatures.csv")))
arms = sorted({r["arm"] for r in rows})
print("lives:", len(rows), "arms:", arms)
assert len(rows) == 2 * 8 * 4, len(rows)
print("SMOKE TEST PASSED")
EOF
