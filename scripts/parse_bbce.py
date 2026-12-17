"""FNS 'Broad-Based Categorical Eligibility' charts -> processed/bbce_2025.csv and bbce_2026.csv.
For 2025 data: the FNS BBCE web page updated December 29, 2025 (Wayback capture June 1, 2026,
raw/fns_bbce_page_dec2025.html). It lists New Hampshire, which the August 2025 PDF chart leaves out; the ERS
SNAP Policy Database has New Hampshire on BBCE from May 2009. For the current rule: the November 2026 PDF chart.
One row per state: whether it uses BBCE and the highest gross income limit any of its BBCE programs allows
(percent of the poverty guideline). States not in a chart do not use BBCE (federal 130% limit)."""
import html, re, pymupdf, pandas as pd
from common import RAW, PROC, NAME_TO_FIPS


def parse(src, out):
    if src.endswith(".html"):                     # one table row per line: "State ... program ... assets ... 200%"
        rows = re.findall(r"<tr.*?</tr>", (RAW / src).read_text(), flags=re.S)
        text = "\n".join(html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r))).strip() for r in rows)
        text += "\n" + re.search(r"States \(\d+\)", (RAW / src).read_text()).group(0)
    else:
        text = "".join(p.get_text() for p in pymupdf.open(RAW / src))
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    joined = []
    for l in lines:                               # "District of" + "Columbia"
        if joined and joined[-1] == "District of" and l == "Columbia": joined[-1] = "District of Columbia"
        else: joined.append(l)
    limits, cur = {}, None
    for l in joined:
        if l in NAME_TO_FIPS: cur = l; continue
        if cur and re.fullmatch(r"\d{3}%", l):
            limits[cur] = max(limits.get(cur, 0), int(l[:-1])); cur = None
            continue
        st = next((s for s in NAME_TO_FIPS if l.startswith(s + " ")), None)   # web page: one row per line
        pct = re.search(r"(\d{3})%\s*$", l)
        if st and pct:
            limits[st] = max(limits.get(st, 0), int(pct.group(1)))
    m = re.search(r"States \((\d+)\)", text)
    df = pd.DataFrame([{"fips": f, "state": s, "bbce": s in limits, "bbce_limit": limits.get(s, 130)}
                       for s, f in NAME_TO_FIPS.items()])
    print(src, "- chart says", m.group(1), "BBCE jurisdictions (incl. territories); parsed", len(limits), "of 50 states + DC")
    print("  no BBCE:", ", ".join(df[~df.bbce].state))
    df.to_csv(PROC / out, index=False)
    return df


a = parse("fns_bbce_page_dec2025.html", "bbce_2025.csv")
b = parse("fns_bbce_chart_nov2026.pdf", "bbce_2026.csv")
d = a.merge(b, on=["fips", "state"], suffixes=("_2025", "_2026"))
print("changed:\n" + d[(d.bbce_2025 != d.bbce_2026) | (d.bbce_limit_2025 != d.bbce_limit_2026)].to_string(index=False))
