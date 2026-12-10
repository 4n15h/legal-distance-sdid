# code/

Cleaning scripts. They read `data/raw/` and write `data/processed/`. Run them in order from the repo root,
or run `bash run_all.sh`.

| Script | Reads | Writes |
|---|---|---|
| `01_build_panel_1999_2020.py` | `data/raw/cdc_wonder/Underlying Cause of Death, 1999-2020.csv` | `panel_firearm_1999_2020.csv`, `checks_1999_2020.csv`, `coverage_1999_2020.csv`, `wonder_query_footer_1999_2020.txt` |
| `02_build_panel_1979_2020.py` | q1–q5 in `data/raw/cdc_wonder/` and the output of `01` | `panel_1979_2020_by_intent.csv`, `completeness_by_outcome.csv`, `break_check.csv` |

Each script checks its own output (complete state-year grid, recomputed rates match WONDER, counts agree across
pulls). The results are written to the check files, so a failed check shows up in `data/processed/`.
No randomness is used, so no seeds are needed.
