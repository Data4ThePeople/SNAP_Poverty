# Datasets

One section per dataset. Written December 15, 2026, before the analysis, and
kept current as the work turns up more. The post's method note draws from it.

## The measure

**SNAP coverage** = average people on SNAP in a calendar year ÷ people with
family income under 130% of the federal poverty line in that year.

130% is SNAP's federal gross income limit for most households. The 2025 post
divided by people under 100% of the poverty line, because a reliable count under
130% was not at hand. The 100% version is kept next to the new one in every
table, so the 2025 numbers can still be checked (`TIEOUT.md`).

This is a reach ratio, not a participation rate. SNAP counts people above 130%
of poverty (states with broad eligibility go to 200%; households with an older
or disabled member have no gross limit), and some people under 130% are not
eligible (asset limits, many noncitizens, most college students, people who
fail work rules). USDA's own participation rate among eligible people is used as
a check on the ratio, not as a substitute.

How the 130% count is built: Census's official poverty count (SAIPE, under
100%) times the ratio of people under 130% to people under 100% in the American
Community Survey for the same place. States use the 1-year survey; counties use
the 5-year survey ending that year. This keeps SAIPE, the count the 2025 post
used, as the base, and borrows from the survey only the shape of incomes just
above the line.

United States totals are sums of the 50 states and DC (SNAP, the poverty count
and the 130% count), not Census's own US rows. The poverty sum is within 5
people of SAIPE's US row; coverage differs by 0.01 points or less.

## SAIPE poverty estimates (Census Bureau)

**What it is.** Model-based estimates of people in poverty (all ages) and the
poverty rate, for the U.S., states and counties, one row per place and year.

**Where it comes from.** Census API, `timeseries/poverty/saipe`, fields
`SAEPOVALL_PT` and its 90% bounds, `SAEPOVRTALL_PT`. `scripts/fetch_saipe.py`.
Free key (`CENSUS_API_KEY`).

**Version and vintage.** Annual. The 2025 estimates were released December 10,
2026. Each year is published once and not revised.

**Coverage.** 2003 to 2025 in this project (the API starts earlier, but the
2025 post started at 2003 and the 130% ratio starts later anyway). 50 states,
DC, and about 3,140 counties. Every county value is modeled: Census blends the
county's direct survey estimate with a regression on tax, SNAP and census data,
weighting the survey less where its sample is thin; counties with no sampled
poor children get the model alone. County estimates are then scaled to add to
the state estimate, and states to the national survey total.

**Changes over time.** Through 2004 the model used the Current Population
Survey; from 2005 it uses the American Community Survey. Comparisons across
2004-2005 carry that break. Connecticut moved from 8 counties to 9 planning
regions in 2022 (see county SNAP below). Alaska and Virginia redrew a few
county-equivalents over the period.

**Suppressed, censored or masked values.** None.

**Missing data.** None for states. Kalawao County, Hawaii (15005) has no
estimates in any year and is left out of the county views.

**Revisions.** None. Pinned to what the API returned on December 15, 2026.

**Units and rounding.** People, whole numbers; rates to one decimal.

**Known quirks.** SAIPE models SNAP recipients as one of its inputs, so a
county's poverty estimate is partly built from its SNAP count. That ties the
numerator and denominator together a little; it is a reason not to read small
county differences.

**Uncertainty.** 90% confidence intervals published for every value. They are
wide for small counties: in some, the upper bound is twice the lower. The viz
shows them in the hover card.

**License and attribution.** Public domain. Credit "U.S. Census Bureau, SAIPE."

## American Community Survey: ratio of income to poverty level (Census Bureau)

**What it is.** People by family income as a share of the poverty line, in
bins. Used only for the ratio of people under 130% to people under 100%.

**Where it comes from.** Census API. States: 1-year table B17002 (bins at .50,
.75, 1.00, 1.25, 1.50, 1.75, 1.85, 2.00 and up). Counties: 5-year table C17002
(bins at .50, 1.00, 1.25, 1.50, 1.85, 2.00). `scripts/fetch_acs.py`. Exact
person-level check from 1-year microdata (PUMS, `POVPIP`):
`scripts/fetch_pums_check.py`.

**Version and vintage.** 1-year: 2005 to 2025 (2025 released September 2026).
5-year: periods ending 2009 to 2024; the 2021-2025 release is not yet out.

**Coverage.** The poverty universe: excludes people in institutions, military
barracks and college dorms, and unrelated children under 15. SNAP counts some of
these people (for example, some students and some group-home residents).

**Changes over time.** No standard 1-year release for 2020 (pandemic response
rates). For states in 2020 we use the 5-year ratio for 2016-2020 and mark it
filled.

**Estimating 130%.** No published bin ends at 130%. We take everyone under
125% plus one-fifth of the 125% to 149% bin, which assumes people are spread
evenly across that bin. Tested against exact microdata counts for states in six
years (see `TIEOUT.md`).

**Suppressed, censored or masked values.** None at state or county level in
these tables.

**Missing data.** None for the years used.

**Revisions.** None.

**Units and rounding.** People. 5-year margins of error pulled alongside.

**Known quirks.** The 5-year ratio for a county is an average over five years,
so it moves slowly and lags a sudden change. Applied to a single SAIPE year, it
assumes the shape of incomes just above the line did not change much inside
the window.

**Uncertainty.** Margins of error published for every cell; large for small
counties.

**License and attribution.** Public domain. Credit "U.S. Census Bureau,
American Community Survey."

## SNAP state monthly participation (USDA Food and Nutrition Service)

**What it is.** People in households receiving SNAP, by state and month.

**Where it comes from.** FNS "SNAP Data Tables," zip "FY69 through current"
(`snap-zip-fy69tocurrent-11.zip`), one Excel file per fiscal year, one sheet
per FNS region. `scripts/fetch_snap.py`, parsed by `scripts/parse_snap.py`.

**Version and vintage.** File dated November 13, 2026. Data through August
2026. FNS calls the latest months preliminary and subject to significant
revision.

**Coverage.** October 1988 to August 2026, 50 states and DC (territories
dropped). Administrative counts: every value is a count, none modeled.

**Changes over time.** From FY2020 the files say "P-EBT/Other Excluded":
pandemic school-meal cards are not counted as SNAP. Earlier files may include
disaster SNAP months in a state's total; a hurricane year can show a spike.

**Suppressed, censored or masked values.** None.

**Missing data.** September 2026 is blank (not yet reported).

**Revisions.** FNS replaces recent months as states report. We pin the
November 13, 2026 file.

**Units and rounding.** People, monthly. We average January to December for a
calendar-year value. January and February 2019 are dropped and 2019 uses the
other 10 months. FNS's footnote on both months: "Due to the partial Federal
government shutdown, most of the February 2019 SNAP benefits were issued early
in the month of January 2019." February's person count (7.4 million
nationally) is an artifact, and January's (40.6 million, against 38.6 million
in December 2018 and 37.6 million in March 2019) is inflated. Calendar-year
averages match how the 2025 post was built (checked: they reproduce the post's
figures exactly; fiscal-year averages do not). The 2025 post very likely kept
both months in its average.

**Known quirks.** SNAP fell from 41.5 million in July 2025 to 35.8 million in
August 2026. The 2025 law's changes to work rules and noncitizen eligibility
took effect at signing, July 4, 2025; FNS gave states until November 1, 2025
before errors under the new work rules counted against them. The federal
shutdown (October 1 to November 12, 2025) delayed or cut November benefits in
about two-thirds of states, but the person counts show no break like 2019's.
Calendar 2026 is incomplete and has no poverty estimate yet, so 2026 is shown as
SNAP alone, never as coverage.

**Uncertainty.** None published; counts.

**License and attribution.** Public domain. Credit "USDA Food and Nutrition
Service."

## SNAP county recipients, July (Census Bureau, SAIPE model input)

**What it is.** People receiving SNAP in July of each year, by county.

**Where it comes from.** `cntysnap.xls` on the SAIPE model input page.
`scripts/fetch_snap.py`.

**Version and vintage.** December 2026 release. July 1989 to July 2024 (some
early years missing). The file is the set Census used in production and is not
updated for later state corrections.

**Coverage.** All counties. Census's documentation says county counts, which
it gets from states, are raked so each state's counties add to the state's
12-month average. In this file they do not: a state's July county total differs
from its calendar-year average by 2.6% in a typical state-year and by 8% or
more in one state-year in ten (Missouri 2007, +29%; Louisiana 2005, -27%, the
Katrina disaster months in the state average). We could not match the totals to
any 12-month window of either the FNS or the Census state file.

**How we use it.** We scale each state's July county counts so they add to that
state's calendar-year average from FNS (`snap` in `coverage_county.csv`; the
unscaled value stays as `snap_july`). County and state views then agree. This
changes some 2025-post figures slightly (see `TIEOUT.md`, A2 and A21). In nine
state-years the scaling moves every county 15% or more (Louisiana 2005 and
2008, Mississippi 2005: disaster SNAP after July; Missouri 2006 and 2007, Utah
2008, Idaho and Rhode Island 2009, Alaska 2022: July county totals well above
the state average, cause not found). We keep the scaling there and name those
state-years in the explorer's notes.

When the file already uses a new county code that SAIPE does not yet have for
that year, we add the new code's July count to the older county SAIPE uses, so
the count is not dropped and then spread over the state's other counties by
the scaling. This affects Alaska in 2007, 2008, 2014 and 2019 (Hoonah-Angoon and
Skagway to Skagway-Hoonah-Angoon; Petersburg and Wrangell to
Wrangell-Petersburg; Prince of Wales-Hyder to Prince of Wales-Outer Ketchikan;
Kusilvak to Wade Hampton; Chugach and Copper River to Valdez-Cordova) and South
Dakota in 2014 (Oglala Lakota to Shannon). Found by the independent tie-out;
before the fix, South Dakota's other counties ran about 9% high in 2014.

**Changes over time.** Connecticut: the file has the 8 old counties through
2020 and the 9 planning regions from 2021; SAIPE poverty switches in 2022, so
in 2021 the two do not match and Connecticut counties are blank. Old codes for redrawn areas (Valdez-Cordova, Skagway, Prince of
Wales, Wade Hampton and Wrangell-Petersburg in Alaska; Bedford city, Clifton
Forge and South Boston in Virginia; Shannon County SD, now Oglala Lakota 46102;
Dade County FL 12025, now Miami-Dade 12086) are blank in the years they no
longer exist.

**Suppressed, censored or masked values.** None found.

**Missing data.** About 20 blank rows a year, all on retired county codes.

**Revisions.** None after release.

**Units and rounding.** People.

**Known quirks.** USDA's own county files (FNS-388A, January and July, through
July 2025) report by "project area," which is a county in most states but a
whole state in Wyoming and regions in others. They are not used here.

**Uncertainty.** None published.

**License and attribution.** Public domain. Credit "U.S. Census Bureau, SAIPE
model input data (from USDA FNS and states)."

## SNAP participation rates among eligible people (USDA FNS)

**What it is.** USDA's estimate of the share of eligible people who get SNAP,
by state, with 90% intervals. "Reaching Those in Need," latest fiscal year 2022.

**Where it comes from.** `ear-SNAP-Participation-Rates-2022.pdf`.
`scripts/fetch_policy.py`.

**Coverage.** FY2022. FY2021 was not estimated; FY2020 covers October 2019 to
February 2020 only.

**Known quirks.** Eligibility is simulated from survey data, so these are
estimates too. Used only to check whether our ratio ranks states the same way.

**License and attribution.** Public domain. Credit "USDA FNS."

## State SNAP policies (USDA ERS SNAP Policy Database; FNS BBCE chart and page)

**What it is.** Monthly state policy settings: broad-based categorical
eligibility (BBCE) and its income limit, certification periods, interviews,
online applications, simplified reporting, outreach spending, noncitizen
coverage.

**Where it comes from.** ERS `snap-policy-database.xlsx` (updated May 6, 2025)
and its variable definitions PDF; FNS "BBCE States Chart," November 2026; FNS
BBCE web page updated December 29, 2025 (Wayback capture June 1, 2026,
`data/raw/fns_bbce_page_dec2025.html`). `scripts/fetch_policy.py`.

**Coverage.** ERS rows run January 1996 to December 2020, 50 states and DC,
but fields stop earlier: BBCE, its income limit and outreach spending end
September 2020; online applications and simplified reporting February 2020;
certification periods September 2019; interview rules (`faceini`, `facerec`)
December 2016. For each year we take the last month with a value. The FNS BBCE
chart is a snapshot of November 2026: 41 states and DC use BBCE (the chart's
44 include Guam and the Virgin Islands); Idaho, Indiana, Kansas, Mississippi,
Missouri, South Dakota, Tennessee, Utah and Wyoming do not. The December 2025
page gives the rule at the end of 2025: 43 states and DC (its 46 include Guam
and the Virgin Islands). Idaho and Indiana were on BBCE at a 130% limit and
ended it July 1, 2026, by state law (Idaho H 730, Indiana SEA 1); Arizona's
limit was 185% (200% in November 2026). Alaska began BBCE in July 2025. FNS's
August 2025 PDF chart leaves out New Hampshire, which both FNS web pages list
and the ERS database has on BBCE since May 2009, so we use the page. Both are
parsed by `scripts/parse_bbce.py` (`bbce_2025.csv`, `bbce_2026.csv`), keeping
each state's highest income limit.
Two states have more than one limit: Arkansas, 165% for elderly or disabled
households and 130% for others; New York, 200% for households with
dependent-care costs and 150% for households with earnings. The explorer's
hover card states both; chart 04 groups them by the higher limit.

**Known quirks.** For 2021 to 2024, BBCE status is not in the data. Comparisons
of policy and coverage use 2019 settings with 2019 coverage, or the December
2025 BBCE page with 2025 coverage (chart 04), and say so. The explorer's hover
card shows the November 2026 rule, dated, and notes Idaho's and Indiana's
2026 change.

**License and attribution.** Public domain. Credit "USDA ERS" and "USDA FNS."

## State government trifectas (Ballotpedia)

**What it is.** Party control of the governor and each legislative chamber, by
state and year, 1992 to 2026.

**Where it comes from.** https://ballotpedia.org/State_government_trifectas,
the per-state tables. `scripts/parse_trifecta.py`.

**Rule.** Democratic or Republican trifecta when the governor and every chamber
belong to that party; anything else (split, tied, coalition, independent) is
Divided. Nebraska's legislature is officially nonpartisan; Ballotpedia's own
tallies count Nebraska by the governor's party, and we follow that. Footnote
marks for mid-year switches (Mississippi 2007, Washington 2017, West Virginia
2017) are stripped; each of those years is Divided either way.

**Known quirks.** Each year shows control as Ballotpedia records it for that
year, not month by month. The 2025 post's table was built by hand; any year
where the two differ is listed in `TIEOUT.md`.

**License and attribution.** Check Ballotpedia's terms of use before
republishing the full table. Credit "Ballotpedia."

## Population estimates (Census Bureau)

**What it is.** July 1 resident population, states and counties. Used as the
denominator for "percent of residents."

**Where it comes from.** Census Population Estimates Program flat files:
`co-est00int-tot.csv` (2000-2010 intercensal), `co-est2020-alldata.csv`
(vintage 2020, for 2010-2019) and `co-est2025-alldata.csv` (vintage 2025, for
2020-2025). `scripts/fetch_pop.py`.

**Version and vintage.** Each later vintage revises earlier years; we take each
year from the vintage listed above and do not mix vintages within a year.

**Changes over time.** The 2020-2025 vintage starts from the 2020 census, the
earlier ones from the 2010 census, so 2019 to 2020 has a small step (national
total 328.3 million to 331.6 million). The 2000s file drops leading zeros on
state and county codes; we pad them. The 2020-2025 file uses Connecticut's
planning regions.

**Known quirks.** The poverty counts come from a different universe (people
whose poverty status is known), so "poverty, % of residents" runs a
little below Census's published poverty rate. There is no 2026 population yet;
the partial 2026 SNAP figure is divided by the 2025 population.

**License and attribution.** Public domain. Credit "U.S. Census Bureau,
Population Estimates."

## Boundaries (Census Bureau)

**What it is.** Cartographic boundary files, 2024, 1:20,000,000 scale
(`cb_2024_us_state_20m`, `cb_2024_us_county_20m`). `scripts/build_geo.py`.

**How we use them.** Projected in Python to the Albers USA layout (Alaska at
0.35 scale and Hawaii as insets, the same parameters as d3's geoAlbersUsa),
simplified to half a pixel, and written into the page as SVG paths. Current
geography only: places whose codes changed (Connecticut before 2022, the
retired Alaska, Virginia and South Dakota codes) have values but no shape in
the years before the change, and show as no data on the map.

**License and attribution.** Public domain.
