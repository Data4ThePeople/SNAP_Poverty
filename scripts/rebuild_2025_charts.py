"""Rebuild the December 18, 2025 post's charts in the house design (CHARTS.md, "Rebuilding an older chart").

Only the look changes, plus the corrections noted at the top of the post (December 18, 2026). Every number
comes from the 2025 Tableau extracts (data/raw/old_tableau/, the data the 2025 charts were drawn from; trimmed
copies in data/processed/2025_*.csv), except: party control comes from the corrected table in
coverage_state.csv, and the 2019 figures for Washington, Michigan, Vermont and Delaware use the rebuild's
10-month average, because the 2019 shutdown distorted their January and February counts. The poverty-line measure, years and chart types stay as they were.

Output: posts/2025-snap-poverty-initiation/images/v2/<name>.png, .csv and .meta.json.
Run from scripts/: PYTHONPATH=. ../.venv/bin/python rebuild_2025_charts.py
"""
import json, os, re, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, PROC

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4

OUT = ROOT / "posts/2025-snap-poverty-initiation/images/v2"; OUT.mkdir(parents=True, exist_ok=True)
RAW = ROOT / "data/raw/old_tableau"
d4.use()
SRC = "U.S. Census Bureau (SAIPE); USDA Food and Nutrition Service"

# ---------- the 2025 data, trimmed copies kept in data/processed for anyone rebuilding
if RAW.exists():
    s = pd.read_csv(RAW / "SAIPEandSNAP_state_output.csv", dtype={"State FIPS Code": str})
    s = s.rename(columns={"State FIPS Code": "fips", "Name": "state", "Year": "year", "Trifecta Party": "trifecta",
                          "SNAP / Poverty": "coverage", "SNAP Percent": "snap_pct", "Poverty Percent": "pov_pct",
                          "Poverty Estimate, All Ages": "poverty", "SNAP Participation Persons": "snap"})
    s["fips"] = s.fips.str.zfill(2)
    s[["fips", "state", "year", "trifecta", "snap", "poverty", "coverage", "snap_pct", "pov_pct"]] \
        .sort_values(["year", "fips"]).to_csv(PROC / "2025_state.csv", index=False)
    c = pd.read_csv(RAW / "SAIPEandSNAP_county.csv", dtype={"5-digit FIPS code": str}, low_memory=False)
    c = c.rename(columns={"5-digit FIPS code": "fips", "Name": "county", "Postal Code": "st", "Year": "year",
                          "Trifecta Status": "trifecta", "People receiving SNAP": "snap",
                          "Poverty Estimate, All Ages": "poverty", "SNAP / Poverty": "coverage"})
    c["fips"] = c.fips.str.zfill(5)
    c[["fips", "county", "st", "State", "year", "trifecta", "snap", "poverty", "coverage"]] \
        .sort_values(["year", "fips"]).to_csv(PROC / "2025_county.csv", index=False)
st = pd.read_csv(PROC / "2025_state.csv", dtype={"fips": str})
co = pd.read_csv(PROC / "2025_county.csv", dtype={"fips": str})
# Correction, December 18, 2026: 2019 SNAP counts for four states, from the rebuild (10 months, no Jan-Feb).
_new = pd.read_csv(PROC / "coverage_state.csv", dtype={"fips": str}).set_index(["fips", "year"])
for f in ["53", "26", "50", "10"]:
    i = (st.fips == f) & (st.year == 2019); n = _new.loc[(f, 2019)]
    st.loc[i, "snap_pct"] = st.loc[i, "snap_pct"] * n.snap / st.loc[i, "snap"]
    st.loc[i, "snap"] = n.snap; st.loc[i, "coverage"] = st.loc[i, "snap"] / st.loc[i, "poverty"]
geo = json.loads((PROC / "geo.json").read_text())

# The 2025 color scale: 25-point steps from 25% to 150%, new colors (orange under 100%, blue over).
BINS = [0.5, 0.75, 1.0, 1.25]
COL = ["#8f3d00", "#d4600f", "#f4b07a", "#7eabdf", "#0b5cab"]
LAB = ["Under 50%", "50-75%", "75-100%", "100-125%", "125%+"]
ON_DARK = {0, 1, 4}
binof = lambda v: int(np.searchsorted(BINS, v, side="right"))


def write_csv(name, rows):
    pd.DataFrame(rows, columns=["date", "value", "series"]).to_csv(OUT / f"{name}.csv", index=False)


def key(ax, x0, y0, w, h, transform=None):
    """The five-step color key, as a row of labeled boxes."""
    for i, (cl, lb) in enumerate(zip(COL, LAB)):
        kw = dict(transform=transform) if transform else {}
        ax.add_patch(plt.Rectangle((x0 + i * w, y0), w * 0.97, h, facecolor=cl, edgecolor="none", clip_on=False, **kw))
        ax.text(x0 + i * w + w * 0.485, y0 + h / 2, lb, ha="center", va="center", fontsize=d4.NOTE_PT - 1,
                fontweight="semibold", color="white" if i in ON_DARK else d4.TEXT, **kw)


# ---------- state bar charts, 2023 and 2003
def bars(year, name):
    d = st[st.year == year].sort_values("coverage")
    fig, ax = d4.figure(1600, 3400)
    ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
    y = np.arange(len(d))
    ax.barh(y, d.coverage * 100, color=[COL[binof(v)] for v in d.coverage], height=0.74)
    for yy, (_, r) in zip(y, d.iterrows()):
        ax.text(r.coverage * 100 + 1, yy, f"{r.coverage * 100:.1f}%", va="center", fontsize=d4.NOTE_PT - 1, color=d4.TEXT,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(d.state, fontsize=d4.NOTE_PT - 1, color=d4.TEXT)
    ax.axvline(100, color=d4.TEXT_MUTED, linewidth=1.2, zorder=1)
    ax.set_xlim(0, 165); ax.set_ylim(-0.7, len(d) - 0.3)
    ax.set_xticks(range(0, 161, 20)); ax.set_xticklabels([f"{v}%" for v in range(0, 161, 20)])
    ax.xaxis.tick_top()
    key(ax, 0.0, 1.03, 0.2, 0.014, transform=ax.transAxes)
    d4.save(fig, OUT / f"{name}.png"); plt.close(fig)
    write_csv(name, [(year, round(r.coverage * 100, 1), r.state) for _, r in d.iterrows()])
    lo, hi = d.iloc[0], d.iloc[-1]
    n100 = int((d.coverage < 1).sum())
    return d, lo, hi, n100


d, lo, hi, n100 = bars(2023, "01-coverage-2023")
d4.write_meta(OUT / "01-coverage-2023", title="SNAP coverage of the poverty population by state, 2023",
              caption="People on SNAP as a percent of people in poverty, 2023. The line marks 100%.",
              source=SRC,
              alt=(f"Bar chart of SNAP coverage of the poverty population by state in 2023, sorted from highest to lowest. "
                   f"{hi.state} is highest at {hi.coverage*100:.1f}% and {lo.state} lowest at {lo.coverage*100:.1f}%. "
                   f"{n100} states are under 100%, {int((d.coverage < 0.8).sum())} are under 80% and "
                   f"{int((d.coverage < 0.7).sum())} are under 70%. Bars are blue at 100% or more and orange below it."),
              width="column", data_through="2023", cadence="yearly")
d, lo, hi, n100 = bars(2003, "02-coverage-2003")
d4.write_meta(OUT / "02-coverage-2003", title="SNAP coverage of the poverty population by state, 2003",
              caption="People on SNAP as a percent of people in poverty, 2003. The line marks 100%.",
              source=SRC,
              alt=(f"Bar chart of SNAP coverage of the poverty population by state in 2003, sorted from highest to lowest. "
                   f"{hi.state} is highest at {hi.coverage*100:.1f}% and {lo.state} lowest at {lo.coverage*100:.1f}%. "
                   f"{n100} of 50 states are under 100%. Bars are blue at 100% or more and orange below it."),
              width="column", data_through="2003", cadence="yearly")


# ---------- poverty and SNAP as a percent of population, one chart per state
STATES_LINE = ["California", "Florida", "Mississippi", "Kansas", "Indiana", "Georgia", "Illinois", "New York",
               "New Mexico", "Massachusetts", "Pennsylvania"]
for k, name_st in enumerate(STATES_LINE):
    d = st[(st.state == name_st) & (st.year <= 2023)].sort_values("year")
    pov, snap = d.pov_pct * 100, d.snap_pct * 100
    fig, ax = d4.figure(1400, 1200)
    ax.plot(d.year, pov, color=d4.SERIES[1], linewidth=3)
    ax.plot(d.year, snap, color=d4.SERIES[0], linewidth=3)
    top = max(pov.max(), snap.max())
    ymax = int(np.ceil(top / 2) * 2) + (2 if top % 2 > 1.4 else 0)
    ax.set_ylim(0, ymax); ax.set_yticks(range(0, ymax + 1, 2)); ax.set_yticklabels([f"{v}%" for v in range(0, ymax + 1, 2)])
    ax.set_xlim(2001.3, 2028.5); ax.set_xticks(range(2003, 2024, 4))
    last = d.iloc[-1]
    gap = (last.pov_pct - last.snap_pct) * 100
    nudge = 0 if abs(gap) > ymax * 0.06 else (ymax * 0.035 if gap >= 0 else -ymax * 0.035)
    d4.label_end(ax, 2023, last.pov_pct * 100 + nudge, f"In poverty, {last.pov_pct*100:.1f}%", 1)
    d4.label_end(ax, 2023, last.snap_pct * 100 - nudge, f"On SNAP, {last.snap_pct*100:.1f}%", 0)
    slug = f"{3 + k:02d}-pov-snap-{name_st.lower().replace(' ', '-')}"
    d4.save(fig, OUT / f"{slug}.png"); plt.close(fig)
    write_csv(slug, [(int(r.year), round(r.pov_pct * 100, 2), "In poverty, % of population") for _, r in d.iterrows()] +
              [(int(r.year), round(r.snap_pct * 100, 2), "On SNAP, % of population") for _, r in d.iterrows()])
    first = d.iloc[0]
    cross = d[d.snap_pct >= d.pov_pct].year
    tail = (f" SNAP first matched or passed poverty in {int(cross.iloc[0])}." if len(cross) else
            " SNAP stays below poverty in every year.")
    d4.write_meta(OUT / slug, title=f"Poverty and SNAP as a percent of population, {name_st}",
                  caption=f"{name_st}, 2003 to 2023. People in poverty and people on SNAP, each as a percent of the population.",
                  source=SRC,
                  alt=(f"Line chart for {name_st}, 2003 to 2023. The share of people in poverty went from {first.pov_pct*100:.1f}% "
                       f"to {last.pov_pct*100:.1f}%, and the share on SNAP from {first.snap_pct*100:.1f}% to "
                       f"{last.snap_pct*100:.1f}%.{tail}"),
                  width="column", data_through="2023", cadence="yearly")


# ---------- maps: the 2023 state map, the 2022 county map, and Florida's counties in 2022
def path_of(dstr):
    verts, codes = [], []
    for ring in (r.strip("Z ") for r in dstr.split("M")):
        if "," not in ring: continue
        pts = [tuple(map(float, p.split(","))) for p in ring.split("L")]
        verts += pts + [pts[0]]; codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def draw(ax, shapes, values, edge, lw):
    for f, dstr in shapes.items():
        if "," not in dstr: continue
        v = values.get(f)
        fc = "#ffffff" if v is None or pd.isna(v) else COL[binof(v)]
        ax.add_patch(PathPatch(path_of(dstr), facecolor=fc, edgecolor=edge, linewidth=lw))


def us_map(name, shapes, values, lw, state_lines):
    fig, ax = d4.figure(1600, 1150)
    ax.grid(False); ax.set_axis_off()
    draw(ax, shapes, values, "white", lw)
    if state_lines:
        for dstr in geo["state"].values():
            ax.add_patch(PathPatch(path_of(dstr), facecolor="none", edgecolor="white", linewidth=1.0))
    ax.set_xlim(-5, 980); ax.set_ylim(600, -75); ax.set_aspect("equal")
    key(ax, 40, -64, 150, 34)
    ax.text(40, 590, "Alaska and Hawaii not to scale", fontsize=d4.NOTE_PT - 2, color=d4.TEXT_MUTED)
    d4.save(fig, OUT / f"{name}.png"); plt.close(fig)


v23 = st[st.year == 2023].set_index("fips").coverage
us_map("14-map-states-2023", geo["state"], v23, 0.8, False)
write_csv("14-map-states-2023", [(2023, round(v * 100, 1), st.set_index("fips").state[f].iloc[0]) for f, v in v23.items()])
d4.write_meta(OUT / "14-map-states-2023", title="Map of SNAP coverage of the poverty population, 2023",
              caption="People on SNAP as a percent of people in poverty, 2023. Orange is under 100%, blue is 100% or more.",
              source=SRC,
              alt=(f"Map of SNAP coverage of the poverty population by state in 2023. {int((v23 < 1).sum())} of 50 states are "
                   f"under 100%, shown in orange, mostly in the Plains, the Mountain West and the South. Wyoming is lowest at "
                   f"{v23['56']*100:.1f}%. Massachusetts ({v23['25']*100:.1f}%) and Oregon ({v23['41']*100:.1f}%) are highest."),
              width="wide", data_through="2023", cadence="yearly")

c22 = co[co.year == 2022].set_index("fips").coverage
us_map("15-map-counties-2022", geo["county"], c22, 0.15, True)
write_csv("15-map-counties-2022", [(2022, round(v * 100, 1), co.set_index("fips").county[f].iloc[0])
                                   for f, v in c22.dropna().items()])
nc = int(c22.notna().sum()); nu = int((c22 < 1).sum())
d4.write_meta(OUT / "15-map-counties-2022", title="SNAP coverage of the poverty population by county, 2022",
              caption="People on SNAP in July as a percent of people in poverty, 2022. Orange is under 100%, blue is 100% or more. White: no data.",
              source="U.S. Census Bureau (SAIPE and SAIPE model inputs)",
              alt=(f"Map of SNAP coverage of the poverty population by county in 2022. {nu:,} of {nc:,} counties are under 100%, "
                   f"shown in orange. Orange counties cover most of the Plains, the Mountain West, Texas and much of the South; "
                   f"blue counties cluster in the Northeast, the West Coast, Michigan and parts of the Southeast."),
              width="wide", data_through="2022", cadence="yearly")

fl = {f: dstr for f, dstr in geo["county"].items() if f.startswith("12")}
fig, ax = d4.figure(1400, 1400)
ax.grid(False); ax.set_axis_off()
draw(ax, fl, c22, "white", 1.0)
xs, ys = zip(*[tuple(map(float, p.split(","))) for dstr in fl.values() for p in re.findall(r"-?[\d.]+,-?[\d.]+", dstr)])
pad = (max(xs) - min(xs)) * 0.04
ax.set_xlim(min(xs) - pad, max(xs) + pad); ax.set_ylim(max(ys) + pad, min(ys) - (max(ys) - min(ys)) * 0.16)
ax.set_aspect("equal")
w = (max(xs) - min(xs) + 2 * pad) / 5.2
key(ax, min(xs) - pad, min(ys) - (max(ys) - min(ys)) * 0.14, w, (max(ys) - min(ys)) * 0.05)
md = c22["12086"]
ax.annotate(f"Miami-Dade\n{md*100:.1f}%", xy=(0.83, 0.12), xycoords="axes fraction", ha="right", va="center",
            fontsize=d4.LABEL_PT, fontweight="semibold", color=d4.TEXT)
d4.save(fig, OUT / "16-map-florida-2022.png"); plt.close(fig)
f22 = c22[c22.index.str.startswith("12")]
write_csv("16-map-florida-2022", [(2022, round(v * 100, 1), co.set_index("fips").county[f].iloc[0]) for f, v in f22.items()])
d4.write_meta(OUT / "16-map-florida-2022", title="SNAP coverage of the poverty population, Florida, 2022",
              caption="People on SNAP in July as a percent of people in poverty, 2022. Orange is under 100%, blue is 100% or more.",
              source="U.S. Census Bureau (SAIPE and SAIPE model inputs)",
              alt=(f"Map of Florida's {len(f22)} counties colored by SNAP coverage of the poverty population in 2022. "
                   f"{int((f22 < 1).sum())} counties are under 100%. Miami-Dade, at the southern tip, is {md*100:.1f}%, "
                   f"among the highest in the state."),
              width="column", data_through="2022", cadence="yearly")


# ---------- party charts. Trifectas are Ballotpedia's, from the rebuild (data/processed/coverage_state.csv), which
# corrects 18 state-years the 2025 table had wrong (TIEOUT.md, A16). Colors (Eric, December 17, 2026):
# Democratic D4TP blue, Republican pink, divided gray.
tri = pd.read_csv(PROC / "coverage_state.csv", dtype={"fips": str})[["fips", "year", "trifecta"]]
st = st.drop(columns="trifecta").merge(tri, on=["fips", "year"], how="left", validate="1:1")
co["sf"] = co.fips.str[:2]
co = co.drop(columns="trifecta").merge(tri.rename(columns={"fips": "sf"}), on=["sf", "year"], how="left")
assert st.trifecta.notna().all() and co.trifecta.notna().all()
PARTIES = ["Republican", "Democratic", "Divided"]
PC = {"Democratic": "#0b5cab", "Republican": "#cc79a7", "Divided": "#8a939d"}
PT = {"Democratic": "#0b5cab", "Republican": "#bc4f8b", "Divided": d4.TEXT_MUTED}
PNAME = {"Democratic": "Democratic trifecta", "Republican": "Republican trifecta", "Divided": "Divided government"}
YRS = list(range(2003, 2024))
s23 = st[st.year <= 2023]


def party_key(ax, x, y, parties=("Democratic", "Republican", "Divided"), transform=None, step=None, h=0.028,
              colors=None, names=None, tcolors=None):
    """A legend row of color boxes and names, spaced by the measured width of each name."""
    tr = transform or ax.transAxes
    colors, names, tcolors = colors or PC, names or PNAME, tcolors or PT
    fig = ax.figure; r = fig.canvas.get_renderer(); axw = ax.get_window_extent(r).width
    for p in parties:
        ax.add_patch(plt.Rectangle((x, y), 0.022, h, transform=tr, facecolor=colors[p], edgecolor="none", clip_on=False))
        tx = ax.text(x + 0.03, y + h / 2, names.get(p, p), transform=tr, va="center", fontsize=d4.NOTE_PT,
                     color=tcolors.get(p, d4.TEXT))
        x += 0.03 + tx.get_window_extent(r).width / axw + 0.04


def stacked(name, values, fmt, inside):
    fig, ax = d4.figure(1800, 1200)
    bottom = np.zeros(len(YRS))
    for p in PARTIES:
        v = np.array([values.get((y, p), 0) for y in YRS], dtype=float)
        ax.bar(YRS, v, bottom=bottom, color=PC[p], width=0.78)
        for x, b, h in zip(YRS, bottom, v):
            if h >= inside:
                ax.text(x, b + h / 2, fmt(h), ha="center", va="center", rotation=90, fontsize=d4.NOTE_PT - 2,
                        color="white" if p == "Democratic" else d4.TEXT)
        bottom += v
    ax.set_xticks(YRS); ax.set_xticklabels(YRS, rotation=90); ax.set_xlim(2002.4, 2023.6)
    party_key(ax, 0.0, 1.04)
    return fig, ax, bottom


# 17: number of trifectas by party
cnt = s23.groupby(["year", "trifecta"]).size().to_dict()
fig, ax, _ = stacked("17-trifectas-by-party", cnt, lambda h: f"{h:.0f}", 2)
ax.set_ylim(0, 50); ax.set_yticks(range(0, 51, 10))
d4.save(fig, OUT / "17-trifectas-by-party.png"); plt.close(fig)
write_csv("17-trifectas-by-party", [(y, cnt.get((y, p), 0), PNAME[p]) for y in YRS for p in PARTIES])
d4.write_meta(OUT / "17-trifectas-by-party", title="Number of state government trifectas, by party, 2003 to 2023",
              caption="States by party control each year: a trifecta when one party holds the governorship and both chambers. 50 states.",
              source="Ballotpedia",
              alt=(f"Stacked bar chart of the 50 states by party control, 2003 to 2023. Republican trifectas went from "
                   f"{cnt.get((2003,'Republican'),0)} in 2003 and {cnt.get((2010,'Republican'),0)} in 2010 to {cnt.get((2011,'Republican'),0)} in 2011 "
                   f"and {cnt.get((2023,'Republican'),0)} in 2023. Democratic trifectas went from {cnt.get((2003,'Democratic'),0)} in 2003 to "
                   f"{cnt.get((2023,'Democratic'),0)} in 2023. Divided governments fell from {cnt.get((2003,'Divided'),0)} to "
                   f"{cnt.get((2023,'Divided'),0)}."),
              width="wide", data_through="2023", cadence="yearly")

# 18: people on SNAP by trifecta party
pp = (s23.groupby(["year", "trifecta"]).snap.sum() / 1e6).to_dict()
fig, ax, tot = stacked("18-snap-by-party", pp, lambda h: f"{h:.1f}M", 4.5)
ax.set_ylim(0, 50); ax.set_yticks(range(0, 51, 10)); ax.set_yticklabels([f"{v}M" for v in range(0, 51, 10)])
d4.save(fig, OUT / "18-snap-by-party.png"); plt.close(fig)
write_csv("18-snap-by-party", [(y, round(pp.get((y, p), 0) * 1e6), PNAME[p]) for y in YRS for p in PARTIES])
d4.write_meta(OUT / "18-snap-by-party", title="People on SNAP by state trifecta party, 2003 to 2023",
              caption="Average monthly SNAP participants in the 50 states, grouped by each state's party control that year, in millions.",
              source="USDA Food and Nutrition Service; Ballotpedia",
              alt=(f"Stacked bar chart of people on SNAP by state party control, 2003 to 2023. In 2010, {pp[(2010,'Divided')]:.1f} million "
                   f"of {tot[YRS.index(2010)]:.1f} million lived in states with divided governments. In 2011, {pp[(2011,'Republican')]:.1f} million lived "
                   f"in Republican trifecta states, up from {pp[(2010,'Republican')]:.1f} million in 2010. In 2023, {pp[(2023,'Democratic')]:.1f} million "
                   f"lived in Democratic trifecta states, {pp[(2023,'Republican')]:.1f} million in Republican ones and {pp[(2023,'Divided')]:.1f} million "
                   f"in divided ones."),
              width="wide", data_through="2023", cadence="yearly")


def boxstats(v):
    v = np.sort(np.asarray(v, dtype=float))
    q1, med, q3 = np.percentile(v, [25, 50, 75], method="hazen")
    iqr = q3 - q1
    return q1, med, q3, v[v >= q1 - 1.5 * iqr].min(), v[v <= q3 + 1.5 * iqr].max()


def draw_box(ax, x, v, w=0.5, color="#c9ced3"):
    q1, med, q3, lo, hi = boxstats(v)
    ax.add_patch(plt.Rectangle((x - w / 2, q1), w, q3 - q1, facecolor=color, edgecolor="none", alpha=0.7, zorder=2))
    ax.plot([x - w / 2, x + w / 2], [med, med], color=d4.TEXT, linewidth=2.2, zorder=5)
    for a, b in ((lo, q1), (q3, hi)):
        ax.plot([x, x], [a, b], color=d4.TEXT_MUTED, linewidth=1.2, zorder=2)
    for e in (lo, hi):
        ax.plot([x - w / 4, x + w / 4], [e, e], color=d4.TEXT_MUTED, linewidth=1.2, zorder=2)


def year_axes(ax):
    ax.set_xticks(YRS); ax.set_xticklabels(YRS, rotation=90); ax.set_xlim(2002.3, 2023.7)
    ax.set_ylim(0, 165); ax.set_yticks(range(0, 161, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 161, 20)])
    ax.axhline(100, color=d4.TEXT_MUTED, linewidth=1, zorder=1)


# 19-21: state coverage by year, one chart per party
for k, p in enumerate(["Democratic", "Divided", "Republican"]):
    TN = {"Democratic": "Democratic trifecta", "Republican": "Republican trifecta", "Divided": "divided government"}
    name = f"{19 + k}-state-box-{p.lower()}"
    fig, ax = d4.figure(1600, 1400)
    rows = []
    for y in YRS:
        v = s23[(s23.year == y) & (s23.trifecta == p)].coverage * 100
        if len(v) == 0: continue
        if len(v) >= 3: draw_box(ax, y, v)
        ax.scatter(np.full(len(v), y), v, s=60, color=PC[p], edgecolor="white", linewidth=0.8, zorder=4)
        rows += [(y, round(x, 1), f"{PNAME[p]}: {n}") for x, n in zip(v, s23[(s23.year == y) & (s23.trifecta == p)].state)]
    year_axes(ax)
    d4.save(fig, OUT / f"{name}.png"); plt.close(fig)
    write_csv(name, rows)
    med = {y: np.median([r[1] for r in rows if r[0] == y]) for y in (2003, 2023) if any(r[0] == y for r in rows)}
    n03 = sum(r[0] == 2003 for r in rows); n23 = sum(r[0] == 2023 for r in rows)
    d4.write_meta(OUT / name, title=f"SNAP coverage by state, {TN[p]}s, 2003 to 2023",
                  caption=f"Each dot is a state with a {TN[p]} that year. Boxes show the middle half of states; the line in each box is the median. 2003 to 2023.",
                  source=SRC + "; Ballotpedia",
                  alt=(f"Box plot by year, 2003 to 2023, of SNAP coverage of the poverty population in states with a {TN[p]}. "
                       f"There were {n03} such states in 2003, with a median of {med[2003]:.1f}%, and {n23} in 2023, with a median of {med[2023]:.1f}%."),
                  width="column", data_through="2023", cadence="yearly")

# 22: Arkansas against every state
fig, ax = d4.figure(1600, 1400)
for p in PARTIES:
    d = s23[s23.trifecta == p]
    ax.scatter(d.year, d.coverage * 100, s=60, color=PC[p], alpha=0.22, edgecolor="none", zorder=2)
ar = s23[s23.state == "Arkansas"].sort_values("year")
ax.plot(ar.year, ar.coverage * 100, color=d4.TEXT_MUTED, linewidth=1.2, zorder=3)
ax.scatter(ar.year, ar.coverage * 100, s=110, color=[PC[p] for p in ar.trifecta], edgecolor=d4.TEXT, linewidth=1.2, zorder=4)
year_axes(ax)
a14, a23 = ar.set_index("year").coverage[2014], ar.set_index("year").coverage[2023]
ax.annotate(f"Arkansas, {a14*100:.1f}% in 2014", (2014, a14 * 100), xytext=(2006, 22), textcoords="data", ha="left",
            fontsize=d4.LABEL_PT, fontweight="semibold", color=d4.TEXT, bbox=dict(facecolor="white", edgecolor="none", pad=2),
            arrowprops=dict(arrowstyle="-", color=d4.TEXT_MUTED), zorder=6)
ax.annotate(f"{a23*100:.1f}%", (2023, a23 * 100), xytext=(0, -24), textcoords="offset points", ha="right",
            fontsize=d4.LABEL_PT, fontweight="semibold", color=d4.TEXT)
party_key(ax, 0.0, 1.03)
d4.save(fig, OUT / "22-arkansas.png"); plt.close(fig)
write_csv("22-arkansas", [(int(r.year), round(r.coverage * 100, 1), f"Arkansas ({PNAME[r.trifecta]})") for _, r in ar.iterrows()])
d4.write_meta(OUT / "22-arkansas", title="SNAP coverage in Arkansas and other states, 2003 to 2023",
              caption="Arkansas (outlined dots, colored by party control that year) against every other state (faded dots).",
              source=SRC + "; Ballotpedia",
              alt=(f"Dot chart of every state's SNAP coverage of the poverty population by year, with Arkansas highlighted. Arkansas "
                   f"was {ar.coverage.iloc[0]*100:.1f}% in 2003 and peaked at {a14*100:.1f}% in 2014, then fell to {a23*100:.1f}% in 2023, "
                   f"among the lowest of any state. It had a Republican trifecta from 2015."),
              width="column", data_through="2023", cadence="yearly")

# 23: 2022 state bars colored by party
d = st[st.year == 2022].sort_values("coverage")
fig, ax = d4.figure(1600, 3400)
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
y = np.arange(len(d))
ax.barh(y, d.coverage * 100, color=[PC[p] for p in d.trifecta], height=0.74)
for yy, (_, r) in zip(y, d.iterrows()):
    ax.text(r.coverage * 100 + 1, yy, f"{r.coverage * 100:.1f}%", va="center", fontsize=d4.NOTE_PT - 1, color=d4.TEXT,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=3)
ax.set_yticks(y); ax.set_yticklabels(d.state, fontsize=d4.NOTE_PT - 1, color=d4.TEXT)
ax.axvline(100, color=d4.TEXT_MUTED, linewidth=1.2, zorder=1)
ax.set_xlim(0, 165); ax.set_ylim(-0.7, len(d) - 0.3)
ax.set_xticks(range(0, 161, 20)); ax.set_xticklabels([f"{v}%" for v in range(0, 161, 20)]); ax.xaxis.tick_top()
party_key(ax, 0.0, 1.03, h=0.012)
d4.save(fig, OUT / "23-coverage-2022-party.png"); plt.close(fig)
write_csv("23-coverage-2022-party", [(2022, round(r.coverage * 100, 1), f"{r.state} ({PNAME[r.trifecta]})") for _, r in d.iterrows()])
nr = d[d.trifecta == "Republican"]; nd = d[d.trifecta == "Democratic"]
d4.write_meta(OUT / "23-coverage-2022-party", title="SNAP coverage of the poverty population by state, 2022",
              caption="People on SNAP as a percent of people in poverty, 2022, colored by each state's party control. The line marks 100%.",
              source=SRC + "; Ballotpedia",
              alt=(f"Bar chart of SNAP coverage of the poverty population by state in 2022, colored by party control. "
                   f"{d.iloc[-1].state} is highest at {d.iloc[-1].coverage*100:.1f}% and {d.iloc[0].state} lowest at {d.iloc[0].coverage*100:.1f}%. "
                   f"{int((nr.coverage < 1).sum())} of {len(nr)} Republican trifecta states and {int((nd.coverage < 1).sum())} of {len(nd)} "
                   f"Democratic trifecta states are under 100%."),
              width="column", data_through="2022", cadence="yearly")

# 24: share of counties below each threshold, 2022, by party
c22d = co[(co.year == 2022)].dropna(subset=["coverage"])
TH = [1.25, 1.0, 0.75, 0.5]
groups = [("Democratic", c22d[c22d.trifecta == "Democratic"]), ("Divided", c22d[c22d.trifecta == "Divided"]),
          ("Republican", c22d[c22d.trifecta == "Republican"]), ("All counties", c22d)]
GC = {**PC, "All counties": "#000000"}
fig, ax = d4.figure(1800, 1250)
rows = []
for gi, (g, dd) in enumerate(groups):
    vals = [(dd.coverage < th).mean() * 100 for th in TH]
    xs = np.arange(len(TH)) + (gi - 1.5) * 0.2
    ax.bar(xs, vals, width=0.18, color=GC[g])
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.2, f"{v:.0f}%", ha="center", va="bottom", fontsize=d4.NOTE_PT - 2, color=d4.TEXT)
    rows += [(f"under {int(th*100)}%", round(v, 1), g) for th, v in zip(TH, vals)]
ax.set_xticks(range(len(TH))); ax.set_xticklabels([f"Under {int(th*100)}%" for th in TH])
ax.set_ylim(0, 105); ax.set_yticks(range(0, 101, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)])
party_key(ax, 0.0, 1.04, parties=[g for g, _ in groups], colors=GC)
d4.save(fig, OUT / "24-counties-below-thresholds.png"); plt.close(fig)
write_csv("24-counties-below-thresholds", rows)
v = {(r[2], r[0]): r[1] for r in rows}
d4.write_meta(OUT / "24-counties-below-thresholds", title="Counties below each coverage level, by state party, 2022",
              caption="Percent of counties whose SNAP coverage of the poverty population is under 125%, 100%, 75% and 50%, by the state's party control, 2022.",
              source="U.S. Census Bureau (SAIPE and SAIPE model inputs); Ballotpedia",
              alt=(f"Grouped bar chart of the share of counties below four SNAP coverage levels in 2022. Under 100%: "
                   f"{v[('Democratic','under 100%')]:.0f}% of counties in Democratic trifecta states, {v[('Divided','under 100%')]:.0f}% in divided states, "
                   f"{v[('Republican','under 100%')]:.0f}% in Republican trifecta states and {v[('All counties','under 100%')]:.0f}% of all counties. "
                   f"Under 75%: {v[('Democratic','under 75%')]:.0f}%, {v[('Divided','under 75%')]:.0f}%, {v[('Republican','under 75%')]:.0f}% and "
                   f"{v[('All counties','under 75%')]:.0f}%."),
              width="wide", data_through="2022", cadence="yearly")


# 25-27: counties within each state, 2022 (the Tableau chart; then with Ohio, then Florida, picked out)
order = c22d.groupby("State").coverage.median().sort_values(ascending=False).index.tolist()
SIZE = lambda pov: 8 + 900 * np.sqrt(pov / 1_400_000)


def county_box(name, focus=None):
    fig, ax = d4.figure(2400, 1400)
    for i, s_ in enumerate(order):
        dd = c22d[c22d.State == s_]
        v = dd.coverage * 100
        draw_box(ax, i, v, w=0.62)
        faded = focus is not None and s_ != focus
        ax.scatter(np.full(len(v), i) + (np.random.default_rng(i).random(len(v)) - 0.5) * 0.3, v,
                   s=SIZE(dd.poverty.values), color=[PC[p] for p in dd.trifecta], alpha=0.12 if faded else 0.6,
                   edgecolor="white", linewidth=0.4, zorder=4)
    if focus is not None:
        ax.axvspan(order.index(focus) - 0.5, order.index(focus) + 0.5, color="#e9f1fa", zorder=0)
    ax.set_xticks(range(len(order))); ax.set_xticklabels(order, rotation=90, fontsize=d4.NOTE_PT - 1)
    ax.set_xlim(-0.7, len(order) - 0.3)
    ax.set_ylim(0, 260); ax.set_yticks(range(0, 251, 50)); ax.set_yticklabels([f"{v}%" for v in range(0, 251, 50)])
    ax.axhline(100, color=d4.TEXT_MUTED, linewidth=1, zorder=1)
    party_key(ax, 0.0, 1.04)
    return fig, ax


fig, ax = county_box("25-county-box-2022")
d4.save(fig, OUT / "25-county-box-2022.png"); plt.close(fig)
write_csv("25-county-box-2022", [(2022, round(r.coverage * 100, 1), f"{r.county} ({r.State})") for _, r in c22d.iterrows()])
med = c22d.groupby("State").coverage.median() * 100
d4.write_meta(OUT / "25-county-box-2022", title="SNAP coverage by county and state, 2022",
              caption="Each dot is a county, sized by its number of people in poverty and colored by the state's party control. Boxes show the middle half of each state's counties; states are sorted by their median county.",
              source="U.S. Census Bureau (SAIPE and SAIPE model inputs); Ballotpedia",
              alt=(f"Box plot of county SNAP coverage of the poverty population within each state in 2022, sorted by the median county. "
                   f"{order[0]} has the highest median county ({med[order[0]]:.1f}%) and {order[-1]} the lowest ({med[order[-1]]:.1f}%). "
                   f"Most states have counties both above and below 100%."),
              width="full", data_through="2022", cadence="yearly")

for nm, focus, county in (("26-county-box-ohio", "Ohio", None), ("27-county-box-florida", "Florida", "12086")):
    fig, ax = county_box(nm, focus)
    i = order.index(focus); dd = c22d[c22d.State == focus]
    q1, mdn, q3, lo, hi = boxstats(dd.coverage * 100)
    if county is None:
        txt = f"Ohio counties\nUpper whisker {hi:.1f}%\nUpper quartile {q3:.1f}%\nMedian {mdn:.1f}%\nLower quartile {q1:.1f}%\nLower whisker {lo:.1f}%"
        ax.annotate(txt, (i, mdn), xytext=(i + 1.2, 215), fontsize=d4.NOTE_PT, color=d4.TEXT, va="top",
                    bbox=dict(facecolor="white", edgecolor=d4.GRID, pad=6), arrowprops=dict(arrowstyle="-", color=d4.TEXT_MUTED))
        alt_tail = (f"Ohio is picked out: its counties have a median of {mdn:.1f}%, a middle half from {q1:.1f}% to {q3:.1f}%, "
                    f"and whiskers from {lo:.1f}% to {hi:.1f}%.")
    else:
        r = dd[dd.fips == county].iloc[0]
        ax.annotate(f"Miami-Dade, {r.coverage*100:.1f}%", (i, r.coverage * 100), xytext=(i + 1.2, 215), fontsize=d4.LABEL_PT,
                    fontweight="semibold", color=d4.TEXT, va="center", arrowprops=dict(arrowstyle="-", color=d4.TEXT_MUTED))
        alt_tail = (f"Florida is picked out: its counties have a median of {mdn:.1f}%, and Miami-Dade, its largest dot, is "
                    f"{r.coverage*100:.1f}%, well above every other Florida county.")
    d4.save(fig, OUT / f"{nm}.png"); plt.close(fig)
    write_csv(nm, [(2022, round(r_.coverage * 100, 1), f"{r_.county} ({r_.State})") for _, r_ in dd.iterrows()])
    d4.write_meta(OUT / nm, title=f"SNAP coverage by county and state, 2022, {focus} highlighted",
                  caption=f"The county chart above, with {focus}'s counties picked out.",
                  source="U.S. Census Bureau (SAIPE and SAIPE model inputs); Ballotpedia",
                  alt=f"Box plot of county SNAP coverage of the poverty population within each state in 2022. " + alt_tail,
                  width="full", data_through="2022", cadence="yearly")

# 28: every state by year, colored by party (the Tableau state box plot)
fig, ax = d4.figure(1600, 1400)
for y in YRS:
    v = s23[s23.year == y]
    draw_box(ax, y, v.coverage * 100)
    ax.scatter(np.full(len(v), y), v.coverage * 100, s=55, color=[PC[p] for p in v.trifecta], alpha=0.8,
               edgecolor="white", linewidth=0.6, zorder=4)
year_axes(ax)
party_key(ax, 0.0, 1.03)
d4.save(fig, OUT / "28-state-box-all.png"); plt.close(fig)
write_csv("28-state-box-all", [(int(r.year), round(r.coverage * 100, 1), f"{r.state} ({PNAME[r.trifecta]})") for _, r in s23.iterrows()])
m03, m23 = s23[s23.year == 2003].coverage.median() * 100, s23[s23.year == 2023].coverage.median() * 100
d4.write_meta(OUT / "28-state-box-all", title="State SNAP coverage of the poverty population, 2003 to 2023",
              caption="Each dot is a state, colored by party control that year. Boxes show the middle half of states; the line in each box is the median.",
              source=SRC + "; Ballotpedia",
              alt=(f"Box plot by year of SNAP coverage of the poverty population in the 50 states, 2003 to 2023, with each state colored "
                   f"by party control. The median state rose from {m03:.1f}% in 2003 to {m23:.1f}% in 2023."),
              width="column", data_through="2023", cadence="yearly")
print("charts written to", OUT)


# ---------- carousel copies: the site draws a carousel slide's caption over the bottom of the picture
# (public/scss/_carousel.scss, .slide-source: position absolute, bottom 0), so each carousel chart gets
# white space at the bottom for its one-line caption.
from PIL import Image as _Im
for _p in sorted(OUT.glob("*.png")):
    if _p.stem.endswith("-carousel") or not (_p.stem[:2].isdigit() and (4 <= int(_p.stem[:2]) <= 13 or 19 <= int(_p.stem[:2]) <= 21)):
        continue
    _im = _Im.open(_p).convert("RGB"); _pad = round(_im.height * 0.06)
    _out = _Im.new("RGB", (_im.width, _im.height + _pad), "white"); _out.paste(_im, (0, 0))
    _out.save(OUT / f"{_p.stem}-carousel.png")
