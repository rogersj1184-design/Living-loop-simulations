# Test 32 - social norms in a shared leisure world (Dec 14, 2026)

Status: design and pilot only. PLAN.md is a DRAFT and is NOT hashed or locked. The confirmatory run has NOT been done;
it waits for James's approval.

- DESIGN.md: design, metric definitions, pilot findings and fixes, open question.
- PLAN.md: draft pre-registration (hypotheses, outcomes, seeds 42000-42019, sample size, Holm family).
- code/t32_world.py: shared A3 world, tokens, norms, transmission. Built on the Test 31 code copied unchanged into code/.
- code/t32_run.py: runs lineages. Pilot: cd code && /workspace/ll-venv/bin/python t32_run.py ../pilot pilot 32001 32002 32003 32004 10
- code/t32_analyze.py: cd code && /workspace/ll-venv/bin/python t32_analyze.py ../pilot pilot > ../pilot/pilot_summary.txt
- pilot/: pilot_generations.csv, pilot_creatures.csv, pilot_transmission.csv, pilot_summary.txt (seeds 32001-32004).

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, analysis; Gem, design reviewer.
