# Test 33 - discovery world (Dec 14, 2026)

Status: draft design, exploratory pilots 1, 2 and 3 (pilot 3 seeds 33201-33208). Not hashed, not locked. No PLAN.md.
The world code defaults are the pilot 3 rules (lean seasons, cold snaps); set LEAN = False and the pilot 2 values to reproduce pilot 2.

- DESIGN.md: design, hidden combinations, conditions, measures, pilot findings, problems found.
- code/t33_world.py: discovery world.
- code/t33_run.py: cd code && /workspace/ll-venv/bin/python t33_run.py ../pilot pilot 15 33001 33002 33003 33004
- code/t33_analyze.py: cd code && /workspace/ll-venv/bin/python t33_analyze.py ../pilot pilot > ../pilot/pilot_summary.txt
- pilot/: pilot data and summary (seeds 33001-33004, 5 conditions, 15 generations).
- pilot2/: pilot 2 data and summary; pilot2_pre_baselinefix/: first pilot 2 run before the tinkering-inheritance fix.
- code/t33_analyze_p2.py: pilot 2 extras (survival causes, discovery split, neutral control, windbreaks).
- pilot3/: pilot 3 data and summary; pilot3/tuning/: tuning scripts and outputs (seeds 33151-33156 from the interrupted start, 33161-33168 afterwards);
  pilot3/shelter_control/: full condition on pilot 3 seeds with stick piles giving no shelter.
- code/t33_analyze_p3.py: pilot 3 extras (lean vs rich cracked share, strict discoverers, reproduction).
