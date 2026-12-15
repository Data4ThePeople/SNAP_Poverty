"""Parse raw SNAP files into tidy tables.
- FNS state monthly persons (FY89 to current) -> processed/snap_state_monthly.csv
- Census SAIPE county SNAP recipients (July) -> processed/snap_county_july.csv"""
import re, glob, pandas as pd
from common import RAW, PROC, STATES, NAME_TO_FIPS

MONTH = re.compile(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{4})\s*(/\d+)?$")
rows = []
for f in sorted(glob.glob(str(RAW / "fns_fy69tocurrent" / "FY*.xls*"))):
    for sheet, df in pd.read_excel(f, sheet_name=None, header=None).items():
        if "US Summary" in sheet: continue
        pcol = None
        for i in range(12):
            for j, v in enumerate(df.iloc[i]):
                if isinstance(v, str) and v.strip() == "Persons" and pcol is None: pcol = j
        assert pcol is not None, (f, sheet)
        state = None
        for _, r in df.iterrows():
            c0 = str(r[0]).strip()
            m = MONTH.match(c0)
            if m and state:
                rows.append({"file": f.split("/")[-1], "state": state, "month": pd.Timestamp(f"{m[1]} 1 {m[2]}"),
                             "persons": r[pcol], "footnote": m[3] or ""})
            elif c0 in NAME_TO_FIPS: state = c0
            elif c0 and not m and c0 != "nan" and not c0.startswith(("Total", "National", "SNAP", "Fiscal", "--")):
                state = None   # a territory or other heading: stop attributing months
m = pd.DataFrame(rows)
m["persons"] = pd.to_numeric(m["persons"], errors="coerce")
m["fips"] = m.state.map(NAME_TO_FIPS)
dups = m.duplicated(["fips", "month"], keep=False)
assert not dups.any(), m[dups].head()
m = m.sort_values(["fips", "month"])
m.to_csv(PROC / "snap_state_monthly.csv", index=False)
print("state monthly:", len(m), "rows", m.month.min().date(), "to", m.month.max().date(),
      "states", m.fips.nunique(), "missing persons", m.persons.isna().sum())

# Census county July file
c = pd.read_excel(RAW / "census_cntysnap.xls", header=2)
c = c.rename(columns={"State FIPS code": "st", "County FIPS code": "co", "Name": "name"})
c = c[c.co != 0]
long = c.melt(id_vars=["st", "co", "name"], var_name="label", value_name="snap_july")
long["year"] = long.label.str.extract(r"(\d{4})").astype(int)
long["fips"] = long.st.astype(int).map("{:02d}".format) + long.co.astype(int).map("{:03d}".format)
long["snap_july"] = pd.to_numeric(long.snap_july, errors="coerce")
long = long[["fips", "name", "year", "snap_july"]]
assert not long.duplicated(["fips", "year"]).any()
long.to_csv(PROC / "snap_county_july.csv", index=False)
print("county:", long.fips.nunique(), "counties; years", long.year.min(), "-", long.year.max(),
      "; missing", long.snap_july.isna().sum())
