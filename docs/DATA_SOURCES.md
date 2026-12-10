# Data sources

## 1. CDC WONDER mortality (outcomes and population) — included in `data/raw/cdc_wonder/`

All files are exactly as exported from CDC WONDER (https://wonder.cdc.gov) by the project author, who accepted the
WONDER data-use terms. Each export ends with WONDER's footer (query settings and caveats).

| File | Database | Years | Injury mechanism | Grouped by |
|---|---|---|---|---|
| `Underlying Cause of Death, 1999-2020.csv` | Underlying Cause of Death 1999–2020 (ICD-10), https://wonder.cdc.gov/ucd-icd10.html | 1999–2020 | Firearm | State, Year |
| `q1_cmf_firearm_by_intent_1979_1998.csv` | Compressed Mortality 1979–1998 (ICD-9), https://wonder.cdc.gov/cmf-icd9.html | 1979–1998 | Firearm | State, Year, Injury Intent |
| `q2_cmf_allmech_by_intent_1979_1998.csv` | same | 1979–1998 | All mechanisms | State, Year, Injury Intent |
| `q3_ucd_firearm_by_intent_1999_2020.csv` | Underlying Cause of Death 1999–2020 | 1999–2020 | Firearm | State, Year, Injury Intent |
| `q4_ucd_allmech_by_intent_1999_2020.csv` | same | 1999–2020 | All mechanisms | State, Year, Injury Intent |
| `q5_cmf_firearm_total_1979_1998.csv` | Compressed Mortality 1979–1998 | 1979–1998 | Firearm | State, Year |

**Query settings.** All ages, sexes and races; output Deaths, Population, Crude Rate (per 100,000).
- 1999–2020 all-intent file: Show Totals = True, Show Zero Values = False, Show Suppressed = False, default
  intercensal populations for 2001–2009; queried Nov 23, 2026. Its raw-file sha256 is recorded in
  `data/processed/checks_1999_2020.csv`. Because suppressed/zero cells are *missing rows* under these settings,
  `01` checks completeness against the full 51 × 22 grid (complete: no missing state-years).
- q1–q5: zero and suppressed rows shown; queried Dec 3–4, 2026.

**Definitions.**
- Firearm (ICD-10, 1999+): WONDER injury mechanism "Firearm", per the NCHS external-cause matrix
  (U01.4, W32–W34, X72–X74, X93–X95, Y22–Y24, Y35.0).
- Firearm (ICD-9, 1979–1998): E922 unintentional, E955.0–.4 suicide, E965.0–.4 homicide, E985.0–.4 undetermined,
  E970 legal intervention.
- The ICD-9 → ICD-10 change in 1999 has an NCHS comparability ratio of 1.0012 for firearm injury
  (https://www.cdc.gov/nchs/hus/sources-definitions/comparability-ratio.htm). No visible break in the national rate
  (`data/processed/break_check.csv`).
- Population: Census/NCHS bridged-race estimates; 2000 and 2010 are April 1 census counts, other years July 1 estimates.

**Terms of use** (https://wonder.cdc.gov/datause.html): use for statistical reporting only; do not publish counts or rates
based on 9 or fewer deaths; do not attempt to identify individuals. State-year firearm totals are all ≥ 28 deaths.
Intent-level cells are suppressed by WONDER when 1–9.

**Known CDC caveats.** Ill-defined-cause (R99) coding issues in GA 2008–09, NJ 2009 and CA 2000–01 (WONDER caveats).
Real population jumps over 4% (flagged in the checks file, not errors): Louisiana 2006 (Hurricane Katrina), Nevada 2001/2004.

## 2. RAND State Firearm Law Database v6.0 (law data) — NOT included
- RAND Corporation (Jan 2026), tool TL-A243-2-v4, https://www.rand.org/pubs/tools/TLA243-2-v4.html.
- 1,902 law records, 50 states + DC, 1979 onward, 20 law classes; effective and supersession dates, statutory citation,
  statute excerpt.
- Terms: noncommercial use; posting online without permission is prohibited; linking is encouraged.
