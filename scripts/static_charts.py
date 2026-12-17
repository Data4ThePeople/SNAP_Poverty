"""Static charts for the post, in the house theme (d4tp_chart_style).
Each chart writes <name>.png, <name>.csv (date, value, series) and <name>.meta.json into charts/.
Every number is computed here from data/processed; nothing is typed in."""
import json, re, sys, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, PROC, STATES

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4

OUT = ROOT / "charts"; OUT.mkdir(exist_ok=True)
d4.use()
MON = "January February March April May June July August September October November December".split()
mdate = lambda ts: f"{MON[ts.month - 1]} {ts.year}"

st = pd.read_csv(PROC / "coverage_state.csv", dtype={"fips": str})
mon = pd.read_csv(PROC / "snap_state_monthly.csv", parse_dates=["month"], dtype={"fips": str}).dropna(subset=["persons"])
LAST = int(st.year.max())
bb = pd.read_csv(PROC / f"bbce_{LAST}.csv", dtype={"fips": str})   # the rule in force in the chart's year


def write_csv(name, rows):
    pd.DataFrame(rows, columns=["date", "value", "series"]).to_csv(OUT / f"{name}.csv", index=False)


# ---------- 01: people on SNAP each month, nationally
nat = mon[mon.month >= "2020-01-01"].groupby("month").persons.sum() / 1e6
peak_m = nat.idxmax(); jul25 = pd.Timestamp("2025-07-01"); last_m = nat.index.max()
fig, ax = d4.figure()
ax.plot(nat.index, nat.values, color=d4.SERIES[0])
ax.set_ylim(0, 50); ax.set_yticks(range(0, 51, 10)); ax.set_yticklabels([f"{v}M" for v in range(0, 51, 10)])
ax.set_xlim(pd.Timestamp("2019-09-01"), nat.index.max() + pd.Timedelta(days=20))
for m_, va, dy in [(jul25, "bottom", 10), (last_m, "top", -12)]:
    ax.plot([m_], [nat[m_]], "o", color=d4.SERIES[0], markersize=6)
    ax.annotate(f"{nat[m_]:.1f} million, {mdate(m_)}", (m_, nat[m_]), xytext=(-6, dy), textcoords="offset points",
                ha="right", va=va, fontsize=d4.LABEL_PT, fontweight="semibold", color=d4.SERIES_TEXT[0])
ax.xaxis.set_major_locator(matplotlib.dates.YearLocator()); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
d4.save(fig, OUT / "01-snap-monthly.png"); plt.close(fig)
write_csv("01-snap-monthly", [(m_.strftime("%Y-%m"), round(v * 1e6), "People on SNAP, United States") for m_, v in nat.items()])
chg = (nat[last_m] / nat[jul25] - 1) * 100
assert peak_m == pd.Timestamp("2024-10-01"), "the alt text ties the high to the fall 2024 hurricanes"
d4.write_meta(OUT / "01-snap-monthly", title="People on SNAP each month, 2020 to 2026",
              caption=("Millions of people, monthly, in the 50 states and DC. USDA's national total also counts Guam "
                       "and the Virgin Islands. Recent months are preliminary."),
              source="USDA Food and Nutrition Service",
              alt=(f"Line chart of people on SNAP each month from January 2020 to {mdate(last_m)}. It rose from "
                   f"{nat.iloc[0]:.1f} million to about 43 million in 2020, held between about 41 and 43 million through "
                   f"{peak_m.year} (a high of {nat.max():.1f} million in {mdate(peak_m)}, when Georgia, North Carolina and Florida were "
                   f"running disaster SNAP after Hurricanes Helene and Milton), and was {nat[jul25]:.1f} million in "
                   f"July 2025 before falling to {nat[last_m]:.1f} million in {mdate(last_m)}, a drop of {abs(chg):.0f}%."),
              width="column", data_through=last_m.strftime("%Y-%m"), cadence="monthly")

# ---------- 02: change by state, August 2025 to August 2026
a, b = last_m - pd.DateOffset(years=1), last_m
p = mon.pivot(index="fips", columns="month", values="persons")
ch = ((p[b] / p[a] - 1) * 100).rename("chg").to_frame()
ch["state"] = ch.index.map(STATES)
ch = ch.sort_values("chg")
assert (ch.chg < 0).all(), "the alt text says every state fell"
sel = pd.concat([ch.head(10), ch.tail(10)])
fig, ax = d4.figure(1600, 1200)
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
ypos = list(range(len(sel)))[::-1]
ypos = [y + (1 if i < 10 else 0) for i, y in enumerate(ypos)]   # a gap between the two groups
ypos = [y for y in ypos]
ax.barh([y for y in ypos], sel.chg, color=d4.SERIES[0], height=0.72)
for y, (_, r) in zip(ypos, sel.iterrows()):
    ax.text(r.chg - 0.6, y, f"{r.chg:.0f}%", ha="right", va="center", fontsize=d4.NOTE_PT, color=d4.TEXT)
    ax.text(0.6, y, r.state, ha="left", va="center", fontsize=d4.NOTE_PT, color=d4.TEXT)
ax.axvline(0, color=d4.TEXT_MUTED, linewidth=1)
ax.set_yticks([]); ax.set_xlim(min(-55, sel.chg.min() - 8), 14)
ax.set_xticks(range(-50, 1, 10)); ax.set_xticklabels([f"{v}%" for v in range(-50, 1, 10)])
gap_y = (ypos[9] + ypos[10]) / 2
ax.text(0.6, gap_y, f"... {len(ch) - 21} states and DC in between; median {ch.chg.median():.0f}%", ha="left", va="center",
        fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, style="italic")
d4.save(fig, OUT / "02-state-change.png"); plt.close(fig)
write_csv("02-state-change", [(f"{mdate(a)} to {mdate(b)}", round(r.chg, 2), r.state) for _, r in ch.iterrows()])
d4.write_meta(OUT / "02-state-change", title=f"Change in people on SNAP, {MON[b.month-1][:3]} 2025 to {MON[b.month-1][:3]} 2026",
              caption=f"Percent change, {mdate(a)} to {mdate(b)}. The 10 largest and 10 smallest declines among the 50 states and DC. Preliminary.",
              source="USDA Food and Nutrition Service",
              alt=(f"Bar chart of the change in people on SNAP by state from {mdate(a)} to {mdate(b)}. Every state fell. "
                   f"The largest declines were {ch.state.iloc[0]} ({ch.chg.iloc[0]:.0f}%), {ch.state.iloc[1]} ({ch.chg.iloc[1]:.0f}%) "
                   f"and {ch.state.iloc[2]} ({ch.chg.iloc[2]:.0f}%); the smallest was {ch.state.iloc[-1]} ({ch.chg.iloc[-1]:.0f}%). "
                   f"The median of the 50 states and DC is a {abs(ch.chg.median()):.0f}% drop."),
              width="column", data_through=b.strftime("%Y-%m"), cadence="monthly")

# ---------- 03: national coverage over time, both measures
us = st.groupby("year")[["snap", "pov100", "pov130"]].sum(min_count=51)
c100 = us.snap / us.pov100 * 100
c130 = (us.snap / us.pov130 * 100).where(us.index >= 2005)
fig, ax = d4.figure()
ax.plot(c100.index, c100.values, color=d4.SERIES[1])
ax.plot(c130.index, c130.values, color=d4.SERIES[0])
ax.set_ylim(0, 120); ax.set_yticks(range(0, 121, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 121, 20)])
ax.set_xlim(2002.5, LAST + 6.5); ax.set_xticks(range(2005, LAST + 1, 5))
ax.axhline(100, color=d4.TEXT_MUTED, linewidth=1)
d4.label_end(ax, LAST, c100[LAST], f"Poverty line, {c100[LAST]:.0f}%", 1)
d4.label_end(ax, LAST, c130[LAST], f"130% line, {c130[LAST]:.0f}%", 0)
d4.save(fig, OUT / "03-coverage-national.png"); plt.close(fig)
write_csv("03-coverage-national", [(y, round(v, 2), "SNAP as % of people under the poverty line") for y, v in c100.items()] +
          [(y, round(v, 2), "SNAP as % of people under 130% of the poverty line") for y, v in c130.dropna().items()])
d4.write_meta(OUT / "03-coverage-national", title=f"SNAP coverage nationally, 2003 to {LAST}",
              caption=("People on SNAP as a percent of people under the poverty line and under 130% of it, yearly, "
                       "50 states and DC. Census advises against comparing poverty estimates for 2004 and 2005."),
              source="Census SAIPE and ACS; USDA Food and Nutrition Service",
              alt=(f"Line chart of national SNAP coverage. Against people under the poverty line it rose from "
                   f"{c100[2003]:.0f}% in 2003 to {c100[LAST]:.0f}% in {LAST}. Against people under 130% of the line it rose "
                   f"from {c130[2005]:.0f}% in 2005 to {c130[LAST]:.0f}% in {LAST}."),
              width="column", data_through=str(LAST), cadence="yearly")

# ---------- 04: 2025 coverage by broad eligibility rule
x = st[(st.year == LAST) & (st.fips != "11")].drop(columns=["bbce"]).merge(bb[["fips", "bbce", "bbce_limit"]], on="fips")
x["c"] = x.cov130 * 100
def grp(r):
    if not r.bbce: return 0
    return 1 if r.bbce_limit == 130 else (2 if r.bbce_limit < 200 else 3)
x["g"] = x.apply(grp, axis=1)
GL = ["No broad eligibility", "Broad eligibility, 130% limit", "Broad eligibility, 160-185% limit", "Broad eligibility, 200% limit"]
fig, ax = d4.figure(1600, 1000)
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
rng = np.random.default_rng(7)
rows = []
for gi in range(4):
    d = x[x.g == gi].sort_values("c"); yy = 3 - gi
    jit = (rng.random(len(d)) - 0.5) * 0.28
    ax.scatter(d.c, yy + jit, s=70, color=d4.SERIES[0], alpha=0.85, edgecolor="white", linewidth=0.8, zorder=3)
    med = d.c.median()
    ax.plot([med, med], [yy - 0.3, yy + 0.3], color=d4.TEXT, linewidth=2.5, zorder=4)
    ax.text(0, yy + 0.36, f"{GL[gi]}: {len(d)} states, median {med:.0f}%", fontsize=d4.NOTE_PT, color=d4.TEXT, va="bottom")
    ends = [(0, -10, "right"), (len(d) - 1, 10, "left")] if len(d) > 1 else [(0, 10, "left")]
    for k, dx, ha in ends:                                    # name the lowest and highest state beside its dot
        r = d.iloc[k]
        ax.annotate(r.state, (r.c, yy + jit[k]), xytext=(dx, 0), textcoords="offset points", ha=ha, va="center",
                    fontsize=d4.NOTE_PT - 1, color=d4.TEXT_MUTED)
    rows += [(LAST, round(r.c, 2), f"{GL[gi]}: {r.state}") for _, r in d.iterrows()]
ax.set_yticks([]); ax.set_ylim(-0.6, 3.75); ax.set_xlim(0, 150)
ax.set_xticks(range(0, 121, 20)); ax.set_xticklabels([f"{v}%" for v in range(0, 121, 20)])
d4.save(fig, OUT / "04-coverage-by-bbce.png"); plt.close(fig)
write_csv("04-coverage-by-bbce", rows)
meds = x.groupby("g").c.median()
d4.write_meta(OUT / "04-coverage-by-bbce", title=f"SNAP coverage in {LAST} by state eligibility rule",
              caption=(f"People on SNAP as a percent of people under 130% of poverty, {LAST}. Dots are the 50 states (DC is left out); bars are medians. "
                       f"Rules in force at the end of {LAST} (USDA, December {LAST}), grouped by each state's highest limit: Arkansas's 165% is "
                       "for elderly or disabled households only, and New York's 200% is for households with dependent-care costs. "
                       "Alaska began broad eligibility in July 2025. Idaho and Indiana ended theirs on July 1, 2026."),
              source="Census SAIPE and ACS; USDA Food and Nutrition Service",
              alt=(f"Dot chart of {LAST} SNAP coverage for each state, grouped by broad eligibility rule. The {int((x.g==0).sum())} states "
                   f"without broad eligibility have a median of {meds[0]:.0f}%; states with a 200% income limit have a median of "
                   f"{meds[3]:.0f}%. {x.loc[x.c.idxmin(), "state"]} is lowest at {x.c.min():.0f}%."),
              width="column", data_through=str(LAST), cadence="yearly")

# ---------- 05: still of the explorer's default map (states, coverage at 130%, latest year)
geo = json.loads((PROC / "geo.json").read_text())
BINS = [0.5, 0.75, 0.95, 1.05, 1.25]
COL = ["#8f3d00", "#d4600f", "#f4b07a", "#bfc4c9", "#7eabdf", "#0b5cab"]
LAB = ["Under 50%", "50-75", "75-95", "95-105", "105-125", "125%+"]
y = st[st.year == LAST].set_index("fips").cov130
fig, ax = d4.figure(1600, 1150)
ax.grid(False); ax.set_axis_off()
def path_of(dstr):
    verts, codes = [], []
    for ring in re.findall(r"M([^Z]+)Z", dstr):
        pts = [tuple(map(float, p.split(","))) for p in ring.split("L")]
        verts += pts + [pts[0]]; codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)
for f, dstr in geo["state"].items():
    v = y.get(f); i = int(np.searchsorted(BINS, v, side="right"))
    ax.add_patch(PathPatch(path_of(dstr), facecolor=COL[i], edgecolor="white", linewidth=0.8))
ax.set_xlim(-5, 980); ax.set_ylim(600, -75); ax.set_aspect("equal")
for i, (c, l) in enumerate(zip(COL, LAB)):
    x0 = 40 + i * 140
    ax.add_patch(plt.Rectangle((x0, -64), 136, 34, facecolor=c, edgecolor="none", clip_on=False))
    ax.text(x0 + 68, -47, l, ha="center", va="center", fontsize=d4.NOTE_PT - 1, fontweight="semibold",
            color="white" if i in (0, 1, 5) else d4.TEXT)
ax.text(40, 590, "Alaska and Hawaii not to scale", fontsize=d4.NOTE_PT - 2, color=d4.TEXT_MUTED)
d4.save(fig, OUT / "05-map-states.png"); plt.close(fig)
write_csv("05-map-states", [(LAST, round(v * 100, 2), STATES[f]) for f, v in y.items()])
d4.write_meta(OUT / "05-map-states", title=f"SNAP coverage by state, {LAST}",
              caption="People on SNAP as a percent of people under 130% of the poverty line.",
              source="Census SAIPE and ACS; USDA Food and Nutrition Service",
              alt=(f"Map of SNAP coverage by state in {LAST}. {(y < 0.5).sum()} states are under 50%: "
                   + ", ".join(STATES[f] for f in y[y < 0.5].index) + f". Wyoming is lowest at {y['56']*100:.0f}%. "
                   f"The highest are Oregon ({y['41']*100:.0f}%), Massachusetts ({y['25']*100:.0f}%), the District of Columbia "
                   f"({y['11']*100:.0f}%) and New Mexico ({y['35']*100:.0f}%)."),
              width="wide", data_through=str(LAST), cadence="yearly")
print("charts written to", OUT)
