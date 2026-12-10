"""Build and check a 1979-2020 state-year panel of firearm deaths by intent from five CDC WONDER pulls.

Inputs (data/raw/cdc_wonder/; q1-q4 grouped by State x Year x Injury Intent, zero and suppressed rows shown):
  q1 Compressed Mortality 1979-1998 firearm | q2 CMF 1979-1998 all mechanisms
  q3 UCD 1999-2020 firearm                 | q4 UCD 1999-2020 all mechanisms
  q5 CMF 1979-1998 firearm, State x Year only (no suppressed cells)
  plus data/processed/panel_firearm_1999_2020.csv from 01 (firearm, all intents, 1999-2020)

Variables:
  fa_total   firearm deaths, all intents. 1999-2020: from 01 (exact). 1979-1998: q5 total (exact).
             fa_total_lo / _hi bound the sum over intents when intent cells are suppressed (each = 1 to 9 deaths).
  fa_hom, fa_sui        firearm homicide / suicide (missing if WONDER suppressed the cell)
  nfa_hom, nfa_sui      non-firearm = all mechanisms minus firearm (missing if either is suppressed)
                        DO NOT PUBLISH nfa_*: the subtraction can reveal a suppressed cell (WONDER terms).

Outputs: data/processed/panel_1979_2020_by_intent.csv, completeness_by_outcome.csv, break_check.csv
Run from the repo root (after 01):  python3 code/02_build_panel_1979_2020.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "cdc_wonder"
OUT = ROOT / "data" / "processed"


def load(name):
    d = pd.read_csv(RAW / name, dtype=str)
    d = d[d.Notes.isna() & d.State.notna()].copy()
    d["Year"] = d.Year.astype(int)
    d["intent"] = d["Injury Intent"].str.strip()
    d["supp"] = d.Deaths.eq("Suppressed")
    d["n"] = pd.to_numeric(d.Deaths, errors="coerce")
    d["pop"] = pd.to_numeric(d.Population, errors="coerce")
    return d[["State", "Year", "intent", "n", "supp", "pop"]]


fa = pd.concat([load("q1_cmf_firearm_by_intent_1979_1998.csv"), load("q3_ucd_firearm_by_intent_1999_2020.csv")])
al = pd.concat([load("q2_cmf_allmech_by_intent_1979_1998.csv"), load("q4_ucd_allmech_by_intent_1999_2020.csv")])
for d in (fa, al):
    assert not d.duplicated(["State", "Year", "intent"]).any()
    assert d.State.nunique() == 51 and set(d.Year) == set(range(1979, 2021))

pop = al.groupby(["State", "Year"])["pop"].max()  # population is repeated on every intent row
rows = []
for (s, y), g in fa.groupby(["State", "Year"]):
    gi = g.set_index("intent"); ai = al[(al.State == s) & (al.Year == y)].set_index("intent")
    k = int(gi.supp.sum()); base = gi.n.sum()
    rec = dict(State=s, Year=y, pop=pop[(s, y)], fa_total_lo=base + k, fa_total_hi=base + 9 * k, fa_total_supp_cells=k)
    for lab, it in [("hom", "Homicide"), ("sui", "Suicide")]:
        f, a = gi.loc[it], ai.loc[it]
        rec[f"fa_{lab}"] = np.nan if f.supp else f.n
        rec[f"nfa_{lab}"] = np.nan if (f.supp or a.supp) else a.n - f.n
    rows.append(rec)
P = pd.DataFrame(rows)

old = pd.read_csv(OUT / "panel_firearm_1999_2020.csv")[["State", "Year", "Deaths"]]  # from 01
P = P.merge(old.rename(columns={"Deaths": "fa_total_allintent_pull"}), on=["State", "Year"], how="left")
q5 = pd.read_csv(RAW / "q5_cmf_firearm_total_1979_1998.csv", dtype=str)
q5 = q5[q5.Notes.isna() & q5.State.notna()].assign(Year=lambda x: x.Year.astype(int))
assert len(q5) == 1020 and not q5.Deaths.eq("Suppressed").any()
q5["q5_total"] = q5.Deaths.astype(int)
P = P.merge(q5[["State", "Year", "q5_total"]], on=["State", "Year"], how="left")
late = P.Year >= 1999
inr = (P.q5_total >= P.fa_total_lo) & (P.q5_total <= P.fa_total_hi)
print(f"1979-1998: q5 total inside the intent-sum range in {inr[~late].sum()} of {(~late).sum()} state-years;"
      f" exact match where no cell suppressed: {(P.q5_total == P.fa_total_lo)[~late & (P.fa_total_supp_cells == 0)].mean():.3f}")
P["fa_total"] = np.where(late, P.fa_total_allintent_pull, P.q5_total)
P["fa_total_exact"] = P.fa_total.notna()
P.to_csv(OUT / "panel_1979_2020_by_intent.csv", index=False)

# --- checks ---------------------------------------------------------------------------------------------
print("1999-2020: earlier all-intent pull vs. sum of intents in q3 (where no intent cell is suppressed)")
m = P[late & (P.fa_total_supp_cells == 0)]
print(f"  state-years compared {len(m)}, exact matches {(m.fa_total_lo == m.fa_total_allintent_pull).sum()}")
mm = P[late & (P.fa_total_supp_cells > 0)]
ok = (mm.fa_total_allintent_pull >= mm.fa_total_lo) & (mm.fa_total_allintent_pull <= mm.fa_total_hi)
print(f"  with suppressed cells: {len(mm)}, all-intent total inside [lo, hi] in {ok.sum()}")

e = P[~late]
w = (e.fa_total_hi - e.fa_total_lo) / e.fa_total
print(f"1979-1998 total firearm: {int((e.fa_total_supp_cells > 0).sum())} of {len(e)} state-years have a range;"
      f" width as share of value median {w[w > 0].median():.3f}, max {w.max():.3f}")
print("  widest ranges:"); print(e.assign(w=w).nlargest(5, "w")[["State", "Year", "fa_total_lo", "fa_total_hi", "w"]].to_string(index=False))

OUTC = ["fa_total", "fa_hom", "fa_sui", "nfa_hom", "nfa_sui"]
comp = []
for o in OUTC:
    ok = P.assign(ok=P.fa_total_exact if o == "fa_total" else P[o].notna())
    for a, b in [(1979, 2019), (1999, 2019)]:
        x = ok[ok.Year.between(a, b)].groupby("State").ok.all()
        comp.append(dict(outcome=o, years=f"{a}-{b}", complete_states=int(x.sum()),
                         incomplete="; ".join(x[~x].index)))
C = pd.DataFrame(comp); C.to_csv(OUT / "completeness_by_outcome.csv", index=False)
print("\nstates with an exact count in every year:"); print(C.to_string(index=False))

nat = P.groupby("Year")[["fa_total", "fa_hom", "fa_sui"]].sum(min_count=1)
natpop = P.groupby("Year")["pop"].sum()
B = (nat.div(natpop, axis=0) * 1e5).loc[1995:2003].round(2)
B.to_csv(OUT / "break_check.csv")
print("\nnational rates per 100k around the 1999 coding change (hom/sui sum only unsuppressed cells):"); print(B.to_string())
