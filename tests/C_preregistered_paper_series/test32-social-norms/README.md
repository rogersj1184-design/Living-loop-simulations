# Test 32 - social norms in a shared leisure world (Dec 14, 2026)

Status: confirmatory run done (see results/RESULTS.md). Design and three pilots (pilot 2 adds outcome learning of token rules; pilot 3 uses the per-creature heritable learning rate James chose). PLAN.md was LOCKED on Dec 14, 2026, 10:58 AM PT (approved by James 10:57 AM PT); SHA-256 472654dda59acb4a2e3103b9f5aafbeef91390a0c1a5d3a907ce29db4649bdcc (see LOCK.txt). Before locking, James acknowledged the capacity_control social decline seen in the pilots and the 4-lineage limit on the fast-learner question.

- DESIGN.md: design, metric definitions, pilot findings and fixes, open question.
- PLAN.md: LOCKED pre-registration (hypotheses, outcomes, seeds 42000-42019, sample size, Holm family).
- code/t32_world.py: shared A3 world, tokens, norms, transmission. Built on the Test 31 code copied unchanged into code/.
- code/t32_run.py: runs lineages. Pilot: cd code && /workspace/ll-venv/bin/python t32_run.py ../pilot pilot 32001 32002 32003 32004 10
- code/t32_analyze.py: cd code && /workspace/ll-venv/bin/python t32_analyze.py ../pilot pilot > ../pilot/pilot_summary.txt
- pilot/: pilot_generations.csv, pilot_creatures.csv, pilot_transmission.csv, pilot_summary.txt (seeds 32001-32004, before outcome learning).
- pilot2/: same files for seeds 32011-32014 with outcome learning (rate 0.02); pilot2/sensitivity/ has exploratory runs at rates 0.05 and 0.10.
- Second pilot: cd code && /workspace/ll-venv/bin/python t32_run.py ../pilot2 pilot2 32011 32012 32013 32014 10
- pilot3/: same files for seeds 32021-32024 with per-creature heritable learning rates, plus pilot3_lr_analysis.txt.
- Third pilot: cd code && /workspace/ll-venv/bin/python t32_run.py ../pilot3 pilot3 32021 32022 32023 32024 10
- code/t32_lr_analysis.py: cd code && /workspace/ll-venv/bin/python t32_lr_analysis.py ../pilot3 pilot3 > ../pilot3/pilot3_lr_analysis.txt

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, analysis; Gem, design reviewer.

## Confirmatory run (Dec 14, 2026)
- results/: confirmatory data (seeds 42000-42019), confirmatory_summary.txt, confirmatory_lr_analysis.txt, confirmatory_extra.txt, RESULTS.md.
- Commands: cd code && /workspace/ll-venv/bin/python t32_run.py ../results confirmatory $(seq 42000 42019) 10; t32_analyze.py ../results confirmatory; t32_lr_analysis.py ../results confirmatory; t32_confirmatory_extra.py ../results confirmatory.

## DEVIATIONS
None. The confirmatory run followed the locked PLAN.md exactly. Reporting note only: t32_analyze.py prints a leftover pilot label "(pilot contrasts are descriptive only; n is far too small for inference)" after the planned contrasts; the contrasts themselves are as planned with n = 20.
