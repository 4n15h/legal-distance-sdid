# data/raw/cdc_wonder/

CDC WONDER exports, exactly as downloaded. **Never edit these files.** Every cleaning step happens in `code/`.
Each file ends with WONDER's footer, which lists the query settings and caveats.

| File | Contents |
|---|---|
| `Underlying Cause of Death, 1999-2020.csv` | firearm deaths, population and crude rate by state and year, 1999–2020 (ICD-10) |
| `q1_cmf_firearm_by_intent_1979_1998.csv` | firearm deaths by state, year and intent, 1979–1998 (ICD-9) |
| `q2_cmf_allmech_by_intent_1979_1998.csv` | deaths from all mechanisms by state, year and intent, 1979–1998 |
| `q3_ucd_firearm_by_intent_1999_2020.csv` | firearm deaths by state, year and intent, 1999–2020 |
| `q4_ucd_allmech_by_intent_1999_2020.csv` | deaths from all mechanisms by state, year and intent, 1999–2020 |
| `q5_cmf_firearm_total_1979_1998.csv` | firearm deaths by state and year, 1979–1998, to cross-check q1 |

The exact query settings, ICD codes and WONDER terms of use are in `docs/DATA_SOURCES.md`.
Counts of 1–9 deaths are suppressed by WONDER and appear as "Suppressed".
