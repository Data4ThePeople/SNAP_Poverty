"""ACS ratio-of-income-to-poverty counts.
States: 1-year B17002, 2005 to latest (no standard 2020 1-year release).
Counties: 5-year C17002, 2009 (2005-2009) to latest.
Also: PUMS exact counts under 130% and 200% for states, a few years, to test the straight-line estimate."""
import requests, pandas as pd, time
from common import RAW, UA, load_env, get_key

load_env(); KEY = get_key("CENSUS_API_KEY")
API = "https://api.census.gov/data"

def get(url, params):
    params = dict(params, key=KEY)
    for i in range(4):
        r = requests.get(url, params=params, headers=UA, timeout=300)
        if r.ok:
            j = r.json(); return pd.DataFrame(j[1:], columns=j[0])
        if r.status_code == 404: return None
        time.sleep(3 * (i + 1))
    r.raise_for_status()

def years(start):
    return range(start, 2027)

# states, 1-year B17002
out = []
for y in years(2005):
    v = ",".join(f"B17002_{i:03d}E" for i in range(1, 14))
    df = get(f"{API}/{y}/acs/acs1", {"get": "NAME," + v, "for": "state:*"})
    if df is None: print("acs1", y, "not available"); continue
    df["year"] = y; out.append(df); print("acs1", y, len(df))
pd.concat(out).to_csv(RAW / "acs1_b17002_state.csv", index=False)

# counties, 5-year C17002
out = []
for y in years(2009):
    v = ",".join(f"C17002_{i:03d}E" for i in range(1, 9)) + "," + ",".join(f"C17002_{i:03d}M" for i in range(1, 9))
    df = get(f"{API}/{y}/acs/acs5", {"get": "NAME," + v, "for": "county:*"})
    if df is None: print("acs5", y, "not available"); continue
    df["year"] = y; out.append(df); print("acs5", y, len(df))
pd.concat(out).to_csv(RAW / "acs5_c17002_county.csv", index=False)

# also state 5-year (fills 2020 for states) 
out = []
for y in years(2009):
    v = ",".join(f"C17002_{i:03d}E" for i in range(1, 9))
    df = get(f"{API}/{y}/acs/acs5", {"get": "NAME," + v, "for": "state:*"})
    if df is None: continue
    df["year"] = y; out.append(df)
pd.concat(out).to_csv(RAW / "acs5_c17002_state.csv", index=False)

