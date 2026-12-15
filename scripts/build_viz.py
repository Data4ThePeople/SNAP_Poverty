"""Build dist/index.html: scripts/template.html + d4tp_chart.css + the data, inlined.
Nothing on the page is hardcoded: every figure is computed in the browser from DATA."""
import json, re, math
import pandas as pd
from common import ROOT, PROC, STATES

ABBR = {"01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE","11":"DC","12":"FL","13":"GA",
        "15":"HI","16":"ID","17":"IL","18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA",
        "26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY",
        "37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD","47":"TN","48":"TX",
        "49":"UT","50":"VT","51":"VA","53":"WA","54":"WV","55":"WI","56":"WY"}
TRI = {"Democratic": "D", "Republican": "R", "Divided": "V", "DC (no state government)": "X"}
iv = lambda v: None if v is None or (isinstance(v, float) and math.isnan(v)) else int(round(v))

st = pd.read_csv(PROC / "coverage_state.csv", dtype={"fips": str})
co = pd.read_csv(PROC / "coverage_county.csv", dtype={"fips": str, "st": str})
bb = pd.read_csv(PROC / "bbce_2026.csv", dtype={"fips": str}).set_index("fips")
geo = json.loads((PROC / "geo.json").read_text())
YRS = sorted(st.year.unique().tolist()); CYRS = sorted(co.year.unique().tolist())
# Partial year after the last poverty year: SNAP only, averaged over the months reported so far,
# divided by the latest population estimate. Shown only in the "SNAP per 100,000 residents" view.
mon = pd.read_csv(PROC / "snap_state_monthly.csv", parse_dates=["month"], dtype={"fips": str}).dropna(subset=["persons"])
PY = YRS[-1] + 1
part = mon[mon.month.dt.year == PY]
PART = {"year": PY, "months": int(part.month.nunique()), "last": part.month.max().strftime("%B %Y"),
        "s": part.groupby("fips").persons.mean().round().astype(int).to_dict()}
assert len(PART["s"]) == 51

def series(df, col, yrs, scale=1):
    s = df.set_index("year")[col].reindex(yrs)
    return [iv(v * scale) if v == v else None for v in s]

S = []
for f, d in st.groupby("fips"):
    S.append({"f": f, "n": STATES[f], "a": ABBR[f], "s": series(d, "snap", YRS), "p": series(d, "pov100", YRS),
              "r": series(d, "r130", YRS, 1000), "lb": series(d, "pov100_lb", YRS), "ub": series(d, "pov100_ub", YRS),
              "n0": series(d, "pop", YRS), "t": [TRI.get(v, None) for v in d.set_index("year").trifecta.reindex(YRS)],
              "b": int(bb.loc[f, "bbce_limit"]) if bool(bb.loc[f, "bbce"]) else 0})
Cs = []
for f, d in co.groupby("fips"):
    if d.snap.notna().sum() == 0: continue
    name = d.sort_values("year").NAME.iloc[-1] + ", " + ABBR[f[:2]]
    Cs.append({"f": f, "n": name, "s": series(d, "snap", CYRS), "p": series(d, "pov100", CYRS),
               "r": series(d, "r130", CYRS, 1000), "lb": series(d, "pov100_lb", CYRS), "ub": series(d, "pov100_ub", CYRS),
               "n0": series(d, "pop", CYRS)})
names = [c["n"] for c in Cs]
assert len(names) == len(set(names)), "duplicate county names"
us = st.groupby("year")[["snap", "pov100", "pov130", "pop"]].sum(min_count=51).reindex(YRS)
US = {"s": [iv(v) for v in us.snap], "p": [iv(v) for v in us.pov100], "n0": [iv(v) for v in us["pop"]],
      "p130": [iv(v) if y >= 2005 else None for y, v in zip(YRS, us.pov130)]}

def bbox(path):
    xs = [float(v) for v in re.findall(r"(-?[\d.]+),", path)]; ys = [float(v) for v in re.findall(r",(-?[\d.]+)", path)]
    return [min(xs), min(ys), max(xs), max(ys)]
allb = [bbox(p) for p in geo["state"].values()]
vb = [math.floor(min(b[0] for b in allb)) - 4, math.floor(min(b[1] for b in allb)) - 4]
vb += [math.ceil(max(b[2] for b in allb)) + 4 - vb[0], math.ceil(max(b[3] for b in allb)) + 4 - vb[1]]
G = {"vb": vb, "st": geo["state"], "co": geo["county"], "bb": {f: bbox(p) for f, p in geo["state"].items()}}

DATA = {"years": YRS, "cyears": CYRS, "us": US, "part": PART, "st": S, "co": Cs, "geo": G}
html = (ROOT / "scripts" / "template.html").read_text()
html = html.replace("/*__D4CSS__*/", (ROOT / "scripts" / "d4tp_chart.css").read_text())
html = html.replace("/*__DATA__*/", "const DATA = " + json.dumps(DATA, separators=(",", ":")) + ";")
(ROOT / "dist").mkdir(exist_ok=True)
(ROOT / "dist" / "index.html").write_text(html)
print("dist/index.html", round(len(html) / 1024), "KB;", len(S), "states,", len(Cs), "counties")
