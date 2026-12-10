# Living Loop

A small 2D software creature built to test James Earl Rogers IV’s thesis: **life is a loop, not a part.** Paper: [PhilArchive](https://philarchive.org/rec/ROGDCA-3).

**Start here:** [00_Summary/SUMMARY_FOR_JOSH.md](00_Summary/SUMMARY_FOR_JOSH.md)

| Folder | What’s in it |
|---|---|
| `00_Summary` | One-page brief, build plan, and the key charts |
| `01_Stage1_Baseline_Personalities` | Do different dials grow different personalities? |
| `02_OpenLoop_Test` | What happens if you cut UPDATE, or script the acts? |
| `03_SixPillar_SelfModel_Test` | All six pillars, then cut feelings or the self-model |
| `04_HarshWorld_Relearn_Agency` | A changing world: moving chargers, weakening body, shoves |
| `05_SurvivableWorld_Relearn` | A milder changing world, so feelings and the self-model have room |
| `code` | The current simulator (`living_loop.py`, `self_model.py`) |
| `CHANGELOG.md` | What changed, in order |

Each numbered test folder has a frozen copy of the exact code used, the raw JSON, the chart, and a short README with the real numbers and a verdict.

To rerun the latest test (writes into `05_SurvivableWorld_Relearn/`):

```bash
python code/living_loop.py
```

Needs numpy and matplotlib.
