"""Ballotpedia 'State government trifectas' page -> processed/trifecta.csv (state, year, trifecta).
Rule: Democratic or Republican trifecta when governor and every legislative chamber are held by that party;
anything else (split, tied 'S', coalition, independent) is Divided. Nebraska's legislature is nonpartisan;
Ballotpedia's own tallies count Nebraska by the governor's party, and so do we."""
import io, re, pandas as pd
from common import RAW, PROC, NAME_TO_FIPS

h = (RAW / "ballotpedia_trifectas.html").read_text()
tables = pd.read_html(io.StringIO(h))
starts = [m.start() for m in re.finditer("<table", h)]
rows, seen = [], set()
for k, t in enumerate(tables):
    if not (len(t.columns) > 30 and str(t.columns[0]) == "Year"): continue
    pre = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h[starts[k] - 1500:starts[k]]))
    m = re.search(r"([A-Z][A-Za-z ]+?) Party Control: 1992", pre)
    state = m.group(1).strip().split("government")[-1].strip()
    assert state in NAME_TO_FIPS, state
    assert state not in seen, state; seen.add(state)
    t = t.set_index("Year")
    for col in [c for c in t.columns if str(c).isdigit()]:
        yy = int(col); year = 1900 + yy if yy > 50 else 2000 + yy
        vals = [re.sub(r"\[\d+\]", "", str(v)).strip() for v in t[col]]
        vals = [v for v in vals if v not in ("-", "nan")]   # footnote marks (mid-year changes) stripped
        if state == "Nebraska": vals = vals[:1]          # governor only
        tri = "Democratic" if all(v == "D" for v in vals) else "Republican" if all(v == "R" for v in vals) else "Divided"
        rows.append({"fips": NAME_TO_FIPS[state], "state": state, "year": year, "trifecta": tri,
                     "raw": "".join(str(v).strip() for v in t[col])})
df = pd.DataFrame(rows)
assert df.state.nunique() == 50 and not df.duplicated(["fips", "year"]).any()
df.to_csv(PROC / "trifecta.csv", index=False)
print(df.groupby(["year", "trifecta"]).size().unstack().loc[2003:].to_string())
