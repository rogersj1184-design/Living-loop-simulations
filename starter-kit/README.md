# Living Loop starter for Josh

Unpack and run:

    python3 -m venv .venv && .venv/bin/pip install numpy matplotlib scipy
    ./smoke_test.sh

Contents
- Living_Loop_Briefing_for_Josh.md / .pdf  - rundown, verified results, code map, compatibility contract
- code/                                   - exact locked Test 34b code (see reference_results/LOCK_SHA256.txt)
- reference_results/                      - Test 34b locked plan, lock file, report and outputs to compare against
- smoke_test.sh                           - 1 seed x 2 generations x 4 arms sanity run

Full reproduction of Test 34b (deterministic per seed):

    .venv/bin/python code/t34b_run.py results 25 34501 34502 34503 34504 34505 34506 34507 34508 34509 34510 34511 34512
    .venv/bin/python code/t34b_analyze.py     # reads ../results relative to code/

Modding rule: subclass (as code/t34b_world.py does) rather than editing the base files; append new sensor
columns after column 41; keep action IDs 0-6 and the output CSV column names. Details in the briefing, Section 3.
