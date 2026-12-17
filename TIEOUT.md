# Tie-out

Claude's own tie-out. The independent tie-out by a fresh agent is recorded
separately at the end, when it runs.

## A. The 2025 post, recomputed (100% measure)

Recomputed from today's files with `scripts/build.py` (`cov100`, unscaled
county counts unless noted). Status: match, differs, or open.

| # | 2025 post says | Recomputed | Status |
|---|---|---|---|
| A1 | California 2003: 35.8%, last of all states | 35.8% | match |
| A2 | Arkansas: 90.3% (2014) to 53.9% (2023) | 90.3%, 53.9% | match |
| A3 | Florida 2022: 105%; 2,770,789 in poverty; 2,913,561 on SNAP | 105.2%; 2,770,789; 2,913,561 | match |
| A4 | Massachusetts 2023 153.8%, Oregon 146.0%, Ohio 92.2%, Wyoming 49.5% | same | match |
| A5 | 2023: half the states under 100% | 25 of 50 | match |
| A6 | 2023: 17 states under 80% | 16 (the post's own bar chart shows 16) | differs: text slip in 2025 post |
| A7 | 2023: 7 states under 70% | 7 | match |
| A8 | SNAP in divided states: 21.6M of 41.5M (2010) | 21.3M of 41.5M | differs by 0.3M: the 2025 table coded Iowa 2010 as divided (it was a Democratic trifecta); see A16 |
| A9 | 12.1M of 45.2M (2011); 8.2M of 41.7M (2023) | 12.1M of 45.2M; 8.2M of 41.7M | match |
| A10 | 2022: 1,971 of 3,142 counties under 100% (63%) | 1,972 of 3,143 (62.7%) unscaled; 2,023 of 3,143 scaled | differs by 1 county unscaled (file vintage); scaling moves it more |
| A11 | Miami-Dade 2022: 158.4%; 381,423 in poverty; 604,250 on SNAP | 158.4%; 381,423; 604,250 (unscaled); 154.2% scaled | match unscaled |
| A12 | Cook County 2022: 140.3% | 140.3% unscaled | match |
| A13 | Miami-Dade highest of counties with more than 100,000 in poverty | yes (Milwaukee 154.0%, Suffolk 153.5% next) | match |
| A14 | Florida 2022 without Miami-Dade: 97% | 96.6% the 2025 way (state total minus county value, two sources); 100.0% from county sums alone; 97.3% scaled | open: the result depends on mixing sources; the gap to 100% is within the county-file noise |
| A15 | 2022: 12% of Democratic-trifecta and 44% of Republican-trifecta counties under 75% | 12.4%, 44.4% | match |

## A2. The 2025 Tableau data, row by row (100% measure)

The four 2025 workbooks were downloaded from Tableau Public and their data
extracts read in full (`data/raw/old_tableau/`, `scripts/compare_2025.py`).
States: 1,100 state-years, 2003 to 2024. Counties: 65,967 county-years, 2003 to 2023.

| # | Check | Result | Status |
|---|---|---|---|
| A16 | Trifecta, 1,100 state-years | 18 differ. The 2025 table had Iowa 2007-2010, Louisiana 2004-2007, Oklahoma 2003-2004, New Hampshire 2003-2004 and Nevada 2015-2016 as divided (all were one-party trifectas), and Kansas 2003-2006 as Republican (a Democratic governor, so divided). The rebuild (Ballotpedia) is right in all 18. | 2025 table wrong |
| A17 | State poverty counts | all 1,100 identical | match |
| A18 | State coverage | identical except 2019 (46 states, the January and February 2019 drop; Washington -10.3 pts, Michigan -8.2, Vermont -7.7, Delaware -1.2, the rest under 1 pt) and Maryland 2023 (+0.5 pt, FNS revised the counts) | explained |
| A19 | SNAP as % of residents | the 2025 denominator ran 2.7% below the Census July 1 population (median), so the 2025 percentages ran about 0.3 pt higher | method change |
| A20 | County poverty and July SNAP counts | identical, except Kalawao (2025 had 0 in poverty, the rebuild leaves it blank) and 6 county-years in AK and SD that were blank in 2025 and are filled by the county code fix (B12) | match |
| A21 | County coverage | the rebuild scales July counts to the state calendar-year average; the 2025 work used July as is. Median change 2.1 pts; 2,113 county-years move 10 pts or more. Counties under 100% change by -167 (2017) to +419 (2009). | method change |
| A22 | State-years where scaling moves every county 15% or more | LA 2005 (+37%), MS 2005 (+17%), LA 2008 (+15%): hurricane disaster SNAP after July. MO 2007 (-22%), MO 2006 (-18%), ID 2009, UT 2008, RI 2009, AK 2022 (-15% to -16%): county July totals well above the state's yearly average; cause not found | open, for Eric |

## B. Method checks

| # | Check | Result |
|---|---|---|
| B1 | Calendar-year vs fiscal-year SNAP averages | Calendar year reproduces the 2025 post; fiscal year does not (e.g., Florida 2022 102.8% FY) |
| B2 | 130% straight-line estimate vs exact microdata (ratio of under-130% to under-100%), 51 states x 6 years | interpolation error alone: median 0.6%, largest 3.2%, no lean (mean -0.07%) |
| B3 | Published table vs microdata, same bins | median 0.6% to 1.0% (microdata is a subsample) |
| B4 | County July totals vs state calendar-year average | median gap 2.6%, 90th percentile 8.1% |
| B5 | January and February 2019 national SNAP persons | February 7.42M (artifact); January 40.56M vs 38.59M in December and 37.60M in March (inflated); both footnoted by FNS for the shutdown early issuance, both dropped; 2019 averages 10 months. US 2019 coverage 94.9% (100%), 68.4% (130%) |
| B6 | Ballotpedia footnoted years (MS 2007, WA 2017, WV 2017) | Divided with or without the footnote |
| B7 | Build guards | 51 states every year; no duplicate keys; 130% ratio present 2005-2025 |
| B8 | Our 2022 coverage (130%) vs USDA participation rate among eligible people, FY2022 | rank correlation 0.70 (0.55 leaving out the 10 states USDA caps at 100%); both put Arkansas, Wyoming, Idaho, Montana, Utah near the bottom; biggest gaps Iowa and Nebraska (low on ours, 93-98% on USDA's) |
| B9 | 130% vs 100% measure, 2025 state ranks | rank correlation 0.994 |
| B10 | BBCE parse | November 2026 chart: 41 states + DC (chart's 44 include Guam, Virgin Islands); 9 without. December 2025 page: 43 states + DC (page's 46); 7 without. Differences: Idaho, Indiana (130% in 2025, none in 2026), Arizona (185% to 200%). The August 2025 PDF chart omits New Hampshire; the page and ERS list it. Arkansas and New York have two limits; hover card states both |
| B12 | County codes that change before SAIPE's (AK 2007, 2008, 2014, 2019; SD 2014) | new code's July count folded into SAIPE's older county; after the fix Dewey SD 2014 150.6% (was 164.6%), Bethel AK 2014 183.6% (was 194.0%), Anchorage 2014 103.5% (was 109.4%) on the 100% measure, matching the independent tie-out |
| B13 | Independent tie-out (fresh agent, December 15, 2026) | states, US, 2026 partial year, trifectas 2003-2025, BBCE, all chart CSVs matched; county error in B12 found and fixed; Jan 2019 (B5) and wording fixes applied |
| B14 | 2019 policy comparison (ERS policy data) | median 130% coverage 70.8% with BBCE vs 58.3% without; certification length rank correlation 0.32 |
| B11 | Viz checker (`d4tp_viz_check.py`) | map embed at 780px and spread embed at 1280px: ok at 360, 600, 780, 1100 for every state tested |

## C. Numbers planned for the post (2025 unless noted)

| # | Figure | Value | Source of check |
|---|---|---|---|
| C1 | National coverage, people under 130% | 77.7% (41.3M on SNAP; 53.1M under 130%) | build.py, state sums |
| C2 | Lowest and highest states | Wyoming 35.9%; Oregon 119.2%, Massachusetts 118.9% | coverage_state.csv |
| C3 | States without broad eligibility at the end of 2025 (Dec 2025 page), median 2025 coverage | 50.9% (7 states) vs 84.6% for 27 states with a 200% limit | bbce_2025.csv |
| C4 | SNAP change, August 2025 to August 2026 | 41.36M to 35.81M, -13.4%; every state fell; Arizona -48.8% | snap_state_monthly.csv (preliminary FNS data) |
| C5 | SNAP, % of residents, US | 12.4% (2024), 12.1% (2025), 10.8% (2026, January to August, preliminary, over 2025 population) | coverage_state.csv, population.csv, snap_state_monthly.csv |
| C6 | Poverty, % of residents, US | 11.9% (2024), 11.5% (2025) | same |
