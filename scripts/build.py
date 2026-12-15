"""Join SNAP, SAIPE, ACS ratios, trifectas and policy into the two analysis tables.
coverage_130 = SNAP persons / (SAIPE people under 100% x ACS ratio of people under 130% to under 100%)
coverage_100 = SNAP persons / SAIPE people under 100%   (the 2025 post's measure, kept for tie-back)"""
import pandas as pd, numpy as np
from common import RAW, PROC, STATES

def fail_if(cond, msg):
    if cond: raise SystemExit("BUILD FAILED: " + msg)

# ---------- SNAP, state calendar-year averages
m = pd.read_csv(PROC / "snap_state_monthly.csv", parse_dates=["month"], dtype={"fips": str})
m["year"] = m.month.dt.year
# January and February 2019: benefits for February were issued early, in January, during the
# shutdown, and FNS footnotes both months. The February person count (7.4 million nationally) is an
# artifact and January's (40.6 million, against 38.6 million in December) is inflated.
# 2019 is averaged over the other 10 months.
m = m[~m.month.isin(pd.to_datetime(["2019-01-01", "2019-02-01"]))]
g = m.dropna(subset=["persons"]).groupby(["fips", "year"]).persons.agg(["mean", "count"])
need = np.where(g.index.get_level_values("year") == 2019, 10, 12)
snap = g[g["count"] == need]["mean"].rename("snap").reset_index()

# ---------- SAIPE
def saipe(path, county):
    s = pd.read_csv(path, dtype={"state": str, "county": str})
    s["fips"] = s.state + (s.county if county else "")
    s = s.rename(columns={"time": "year", "SAEPOVALL_PT": "pov100", "SAEPOVALL_LB90": "pov100_lb",
                          "SAEPOVALL_UB90": "pov100_ub", "SAEPOVRTALL_PT": "pov_rate"})
    for c in ["pov100", "pov100_lb", "pov100_ub", "pov_rate"]: s[c] = pd.to_numeric(s[c], errors="coerce")
    return s[["fips", "NAME", "year", "pov100", "pov100_lb", "pov100_ub", "pov_rate"]]
sp_state = saipe(RAW / "saipe_state.csv", False)
sp_county = saipe(RAW / "saipe_county.csv", True)

# ---------- ACS ratios
def bins_1yr(a):
    b = {i: a[f"B17002_{i:03d}E"].astype(float) for i in range(1, 14)}
    u100 = b[2] + b[3] + b[4]; u125 = u100 + b[5]
    return u100, u125 + b[6] / 5, u125 + b[6] + b[7] + b[8] + b[9]
def bins_5yr(a):
    b = {i: a[f"C17002_{i:03d}E"].astype(float) for i in range(1, 9)}
    u100 = b[2] + b[3]; u125 = u100 + b[4]
    return u100, u125 + b[5] / 5, u125 + b[5] + b[6] + b[7]

a1 = pd.read_csv(RAW / "acs1_b17002_state.csv", dtype={"state": str})
u100, u130, u200 = bins_1yr(a1)
r_state = pd.DataFrame({"fips": a1.state, "year": a1.year, "r130": u130 / u100, "r200": u200 / u100, "r_source": "ACS 1-year"})
a5s = pd.read_csv(RAW / "acs5_c17002_state.csv", dtype={"state": str})
u100, u130, u200 = bins_5yr(a5s)
fill = pd.DataFrame({"fips": a5s.state, "year": a5s.year, "r130": u130 / u100, "r200": u200 / u100})
fill = fill[fill.year == 2020].assign(r_source="ACS 5-year 2016-2020 (filled)")
r_state = pd.concat([r_state, fill])
fail_if(r_state.duplicated(["fips", "year"]).any(), "duplicate state ratio")

a5 = pd.read_csv(RAW / "acs5_c17002_county.csv", dtype={"state": str, "county": str})
u100, u130, u200 = bins_5yr(a5)
r_county = pd.DataFrame({"fips": a5.state + a5.county, "year": a5.year, "r130": u130 / u100, "r200": u200 / u100,
                         "acs_u100": u100})
r_county.loc[r_county.acs_u100 <= 0, ["r130", "r200"]] = np.nan
fail_if(r_county.duplicated(["fips", "year"]).any(), "duplicate county ratio")

# ---------- trifecta and policy
tri = pd.read_csv(PROC / "trifecta.csv", dtype={"fips": str})[["fips", "year", "trifecta"]]
pol = pd.read_excel(RAW / "ers_snap_policy_database.xlsx", sheet_name="SNAP Policy Database")
pol["fips"] = pol.state_fips.map("{:02d}".format); pol["year"] = pol.yearmonth // 100
# One value per state and year: the last month in that year with a reported value (fields end at
# different months; see DATASETS.md).
PCOLS = ["bbce", "bbce_inclmt", "certearnavg", "faceini", "facerec", "oapp", "outreach", "reportsimple"]
pol = pol.sort_values("yearmonth").groupby(["fips", "year"])[PCOLS].last().reset_index()
pol.loc[pol.bbce_inclmt < 0, "bbce_inclmt"] = np.nan

# ---------- state table
st = sp_state[sp_state.fips.isin(STATES)].merge(snap, on=["fips", "year"], how="left") \
    .merge(r_state, on=["fips", "year"], how="left").merge(tri, on=["fips", "year"], how="left") \
    .merge(pol, on=["fips", "year"], how="left")
pop = pd.read_csv(PROC / "population.csv", dtype={"fips": str})[["fips", "year", "pop"]]
st = st.merge(pop, on=["fips", "year"], how="left")
st["state"] = st.fips.map(STATES)
st["pov130"] = st.pov100 * st.r130
st["cov100"] = st.snap / st.pov100
st["cov130"] = st.snap / st.pov130
st.loc[st.fips == "11", "trifecta"] = "DC (no state government)"
fail_if(st.duplicated(["fips", "year"]).any(), "duplicate state-year")
for y, x in st.groupby("year"):
    fail_if(len(x) != 51, f"{y}: {len(x)} states")
    fail_if(x.snap.isna().any(), f"{y}: missing SNAP")
    fail_if(y >= 2005 and x.r130.isna().any(), f"{y}: missing 130% ratio")
    fail_if(x["pop"].isna().any(), f"{y}: missing population")
st.to_csv(PROC / "coverage_state.csv", index=False)

# ---------- county table (SNAP July, raked to state yearly averages by Census)
cs = pd.read_csv(PROC / "snap_county_july.csv", dtype={"fips": str})[["fips", "year", "snap_july"]]
# In a few years the county SNAP file already uses a new county code while SAIPE still uses the
# old one. Fold the new code's count into the old county so it is not dropped and then spread
# over the state's other counties by the scaling step below. Applied only when SAIPE lacks the
# new code that year.
XWALK = {"46102": "46113",                       # Oglala Lakota <- Shannon, SD
         "02158": "02270",                       # Kusilvak <- Wade Hampton, AK
         "02105": "02232", "02230": "02232",     # Hoonah-Angoon, Skagway <- Skagway-Hoonah-Angoon
         "02195": "02280", "02275": "02280",     # Petersburg, Wrangell <- Wrangell-Petersburg
         "02198": "02201",                       # Prince of Wales-Hyder <- Prince of Wales-Outer Ketchikan
         "02063": "02261", "02066": "02261"}     # Chugach, Copper River <- Valdez-Cordova
have = set(zip(sp_county.fips, sp_county.year))
mv = cs.fips.isin(XWALK.keys()) & ~pd.Series([k in have for k in zip(cs.fips, cs.year)], index=cs.index)
print("county codes folded to SAIPE's older code:", cs[mv].groupby("year").fips.apply(list).to_dict())
cs.loc[mv, "fips"] = cs.loc[mv, "fips"].map(XWALK)
cs = cs.groupby(["fips", "year"], as_index=False).snap_july.sum(min_count=1)
co = sp_county[sp_county.fips.str[:2].isin(STATES)].merge(cs, on=["fips", "year"], how="left") \
    .merge(r_county[["fips", "year", "r130", "r200"]], on=["fips", "year"], how="left")
co = co.merge(pop, on=["fips", "year"], how="left")
co["st"] = co.fips.str[:2]
co = co.merge(tri.rename(columns={"fips": "st"}), on=["st", "year"], how="left")
co.loc[co.st == "11", "trifecta"] = "DC (no state government)"
# The county July counts do not add to the state's yearly average (gap of several percent in
# many states). Scale each state's counties so they add to the state's calendar-year average,
# so county and state views agree. The unscaled July value is kept as snap_july.
tot = co.groupby(["st", "year"]).snap_july.transform("sum")
co = co.merge(st[["fips", "year", "snap"]].rename(columns={"fips": "st", "snap": "st_snap"}), on=["st", "year"], how="left")
co["rake"] = (co.st_snap / tot).replace([np.inf, -np.inf], np.nan)
co["snap"] = co.snap_july * co.rake
co["pov130"] = co.pov100 * co.r130
co["cov100"] = co.snap / co.pov100
co["cov130"] = co.snap / co.pov130
fail_if(co.duplicated(["fips", "year"]).any(), "duplicate county-year")
co = co[co.year <= cs.year.max()]
co.to_csv(PROC / "coverage_county.csv", index=False)

print("state rows", len(st), "years", st.year.min(), "-", st.year.max())
rep = co.groupby("year").agg(counties=("fips", "size"), with_snap=("snap_july", "count"), with_130=("cov130", "count"))
print(rep.to_string())
