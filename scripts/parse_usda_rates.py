"""USDA FNS 'Reaching Those in Need' FY2022: state participation rates among eligible people,
-> processed/usda_participation_2022.csv"""
import re, pymupdf, pandas as pd
from common import RAW, PROC, NAME_TO_FIPS

doc = pymupdf.open(RAW / "fns_participation_rates_2022.pdf")
def table(pages, header):
    rows = {}
    for p in pages:
        t = doc[p - 1].get_text()
        if header not in t: continue
        lines = [l.strip() for l in t.splitlines() if l.strip()]
        for i, l in enumerate(lines):
            if l in NAME_TO_FIPS and i + 4 < len(lines):
                nums = lines[i + 1:i + 5]
                if all(re.fullmatch(r"[\d,]+", n) for n in nums):
                    rows[l] = [int(n.replace(",", "")) for n in nums]
    return rows
point = table(range(18, 23), "FY 2022")
assert len(point) == 51, len(point)
df = pd.DataFrame([{"fips": NAME_TO_FIPS[s], "state": s, "rate_2020": v[0], "rate_2022": v[1],
                    "eligible_2020_k": v[2], "eligible_2022_k": v[3]} for s, v in point.items()])
df.to_csv(PROC / "usda_participation_2022.csv", index=False)
print(df.sort_values("rate_2022").head(8).to_string(index=False))
