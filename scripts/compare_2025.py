"""Compare the 2025 Tableau extracts (data/raw/old_tableau/) with this rebuild, 100% measure.

The extracts come from the four Tableau Public workbooks
(public.tableau.com/workbooks/<name>.twb), read from their .hyper files.
"""
import pandas as pd

R = "data/raw/old_tableau/"
TRI = {"–": "Divided", "R": "Republican", "D": "Democratic"}

o = pd.read_csv(R + "SAIPEandSNAP_state_output.csv", dtype={"State FIPS Code": str})
o["fips"] = o["State FIPS Code"].str.zfill(2)
n = pd.read_csv("data/processed/coverage_state.csv", dtype={"fips": str})
s = o.merge(n, left_on=["fips", "Year"], right_on=["fips", "year"], how="left", validate="1:1")
assert s.cov100.notna().all()
s["d"] = (s.cov100 - s["SNAP / Poverty"]) * 100
print(f"States: {len(s)} state-years, {s.Year.min()}-{s.Year.max()}")
print(f"  poverty counts differ: {(s.pov100 != s['Poverty Estimate, All Ages']).sum()}")
print(f"  coverage differs by 0.1 pt or more: {(s.d.abs() >= 0.1).sum()} (by year: {s[s.d.abs() >= 0.1].Year.value_counts().sort_index().to_dict()})")
print(s[s.d.abs() >= 1][["NAME", "Year", "SNAP / Poverty", "cov100", "d"]].round(3).to_string(index=False))
t = s[s["Trifecta Party"].map(TRI) != s.trifecta]
print(f"  trifecta differs: {len(t)}")
print(t[["NAME", "Year", "Trifecta Party", "trifecta"]].sort_values(["NAME", "Year"]).to_string(index=False))
oldpop = s["SNAP Participation Persons"] / s["SNAP Percent"]
print(f"  2025 SNAP-percent denominator vs Census July 1 population: median {((oldpop / s['pop'] - 1) * 100).median():.1f}%")

o = pd.read_csv(R + "SAIPEandSNAP_county.csv", dtype={"5-digit FIPS code": str}, low_memory=False)
o["fips"] = o["5-digit FIPS code"].str.zfill(5)
n = pd.read_csv("data/processed/coverage_county.csv", dtype={"fips": str, "st": str})
c = o.merge(n, left_on=["fips", "Year"], right_on=["fips", "year"], how="left", validate="1:1")
print(f"\nCounties: {len(c)} county-years, {c.Year.min()}-{c.Year.max()}; DC in rebuild only")
print(f"  poverty counts differ: {(c.pov100.fillna(-1) != c['Poverty Estimate, All Ages'].fillna(-1)).sum()}")
print(f"  July SNAP differs: {(c.snap_july.fillna(-1) != c['People receiving SNAP'].fillna(-1)).sum()} "
      "(blank in 2025, filled by the county code fix)")
c["d"] = (c.cov100 - c["SNAP / Poverty"]) * 100
a = c.d.abs()
print(f"  coverage, scaled vs 2025 July-only: median {a.median():.1f} pts, 90th pct {a.quantile(.9):.1f}, "
      f"10+ pts: {(a >= 10).sum()}")
g = c.assign(old=c["SNAP / Poverty"] < 1, new=c.cov100 < 1).groupby("Year")[["old", "new"]].sum()
g["diff"] = g.new - g.old
print("  counties under 100%:\n" + g.to_string())
r = c.groupby(["st", "Year"]).rake.first()
print("  state-years where scaling moves every county 15% or more:\n" + r[(r - 1).abs() >= 0.15].round(3).to_string())
