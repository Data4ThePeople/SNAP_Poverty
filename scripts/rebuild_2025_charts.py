"""Rebuild the December 18, 2025 post's charts in the house design (CHARTS.md, "Rebuilding an older chart").

Only the look changes. Every number comes from the 2025 Tableau extracts (data/raw/old_tableau/, the data
the 2025 charts were drawn from; trimmed copies in data/processed/2025_*.csv), so each value matches the
old chart. The poverty-line measure, years and chart types stay as they were.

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
d4.write_meta(OUT / "14-map-states-2023", title="SNAP coverage of the poverty population by state, 2023",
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
print("charts written to", OUT)
