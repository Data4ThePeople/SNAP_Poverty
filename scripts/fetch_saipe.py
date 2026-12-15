"""SAIPE poverty estimates (all ages), states and counties, 2003 to latest, from the Census API."""
import requests, pandas as pd
from common import RAW, UA, load_env, get_key

load_env()
KEY = get_key("CENSUS_API_KEY")
BASE = "https://api.census.gov/data/timeseries/poverty/saipe"
VARS = "NAME,SAEPOVALL_PT,SAEPOVALL_LB90,SAEPOVALL_UB90,SAEPOVRTALL_PT,SAEPOVRTALL_LB90,SAEPOVRTALL_UB90,STABREV"

def pull(geo):
    r = requests.get(BASE, params={"get": VARS, "for": geo, "time": "from 2003", "key": KEY},
                     headers=UA, timeout=180)
    r.raise_for_status()
    rows = r.json()
    return pd.DataFrame(rows[1:], columns=rows[0])

for geo, name in [("us:*", "us"), ("state:*", "state"), ("county:*", "county")]:
    df = pull(geo)
    df.to_csv(RAW / f"saipe_{name}.csv", index=False)
    print(name, len(df), "rows; years", df["time"].min(), "-", df["time"].max())
