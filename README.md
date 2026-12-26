# Living Loop Simulations

Code, pre-registered plans, raw data, and results for the **Living Loop** simulations: small software creatures (and, in one series, chemical reaction networks) built to test the thesis that **life is a loop, not a part**. Each creature keeps itself going through a closed cycle of sense, predict, feel, act, and update. The tests switch parts of that loop off, change the world, add offspring, villages, caring, building, and new kinds of brains, and measure what happens to survival.

**Author:** James Earl Rogers IV, Jamestown, California
**Simulations developed with:** Nori (AI research partner)

Earlier paper on the idea: [Designing Consciousness: A Framework for an Artificial Living System (PhilArchive)](https://philarchive.org/rec/ROGDCA-3).

## How the repository is organized

```
living-loop-repo/
├── README.md                 this file
├── LICENSE                   MIT License
├── requirements.txt          numpy, scipy, matplotlib
├── verify_hashes.py          checks every pre-registration and frozen-code hash
├── BUNDLE_MANIFEST.txt       SHA-256 manifest of the Dec 26, 2026 Manuscript v6 + Test 36 hand-off bundle
├── manuscripts/              Living Loop thesis manuscript versions (v6 added Dec 26, 2026)
└── tests/
    ├── A_creature_series/            creature tests 00-15 (Nov 29 - Dec 2, 2026)
    ├── B_chemical_loop_series/       chemical-loop series, numbered 16-22 in its own files (Dec 1-2, 2026)
    └── C_preregistered_paper_series/ pre-registered paper tests: Study 2, tests 16-37, loop meter (Nov 30 - Dec 26, 2026)
```

**Numbering note.** Two different sets of tests use the numbers 16-22:
- `B_chemical_loop_series/16_…` to `22_…` is the **chemical-loop series** (protocells and reaction networks). Its folder names start with the number and contain `Chem`.
- `C_preregistered_paper_series/test16-17_…` to `test37_…` is the **pre-registered paper series** (creatures). Its folder names start with `test`.

They are separate experiments. Always read the series folder as well as the number.

## Tests

### A. Creature series (`tests/A_creature_series/`)

| Folder | What it tests |
|---|---|
| `00_Summary/` | One-page brief, build plan, and key charts for tests 01-05 |
| `01_Stage1_Baseline_Personalities/` | Do different personality dials grow different personalities? |
| `02_OpenLoop_Test/` | Is the loop doing the work? Cut UPDATE, or script the actions |
| `03_SixPillar_SelfModel_Test/` | All six pillars, then cut feelings or the self-model |
| `04_HarshWorld_Relearn_Agency/` | A harsher changing world: moving chargers, a weakening body, shoves |
| `05_SurvivableWorld_Relearn/` | A milder changing world, so feelings and the self-model have room |
| `06_Offspring_SeedCode/` | Offspring inherit a "seed code" from the parent |
| `07_HarderWorld_Offspring/` | Offspring and seed code in a harder, changing world |
| `08_Village_NaturalSelection/` | The village: natural selection, reproduction, inheritance level × loop |
| `09_Body_Traits/` | Inherited body traits in the village |
| `10_Compassion_Village/` | Compassion and social behavior in the village (protocol written before the run) |
| `11_Defend_Others/` | Defending others (protocol written before the run) |
| `12_Simple_Tools/` | Simple 2D tools (protocol written before the run) |
| `13_Slow_World/` | The slow world (pre-registration written before the run) |
| `14_Thousand_Generations/` | A thousand generations of "faint hunch" inheritance (pre-registration) |
| `15_Loop_Closure/` | Does "alive" behavior switch on sharply when the loop closes? (pre-registration) |
| `test15_results_writeup/` | Written results section for Test 15, plus a comparison note |
| `current_simulator/` | The current creature simulator (`living_loop.py`, `self_model.py`) |

### B. Chemical-loop series (`tests/B_chemical_loop_series/`)

| Folder | What it tests |
|---|---|
| `16_Chemical_Loop/` | Does the "keeps pace with its world" threshold of Test 15 show up in a chemical reaction network? |
| `17_Chem_SelfTracking/` | Chemical "sense of self": loop × self-tracking |
| `18_Chem_Inheritance/` | Protocell lineages over 1000+ generations with inherited regulator marks |
| `19_Chem_SlowWorld_NicheConstruction/` | Slow world: do protocells evolve shelter and farming chemistry? |
| `20_Chem_Village_Selection/` | Protocell village: natural selection, inherited "body" vs "mind", loop vs open |
| `21_Chem_HorizontalTransfer/` | Does a useful enzyme spread by inheritance, by horizontal transfer, or both? |
| `22_Chem_Complexity/` | Loop vs complexity: can a bigger reaction network survive without a designed feedback loop? |
| `chemlib/` | Shared chemical simulation code (`chemcore.py`, `popcore.py`, `runpop.py`, `popstats.py`) |
| `Chem_Series_Summary/` | Summary comparing the chemical series with the creature tests |

### C. Pre-registered paper series (`tests/C_preregistered_paper_series/`)

| Folder | What it tests |
|---|---|
| `study2_prereg_v2/` | Pre-registered Study 2: loop ablations and baseline agents (2,160 trials) |
| `test16-17_bigger_rerun_and_ablations/` | Bigger rerun of Study 2 plus single-pillar ablations |
| `test18-weloop/` | The we-loop: two creatures coupled to each other |
| `test19-parent-infant/` | Parent-infant ("staircase") loop |
| `test20-evolution-of-care/` | Can care for offspring evolve? |
| `test21-building-world/` | The building (niche-construction) world |
| `test22-foresight-building/` | Foresight in the building world |
| `test23-ambition-planning/` | Ambition and committed planning |
| `test24-self-model-confirm/` | Does the self-model lead replicate? |
| `test25-hard-world/` | The hard world: making the world hard enough to need the quiet pillars |
| `test26-different-brains/` | Different brains: an evolved neural network (Brain A) and a reinforcement learner (Brain B) |
| `test27-weloop-new-brains/` | The we-loop (Test 18) with the new brains |
| `test28-parent-infant-new-brains/` | The parent-infant loop (Test 19) with the new brains |
| `test29-evolution-of-care-new-brains/` | Evolution of care (Test 20) with the new brains |
| `loop-meter/` | The Loop Closure Index (LCI), one number for how closed a creature's loop is |
| `tests21-23-25-new-brains/` | Dec 23, 2026: Tests 21, 22, 23 and 25 rerun with the new brains (summary, plans, lock hashes, code, data, results) |
| `test34-pillar5-confirmatory/` | Dec 23, 2026: whole-life Pillar 5 memory, 12-seed confirmatory run; `pilots/` holds Pilots 1-3 |
| `test34b-pillar5-dissection/` | Dec 23, 2026: 2x2 split of whole-life memory into foraging memory and threat memory |
| `test36-multivillage-pilot/` | Dec 24, 2026: locked Test 36 Pilot in the multi-village world with a Central Bounty Oasis; whole-life memory WIN on 6 fresh seeds |
| `test36-confirmatory/` | Dec 24, 2026: Confirmatory Test 36, 12 fresh seeds, 17,280 creature-lives, zero parameter drift; CONFIRMED WIN, 4/4 Holm-corrected endpoints |
| `test37-foresight-pilot/` | Dec 26, 2026: locked Test 37 Pilot v1, internal low-energy warning plus local 3-hop episodic lookahead, 6 fresh seeds, 8,640 creature-lives; MIXED, 1/4 primary endpoints |
| `test37-foresight-pilot-v2/` | Dec 26, 2026: locked Test 37 Pilot v2, internal low-energy warning plus global self-recall homing, 6 fresh seeds, 8,640 creature-lives; FAIL / NULL, 0/4 primary endpoints; pre-registered NO-GO for Confirmatory Test 37 |

### Manuscript (`manuscripts/`)

`Living_Loop_Thesis_Manuscript_v7.md`, `.docx`, and `.pdf` (Version 7, December 26, 2026) are the current thesis manuscript, with the internal review change-log block removed from page 1 for submission. Manuscript v7 adds Section 5.21, the Test 37 Pilot v1 and v2 boundary findings, and keeps every Test 1-36 result from v6. `Living_Loop_Thesis_Manuscript_v6.md`, `.docx`, and `.pdf` are kept unchanged as the previous version. Earlier manuscript versions (v5 and before) are not in this repository. The manuscript is by James Earl Rogers IV, with Nori (AI research partner).

### Test 37: boundary test of predictive foresight and internal low-energy warnings (Dec 26, 2026)

Test 37 asked whether an internal low-energy warning ("stomach growl"), computed only from a creature's own battery and its own recent drain, plus foresight over the creature's own lived episodes, could lower the battery deaths that stayed near one third of lives in Confirmatory Test 36. Both pilots ran on the locked Test 36 five-village world (`code/t36_world.py` `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507`, byte-for-byte the Test 36 file). Each pilot used 3 arms (`p5_on` baseline, `p5_foresight_placebo` matched-compute scrambled placebo, `p5_foresight` treatment), 6 fresh seeds, and 8,640 creature-lives (2,880 per arm). The primary family was four two-sided Fisher exact tests with Holm correction; an endpoint passed only in the predicted direction, with Holm p < 0.05 and wins in at least 4 of 6 seeds.

| Pilot | Arm | Survival | Battery deaths | Damage deaths | Mean life steps |
|---|---|---:|---:|---:|---:|
| v1 (`37101–37106`) | `p5_on` | 43.65% | 33.58% | 22.36% | 291.24 |
| v1 | `p5_foresight_placebo` | 42.71% | 36.18% | 20.66% | 290.47 |
| v1 | `p5_foresight` | 44.83% | 32.36% | 22.33% | 293.71 |
| v2 (`37201–37206`) | `p5_on` | 43.33% | 33.40% | 22.81% | 288.21 |
| v2 | `p5_foresight_placebo` | 40.10% | 37.22% | 22.12% | 285.94 |
| v2 | `p5_foresight` | 41.53% | 34.58% | 23.12% | 287.76 |

| Pilot | Endpoint | Difference | Holm p | Seeds W/L/T | Result |
|---|---|---:|---:|---|---|
| v1 | P1a battery deaths: foresight vs `p5_on` | −1.22 pp | 0.6812 | 4/2/0 | Fail |
| v1 | P1b battery deaths: foresight vs placebo | −3.82 pp | 0.00989 | 5/1/0 | **Pass** |
| v1 | P2a survival: foresight vs `p5_on` | +1.18 pp | 0.6812 | 3/2/1 | Fail |
| v1 | P2b survival: foresight vs placebo | +2.12 pp | 0.3331 | 5/1/0 | Fail |
| v2 | P1a battery deaths: foresight vs `p5_on` | +1.18 pp (worse) | 0.5671 | 2/4/0 | Fail |
| v2 | P1b battery deaths: foresight vs placebo | −2.64 pp | 0.1575 | 4/2/0 | Fail |
| v2 | P2a survival: foresight vs `p5_on` | −1.81 pp (worse) | 0.5218 | 1/4/1 | Fail |
| v2 | P2b survival: foresight vs placebo | +1.42 pp | 0.5671 | 4/2/0 | Fail |

**Pilot v1: MIXED (1/4).** Real local 3-hop foresight beat the scrambled placebo on battery deaths, so the creature's own episodes carried real predictive content, but it did not beat `p5_on`. Its 9-tile local lookup changed only 2.71 actions per 500-step life.

**Pilot v2: FAIL / NULL (0/4).** Removing the 9-tile cap for global self-recall homing was nominally worse than `p5_on` on both survival and battery deaths. Because P1a failed, the pre-registered NO-GO gate applied and Confirmatory Test 37 was not run.

**Boundary finding.** Across the 17,280 pilot creature-lives, `p5_on` replicated the Confirmatory Test 36 baseline. 55.4% of `p5_on` battery deaths in Pilot v2 (533 of 962) occurred before step 100, and 44.0% of foresight creatures that died of an empty battery died with zero homing steps. The controller already steers to the nearest remembered food tile (`_remembered(FOOD)`); overriding it with an older, distant high-payoff episode raised late-life battery deaths (step 250 or later) from 169 to 223. The evidence points to early-life crowding, patch depletion and cooldown, and unsheltered wind drain (`WIND_DRAIN = 0.020` per step) as the conditions holding the battery-death level near one third.

Pre-run and post-run SHA-256 records are identical in both pilots:

| Pilot | Locked file | Pre-run = post-run SHA-256 |
|---|---|---|
| v1 | `PLAN.md` | `b48a9d459327769583707fcccca6affa96bb2a54620f3afa1bbca826928ba51e` |
| v1 | `code/t37_world.py` | `506073c83003a38e571a9405cb303eb78b8abc9b8762c8bed2756af58b6df901` |
| v1 | `code/t36_world.py` | `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507` |
| v1 | `code/t37_run.py` | `812bac63bcff1a76f2ec39237f2ae82e09e18691d01347bcdc86d11156a7ecff` |
| v2 | `PLAN.md` | `27f641a34f74de2764380a11647007324b2c51c91aa9a7a923baf206ac9d5d52` |
| v2 | `code/t37_v2_world.py` | `8ed360db9afb417aa3345c89b34611e1afa37640b3496a5a9247490e67a51caa` |
| v2 | `code/t36_world.py` | `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507` |
| v2 | `code/t37_v2_run.py` | `c62ddee354bb5aab319c74bf05e8e0c30f6f8785175e37690127c865a2cbfad7` |

Each Test 37 folder holds `PLAN.md`, `REPORT.md`, `PRE_RUN_SHA256.txt`, `POST_RUN_SHA256.txt`, the frozen `code/` (including the dependency modules), and `results/` (analysis JSON, per-creature and per-generation CSVs, run parameters, run log). The per-lineage `results/per_seed/` files are omitted because they are the same rows split by lineage and arm; the combined CSVs contain all of them.

**Confirmatory Test 36 confirmed win.** On 12 fresh seeds (`36201–36212`, 17,280 creature-lives) with zero parameter drift from the locked Test 36 Pilot world, whole-life Pillar 5 memory passed all 4/4 Holm-corrected primary endpoints. Locked plan hashes: Test 36 Pilot `PLAN.md` `6c2dec50e6eb5ae251e591e35a234cee7604cab0f386300593a026f5ce3ec998`; Confirmatory Test 36 `PLAN.md` `988259f2597597f07fcf0b7829400ddc7d5411199b7731c25f544d241a7bceb0`; shared `code/t36_world.py` `3b101adb5f9717e92defa808c91d6168ffefc5a9b5362f503d4744101491b507`.

### Starter kit (`starter-kit/`)

Added Dec 23, 2026. A mod-friendly copy of the locked Test 34b code, with `Living_Loop_Briefing_for_Josh.md` (goal, verified results, code map, and the compatibility rules for mods), `README.md`, and `smoke_test.sh` for a quick sanity run. Mods should subclass rather than edit the base files, add new sensor columns after column 41, and keep action IDs 0-6 and the output CSV column names, so results stay comparable with the locked runs.

## How to run

Python 3.11 or newer (the tests were run with Python 3.13). Install the dependencies:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Each test folder has its own `README.md` with the exact commands to rerun it, and usually a frozen copy of the code used in `code/`, the seeds in `data/seeds.json`, raw outputs, result tables, and charts.

A few per-test READMEs mention a local virtual environment at `../venv` or `../../tests16-17/venv`. Those environments are **not** included in this repository (they are just installed packages). Use the environment made from `requirements.txt` instead, and run `python` in place of `../venv/bin/python`.

Some scripts contain absolute paths from the machine they were run on (for example `/workspace/living-loop/...`), mainly in log lines and in an optional reproduction check in `run_study2.py`. The code itself is otherwise self-contained and uses relative paths.

## Pre-registration and hash method

For the pre-registered tests, the plan (`PLAN.md`, or `PREREGISTRATION.md` for Study 2) was written and saved **before** any of that test's main runs. Its SHA-256 hash was recorded in a small file next to it (`PLAN.sha256` or `PREREGISTRATION.sha256`). Later tests also froze the analysis code and trained brain models by recording their SHA-256 hashes in `CODE_HASHES*.txt`. If any byte of a plan or frozen file changed afterward, its hash would no longer match, so the match shows the plan was fixed in advance.

All plan files in this repository are byte-identical copies of the originals, so their hashes still match. To check them:

```bash
python verify_hashes.py
```

| Test folder | Plan file | Recorded SHA-256 |
|---|---|---|
| `study2_prereg_v2` | `PREREGISTRATION.md` | `a68f213edc585cf5f0a5de644adc0eba0263dd3afa2ec7b604173b3e5c528aec` |
| `test16-17_bigger_rerun_and_ablations` | `PLAN.md` | `bf8268acb168b0e8452572f89e545a0098cfb87010404a8f20ce188b9c8778bb` |
| `test18-weloop` | `PLAN.md` | `b61f1dba573e216bcc473a0e565771987115c6531e30cc769c2abb763a524dcf` |
| `test19-parent-infant` | `PLAN.md` | `0959a4fa20a8a131cf5ef17878fd5eb2fe397d0b4df9cde4611600afd2a8a1da` |
| `test20-evolution-of-care` | `PLAN.md` | `0949adb6c7281c0956ce21e35713a31497ff28e1eb3718e6e49661d8bc64c1a3` |
| `test21-building-world` | `PLAN.md` | `dfa3fc0b7951dfbb92e0b209e21549ce461d42ec6d9d15b8b2258c424f823cd9` |
| `test22-foresight-building` | `PLAN.md` | `28d70ab3a28228b10582b64ae78dc15816591959c5d5a3336345d17206b0fb87` |
| `test23-ambition-planning` | `PLAN.md` | `2dfa67ae2d71bf8ff518881f81562d68a81e3f50e9ab7c9a72a27b1d5b23647f` |
| `test24-self-model-confirm` | `PLAN.md` | `344a94f0d84802de690231109aae5ab748557927c8385ce263eca8907b69adfb` |
| `test25-hard-world` | `PLAN.md` | `4e56c379730038ea454f4465296a5c173840b1816e5f163aedad747c117d9a00` |
| `test26-different-brains` | `PLAN.md` | `fbf660c7a0a25418ff5eda6e1c97cc392ff7adbb63457469ad74b95ce8e34946` |
| `test27-weloop-new-brains` | `PLAN.md` | `324789442f8249729b9e93511bdd80dca09c927a3907137c63215a79b2340f11` |
| `test28-parent-infant-new-brains` | `PLAN.md` | `0cebebf8f0b7429399b3fdc2b335432c5b6f3b6d1f60a97b5ea504dde50034c9` |
| `test29-evolution-of-care-new-brains` | `PLAN.md` | `034ae8254d26b4edae0cfa2d52fc83acc05529482a19cf275f03725d9bd9e888` |
| `loop-meter` | `PLAN.md` | `bb76c91f660ef0d36da540af2a42d1fc1c4be8200a2323893300aa85b74c5233` |
| `test36-multivillage-pilot` | `PLAN.md` | `6c2dec50e6eb5ae251e591e35a234cee7604cab0f386300593a026f5ce3ec998` |
| `test36-confirmatory` | `PLAN.md` | `988259f2597597f07fcf0b7829400ddc7d5411199b7731c25f544d241a7bceb0` |
| `test37-foresight-pilot` | `PLAN.md` | `b48a9d459327769583707fcccca6affa96bb2a54620f3afa1bbca826928ba51e` |
| `test37-foresight-pilot-v2` | `PLAN.md` | `27f641a34f74de2764380a11647007324b2c51c91aa9a7a923baf206ac9d5d52` |

The statistics used throughout are Wilson 95% confidence intervals and two-sided Fisher exact tests with Holm correction for multiple comparisons. Later tests also use pilot runs for calibration and power analyses, both labeled in their folders.

## What is not included

- Python virtual environments (`venv/`) and `__pycache__/` folders.
- `.tar.gz` archives of code and data that were made for uploading. Every file inside them is already present, unchanged, as a normal file in this repository.
- Manuscript versions earlier than v6, cover letters, and essays. Manuscripts v6 and v7 are in `manuscripts/`.

## License

MIT License, copyright 2026 James Earl Rogers IV. See [LICENSE](LICENSE).
