# Data repository: How Differences in Law Shape the Accuracy of Policy Evaluation

Data for an undergraduate honors thesis (DATA H195A, UC Berkeley; advisor: Diag Davenport) on whether legal
differences between a state and its synthetic comparison predict error in Synthetic Difference-in-Differences estimates.
This repository holds the **data, the code that cleans it, and its documentation**.

## Layout

```
data/
  raw/cdc_wonder/        CDC WONDER exports, unedited (included)
  raw/rand_firearm/      RAND State Firearm Law Database v6.0 (NOT included: download, see README inside)
  processed/             panels built by code/ (rebuilt by run_all.sh)
code/
  01_build_panel_1999_2020.py   firearm deaths, all intents, 1999-2020, with 17 data checks
  02_build_panel_1979_2020.py   firearm deaths by intent, 1979-2020 (ICD-9 + ICD-10), with checks
docs/
  DATA_SOURCES.md        where each dataset comes from, exact WONDER query settings, terms of use
  CODEBOOK.md            every variable: type, units, range, missing-data rules
environment/requirements.txt   pinned package versions (setup steps in environment/README.md)
run_all.sh               rebuilds data/processed/ from data/raw/
```

Each folder has its own README.md describing its files.

## Rebuild the processed data
Python 3.9 with `pip install -r environment/requirements.txt`, then from the repo root:
```bash
bash run_all.sh
```
Takes a few seconds. The RAND law database is not needed for this step.

## What is and isn't included

| Data | Included? | Why |
|---|---|---|
| CDC WONDER exports (raw) | Yes | Public; exported with WONDER's suppression of 1–9 deaths intact |
| Processed 1999–2020 panel, checks, completeness tables | Yes | Built only from WONDER totals (all ≥ 28 deaths) |
| Processed 1979–2020 panel by intent | No (rebuilt by code) | Its non-firearm columns are differences of two counts and could reveal a suppressed cell |
| RAND State Firearm Law Database v6.0 | No | RAND prohibits reposting; download link in `data/raw/rand_firearm/README.md` |

Full source details and terms: `docs/DATA_SOURCES.md`.

## License
Code: MIT (`LICENSE`). Data files keep their original sources' terms.
