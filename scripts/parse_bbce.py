"""FNS 'Broad-Based Categorical Eligibility' chart (November 2026) -> processed/bbce_2026.csv.
One row per state: whether it uses BBCE and the highest gross income limit any of its BBCE programs allows
(percent of the poverty guideline). States not in the chart do not use BBCE (federal 130% limit)."""
import re, pymupdf, pandas as pd
from common import RAW, PROC, NAME_TO_FIPS

text = "".join(p.get_text() for p in pymupdf.open(RAW / "fns_bbce_chart_nov2026.pdf"))
lines = [l.strip() for l in text.splitlines() if l.strip()]
joined = []
for l in lines:                                   # "District of" + "Columbia"
    if joined and joined[-1] == "District of" and l == "Columbia": joined[-1] = "District of Columbia"
    else: joined.append(l)
limits, cur = {}, None
for l in joined:
    if l in NAME_TO_FIPS: cur = l; continue
    if cur and re.fullmatch(r"\d{3}%", l):
        limits[cur] = max(limits.get(cur, 0), int(l[:-1])); cur = None
m = re.search(r"States \((\d+)\)", text)
rows = [{"fips": f, "state": s, "bbce": s in limits, "bbce_limit": limits.get(s, 130)} for s, f in NAME_TO_FIPS.items()]
df = pd.DataFrame(rows)
print("chart says", m.group(1), "BBCE jurisdictions (incl. territories); parsed", len(limits), "of 50 states + DC")
print("no BBCE:", ", ".join(df[~df.bbce].state))
df.to_csv(PROC / "bbce_2026.csv", index=False)
