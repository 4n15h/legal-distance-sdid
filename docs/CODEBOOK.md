# Codebook

Unit of observation: **state-year** (50 states + District of Columbia). All files in `data/processed/` are built by
`code/` from the raw exports in `data/raw/`; run `bash run_all.sh` to rebuild them.

## 1. `panel_firearm_1999_2020.csv` — firearm deaths, all intents, 1999–2020
Built by `code/01_build_panel_1999_2020.py` from `Underlying Cause of Death, 1999-2020.csv`. 1,122 rows (51 × 22).

| Variable | Data type | Variable type | Units / coding | Range | Missing |
|---|---|---|---|---|---|
| `State` | string | identifier | state name | 51 values | none |
| `State Code` | string | identifier | 2-digit FIPS code (zero-padded) | 01–56 | none |
| `Year` | integer | time index | calendar year of death | 1999–2020 | none |
| `Deaths` | integer | count | firearm deaths, all intents (ICD-10) | 28–4,164 (mean 657) | none |
| `Population` | integer | count | residents, bridged-race estimate | 491,780–39,557,045 | none |
| `rate` | float | continuous | `Deaths / Population × 100,000` (crude rate; matches WONDER's to < 1e-6) | 2.17–34.02 (mean 11.94) | none |
| `lr` | float | continuous | natural log of `rate` | 0.77–3.53 | none |

Notes: no WONDER-suppressed or "unreliable" cells (every state-year has ≥ 20 deaths). Rates are **crude**, not
age-adjusted. An age-adjusted rate (the usual outcome in the gun-policy literature) needs a new WONDER pull; when
added it will be a new column, and this file will be versioned.

## 2. `panel_1979_2020_by_intent.csv` — firearm deaths by intent, 1979–2020 (not published; rebuilt by code)
Built by `code/02_build_panel_1979_2020.py` from q1–q5 plus file 1. 2,142 rows (51 × 42).
1979–1998 is ICD-9 (Compressed Mortality); 1999–2020 is ICD-10 (Underlying Cause of Death).

| Variable | Data type | Variable type | Units / coding | Missing |
|---|---|---|---|---|
| `State`, `Year` | string, integer | identifier, time index | as above; 1979–2020 | none |
| `pop` | integer | count | residents | none |
| `fa_total` | float (whole numbers) | count | firearm deaths, all intents. 1999–2020 from file 1; 1979–1998 from q5. Both exact | none |
| `fa_total_exact` | boolean | binary | `fa_total` is an exact count | always True |
| `fa_total_lo`, `fa_total_hi` | float | count | lower/upper bound on the sum over intents (each suppressed intent cell counts as 1 to 9) | none |
| `fa_total_supp_cells` | integer | count | number of suppressed intent cells in the state-year | none |
| `fa_total_allintent_pull` | float | count | all-intent count from file 1 | NA for 1979–1998 |
| `q5_total` | float | count | all-intent count from q5 | NA for 1999–2020 |
| `fa_hom` | float | count | firearm homicide deaths | NA when suppressed (132 of 2,142) |
| `fa_sui` | float | count | firearm suicide deaths | NA when suppressed (10 of 2,142) |
| `nfa_hom`, `nfa_sui` | float | count | non-firearm homicide / suicide = all mechanisms − firearm | NA when either input is suppressed (133 / 10) |

**Missing-data rule.** Suppressed cells are left missing; nothing is imputed. A state counts as having a complete series
for an outcome only if every year has an exact count (`completeness_by_outcome.csv`). 1979–2019: total firearm complete
for all 51; firearm suicide 50 (not DC); firearm homicide 42 (not DE, HI, ME, MT, NH, ND, SD, VT, WY).

## 3. Check files
| File | Contents |
|---|---|
| `checks_1999_2020.csv` | each check on file 1: name, result, `pass` / `FLAG` / `info`, note (includes raw-file sha256) |
| `coverage_1999_2020.csv` | state × year matrix of `Deaths` |
| `wonder_query_footer_1999_2020.txt` | WONDER footer: query settings and caveats |
| `completeness_by_outcome.csv` | per outcome and period: number of states with a complete series, and which are not |
| `break_check.csv` | national firearm, firearm homicide and suicide rates per 100k, 1995–2003 (ICD-9/10 seam) |

The one `FLAG` in `checks_1999_2020.csv` (population changes > 4%: LA 2006, NV 2001, NV 2004) is a real population
change, not a data error.

## 4. Law data (raw, not included) — fields used from RAND v6.0, sheet `Database`
| Field | Use |
|---|---|
| `Law ID` | record identifier |
| `State` | state name; matches the WONDER names exactly (51 = 51) |
| `Law Class`, `Law Class Subtype` | which kind of law (20 classes) |
| `Effective Date Year` (and month, day) | first year in force |
| `Supersession Date Year` | year replaced; in force in year y if effective ≤ y < supersession |
| `Type of Change` | Implement / Modify / Repeal (repeal = law absent) |
| `Effect` | Restrictive / Permissive relative to the previous law |
| `Handguns or Long Guns` | which firearms the law covers |
| `Age for Minimum Age Laws`, `Length of Waiting Period (days, handguns)` | numeric details of those laws |

Rows whose subtype is federal are identical across states and are dropped when comparing states.

## 5. References
- Centers for Disease Control and Prevention, National Center for Health Statistics. *Underlying Cause of Death
  1999–2020* on CDC WONDER Online Database. https://wonder.cdc.gov/ucd-icd10.html
- Centers for Disease Control and Prevention, National Center for Health Statistics. *Compressed Mortality File
  1979–1998* on CDC WONDER Online Database. https://wonder.cdc.gov/cmf-icd9.html
- National Center for Health Statistics. ICD-9 to ICD-10 comparability ratios.
  https://www.cdc.gov/nchs/hus/sources-definitions/comparability-ratio.htm
- RAND Corporation (2026). *State Firearm Law Database*, version 6.0 (TL-A243-2-v4).
  https://www.rand.org/pubs/tools/TLA243-2-v4.html
