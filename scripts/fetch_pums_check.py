"""ACS 1-year PUMS: exact weighted counts of people under 100/125/130/150/200% of poverty, by state,
for a sample of years. Used only to test the straight-line 130% estimate from table B17002."""
import requests, pandas as pd, time
from common import RAW, UA, STATES, load_env, get_key
load_env(); KEY = get_key("CENSUS_API_KEY")
out = []
for y in [2008, 2012, 2016, 2019, 2022, 2024]:
    for code in STATES:
        for i in range(4):
            r = requests.get(f"https://api.census.gov/data/{y}/acs/acs1/pums",
                             params={"get": "PWGTP,POVPIP", "POVPIP": "0:199", "for": f"state:{code}", "key": KEY},
                             headers=UA, timeout=300)
            if r.ok and r.text.strip(): break
            time.sleep(3 * (i + 1))
        j = r.json(); df = pd.DataFrame(j[1:], columns=j[0]); df = df.loc[:, ~df.columns.duplicated()]
        w, p = df.PWGTP.astype(int), df.POVPIP.astype(int)
        out.append({"year": y, "fips": code, **{f"pums_u{c}": int(w[p < c].sum()) for c in (100, 125, 130, 150, 200)}})
    print("pums", y, flush=True)
pd.DataFrame(out).to_csv(RAW / "pums_state_check.csv", index=False)
