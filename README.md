# SNAP coverage of people in or near poverty

Data 4 The People. A rebuild of the December 18, 2025 post "Has America given up
fighting the War on Poverty?" and its four interactive pages, with newer data.
Work in progress.

## What it shows

For each state (2003 to 2025) and county (2003 to 2024), the number of people on
SNAP compared with the number of people with income under 130% of the poverty
line, SNAP's federal gross income limit for most households. The 2025 post's
measure (people under 100% of the poverty line) is kept beside it.

## What's in the repo

- `scripts/` fetch, parse and build scripts (Python)
- `data/processed/` the joined state and county tables
- `DATASETS.md` every source, its limits, and how we handle them
- `TIEOUT.md` checks of every number against the sources and the 2025 post

## Data sources

- U.S. Census Bureau, Small Area Income and Poverty Estimates (SAIPE)
- U.S. Census Bureau, American Community Survey, ratio of income to poverty level
- USDA Food and Nutrition Service, SNAP state monthly participation
- U.S. Census Bureau, SAIPE model input data: county SNAP recipients
- USDA Economic Research Service, SNAP Policy Database; USDA FNS, BBCE chart
- Ballotpedia, state government trifectas

## How to rebuild

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cd scripts
python fetch_saipe.py && python fetch_snap.py && python fetch_acs.py
python fetch_pums_check.py && python fetch_policy.py
python parse_snap.py && python parse_trifecta.py && python build.py
```

A Census API key is read by `d4tp_env.py`; see `scripts/common.py`.

## Method notes

Coverage = average monthly SNAP recipients in a calendar year ÷ people under
130% of the poverty line. The 130% count is the SAIPE poverty count times the
American Community Survey's ratio of people under 130% to people under 100%.
It is a reach ratio, not a participation rate. Details in `DATASETS.md`.
