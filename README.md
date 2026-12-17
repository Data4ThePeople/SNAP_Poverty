# SNAP coverage of people in or near poverty

Data 4 The People. A rebuild of the December 18, 2025 post "Has America given up
fighting the War on Poverty?" and its four interactive pages, with newer data.
Work in progress.

Explorer: https://data4thepeople.github.io/SNAP_Poverty/dist/

## What it shows

For each state (2003 to 2025) and county (2003 to 2024), the number of people on
SNAP compared with the number of people with income under 130% of the poverty
line, SNAP's federal gross income limit for most households. The 2025 post's
measure (people under 100% of the poverty line) is kept beside it, along with
SNAP recipients and people in poverty as a percent of residents. SNAP as a
percent of residents also runs through August 2026 for states (preliminary).

One explorer file (`dist/index.html`) shows all of it: a state or county map
with a year slider and a play button, and the spread of counties within each
state. Every control is saved in the address, so one file serves several
embeds.

## What's in the repo

- `scripts/` fetch, parse and build scripts (Python)
- `data/processed/` the joined state and county tables
- `dist/index.html` the explorer, one self-contained file
- `charts/` static charts (PNG, CSV and description for each)
- `DATASETS.md` every source, its limits, and how we handle them
- `TIEOUT.md` checks of every number against the sources and the 2025 post,
  including a row-by-row comparison with the 2025 data (`scripts/compare_2025.py`)

## Data sources

- U.S. Census Bureau, Small Area Income and Poverty Estimates (SAIPE)
- U.S. Census Bureau, American Community Survey, ratio of income to poverty level
- USDA Food and Nutrition Service, SNAP state monthly participation
- U.S. Census Bureau, SAIPE model input data: county SNAP recipients
- U.S. Census Bureau, Population Estimates and cartographic boundary files
- USDA Economic Research Service, SNAP Policy Database; USDA FNS, BBCE chart
- Ballotpedia, state government trifectas

## How to rebuild

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cd scripts
python fetch_saipe.py && python fetch_snap.py && python fetch_acs.py
python fetch_pop.py && python fetch_pums_check.py && python fetch_policy.py
python parse_snap.py && python parse_trifecta.py && python parse_bbce.py
python parse_usda_rates.py && python build_geo.py && python build.py
python build_viz.py && python static_charts.py
```

A Census API key is read by `d4tp_env.py`; see `scripts/common.py`.

## Method notes

Coverage = average monthly SNAP recipients in a calendar year ÷ people under
130% of the poverty line. The 130% count is the SAIPE poverty count times the
American Community Survey's ratio of people under 130% to people under 100%.
It is a reach ratio, not a participation rate. Details in `DATASETS.md`.
