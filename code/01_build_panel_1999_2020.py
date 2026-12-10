"""Build and check the state-by-year firearm-death panel, 1999-2020, from the raw CDC WONDER export.

Input : data/raw/cdc_wonder/Underlying Cause of Death, 1999-2020.csv   (raw export, never edited)
Output: data/processed/panel_firearm_1999_2020.csv    one row per state-year (51 units x 22 years)
        data/processed/checks_1999_2020.csv           every check, its result, pass/FLAG
        data/processed/coverage_1999_2020.csv         state x year matrix of death counts
        data/processed/wonder_query_footer_1999_2020.txt   WONDER query settings + caveats, copied from the export

Variables: rate = deaths / population * 100,000 (crude rate, recomputed and checked against WONDER's);
           lr = natural log of rate.
Run from the repo root:  python3 code/01_build_panel_1999_2020.py
"""
import hashlib, io
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "cdc_wonder" / "Underlying Cause of Death, 1999-2020.csv"
OUT = ROOT / "data" / "processed"; OUT.mkdir(parents=True, exist_ok=True)

text = RAW.read_text(encoding="utf-8")
sha = hashlib.sha256(RAW.read_bytes()).hexdigest()

# ---- split data block from the WONDER footer (footer starts at the first '"---"' line) ----
lines = text.splitlines()
cut = next(i for i, l in enumerate(lines) if l.strip() == '"---"')
(OUT / "wonder_query_footer_1999_2020.txt").write_text("\n".join(lines[cut:]) + "\n")
raw = pd.read_csv(io.StringIO("\n".join(lines[:cut])), dtype=str)

totals = raw[raw.Notes.fillna("") == "Total"]
d = raw[raw.Notes.isna()].drop(columns="Notes").copy()
checks = []
def chk(name, value, ok, note=""):
    checks.append(dict(check=name, result=value, status="pass" if ok else "FLAG", note=note))

# ---- parse; never coerce silently ----
d["Year"] = pd.to_numeric(d.Year, errors="coerce")
for c in ["Deaths", "Population", "Crude Rate"]:
    d[c + "_raw"] = d[c]
    d[c] = pd.to_numeric(d[c], errors="coerce")
nonnum = {c: int(d[c].isna().sum()) for c in ["Deaths", "Population"]}
flags = d["Crude Rate_raw"][d["Crude Rate"].isna()].unique().tolist()  # e.g. 'Unreliable', 'Suppressed'
chk("non-numeric Deaths / Population cells", nonnum, sum(nonnum.values()) == 0)
chk("Crude Rate cells marked by WONDER (Unreliable/Suppressed/etc.)", int(d["Crude Rate"].isna().sum()),
    d["Crude Rate"].isna().sum() == 0, f"values seen: {flags}")

# ---- coverage ----
states, years = sorted(d.State.unique()), sorted(d.Year.unique())
chk("units", len(states), len(states) == 51, "50 states + DC expected")
chk("years", f"{min(years)}-{max(years)} ({len(years)})", years == list(range(1999, 2021)))
dup = int(d.duplicated(["State", "Year"]).sum())
chk("duplicate state-years", dup, dup == 0)
grid = pd.MultiIndex.from_product([states, years], names=["State", "Year"])
missing = grid.difference(d.set_index(["State", "Year"]).index)
chk("state-years missing from the grid", len(missing), len(missing) == 0,
    "export used 'Show Suppressed: False' and 'Show Zero Values: False', so a suppressed or zero cell would be a MISSING ROW, "
    "not a marked cell; this grid check is what catches it")

# ---- counts ----
w = d[d.Year <= 2019]
small = w.nsmallest(5, "Deaths")[["State", "Year", "Deaths"]].values.tolist()
chk("minimum deaths in a state-year, 1999-2019", int(w.Deaths.min()), w.Deaths.min() >= 20,
    f"5 smallest: {small}. WONDER flags rates on <20 deaths as unreliable and suppresses 1-9")
chk("state-years with <20 deaths, 1999-2019", int((w.Deaths < 20).sum()), (w.Deaths < 20).sum() == 0)
chk("state-years with <50 deaths, 1999-2019", int((w.Deaths < 50).sum()), True,
    "informational: small counts = noisy log rate (Poisson sd of log rate ~ 1/sqrt(deaths))")

# ---- rate ----
d["rate"] = d.Deaths / d.Population * 1e5
diff = (d.rate - d["Crude Rate"]).abs().max()
chk("recomputed rate vs WONDER Crude Rate (max abs diff per 100k)", f"{diff:.2e}", diff < 1e-6)
d["lr"] = np.log(d.rate)

# ---- population ----
d = d.sort_values(["State", "Year"])
d["pop_change"] = d.groupby("State").Population.pct_change()
big = d.loc[d.pop_change.abs() > 0.04, ["State", "Year", "pop_change"]]
chk("year-over-year population changes > 4%", len(big), len(big) == 0,
    "; ".join(f"{s} {y}: {p:+.1%}" for s, y, p in big.values))
chk("population source seams", "2000 & 2010 = April 1 Census counts; other years July 1 estimates", True,
    "per WONDER caveat 5; small seam, absorbed by SDID year effects since it hits all states the same year")

# ---- totals in the export agree with the rows ----
tot = totals[totals.State.notna()].copy()
tot["Deaths"] = pd.to_numeric(tot.Deaths)
mism = (d.groupby("State").Deaths.sum() - tot.set_index("State").Deaths).abs().max()
chk("state rows sum to WONDER state totals", int(mism), mism == 0)
nat = pd.to_numeric(totals[totals.State.isna()].Deaths).iloc[0]
chk("all rows sum to WONDER national total", f"{int(d.Deaths.sum())} vs {int(nat)}", d.Deaths.sum() == nat)
nat_y = d.groupby("Year").Deaths.sum()
chk("US firearm deaths 2019 / 2020", f"{nat_y[2019]} / {nat_y[2020]}", True,
    "compare to NCHS published totals (39,707 / 45,222)")

# ---- known CDC data-quality caveats ----
chk("CDC R99 caveats touching the window", "GA 2008-09, NJ 2009, CA 2000-01", True,
    "ill-defined-cause coding may move a few firearm deaths out of the count; listed in WONDER caveats 2-4")

# ---- save ----
d["State Code"] = d["State Code"].str.zfill(2)
keep = ["State", "State Code", "Year", "Deaths", "Population", "rate", "lr"]
d[keep].to_csv(OUT / "panel_firearm_1999_2020.csv", index=False)
d.pivot(index="State", columns="Year", values="Deaths").to_csv(OUT / "coverage_1999_2020.csv")
c = pd.DataFrame(checks)
c.loc[len(c)] = dict(check="raw file sha256", result=sha, status="info", note=str(RAW.name))
c.to_csv(OUT / "checks_1999_2020.csv", index=False)
pd.set_option("display.max_colwidth", 90); pd.set_option("display.width", 220)
print(c.to_string(index=False))
