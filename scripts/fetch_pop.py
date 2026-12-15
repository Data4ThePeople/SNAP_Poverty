"""Census Population Estimates (July 1 resident population), states and counties, 2003 to latest.
2000-2010 intercensal, 2010-2020 (vintage 2020), 2020-latest (latest vintage) -> processed/population.csv"""
import io, requests, pandas as pd
from common import RAW, PROC, UA, STATES

B = "https://www2.census.gov/programs-surveys/popest/datasets/"
SRC = [("co-est00int-tot.csv", B + "2000-2010/intercensal/county/co-est00int-tot.csv", range(2003, 2010)),
       ("co-est2020-alldata.csv", B + "2010-2020/counties/totals/co-est2020-alldata.csv", range(2010, 2020)),
       ("co-est2025-alldata.csv", B + "2020-2025/counties/totals/co-est2025-alldata.csv", range(2020, 2026))]
out = []
for name, url, years in SRC:
    p = RAW / name
    if not p.exists():
        r = requests.get(url, headers=UA, timeout=300); r.raise_for_status(); p.write_bytes(r.content)
    df = pd.read_csv(p, encoding="latin-1", dtype={"STATE": str, "COUNTY": str})
    df["STATE"] = df.STATE.str.zfill(2); df["COUNTY"] = df.COUNTY.str.zfill(3)
    df["fips"] = df.apply(lambda r: r.STATE if int(r.SUMLEV) == 40 else r.STATE + r.COUNTY, axis=1)
    df = df[df.SUMLEV.astype(int).isin([40, 50]) & df.STATE.isin(STATES)]
    for y in years:
        col = f"POPESTIMATE{y}"
        out.append(pd.DataFrame({"fips": df.fips, "year": y, "pop": df[col].astype(float), "vintage": name}))
    print(name, "ok", len(df), "rows")
pop = pd.concat(out)
assert not pop.duplicated(["fips", "year"]).any()
pop.to_csv(PROC / "population.csv", index=False)
print("years", pop.year.min(), "-", pop.year.max(), "| states per year", pop[pop.fips.str.len() == 2].groupby("year").size().unique())
