# Status

Project: SNAP coverage of people in or near poverty, rebuilt (2025 post and its four Tableau pages)
Process: ~/.claude/d4tp-process/PROCESS.md

## Current

Post: snap-state-map-viz (the new viz page) and the refreshed 2025 post. No separate "one year later" post (Eric, December 18, 2026: the viz page carries that wording).
Step: 3 done for the viz page. Step 4a (outreach list) next. Also waiting on Eric: publish the Migration Release; merge and deploy the redirect branch (fix/snap-viz-redirects, off production, in d4tp_website_design); then unpublish the three old pages.
Since: 2026-12-18

## Decisions (Eric, December 15, 2026)

- Both: a new post, and a refresh of the December 18, 2025 post (changed December 17, below).

## Decisions (Eric, December 17, 2026)

- The 2025 post stays up at its slug (snap-poverty-initiation). Its four Tableau embeds become static charts rebuilt per CHARTS.md "Rebuilding an older chart" (same 100% measure and years, images/v2/), plus a one-line pointer to the new post that Eric writes. The live explorer goes only in the new post.
- The four 2025 viz pages: snap-state-map-viz keeps its URL and gets the explorer and its notes in place of the Tableau embed. snap-state-box-whisker, snap-county-heat-map and snap-county-box-whisker redirect to it, ideally with matching view settings (state map with trifecta filter; geo=county; view=spread) if Prismic redirects carry them. Eric makes the Prismic changes.
- The Tableau Public workbooks stay up.
- One explorer file, embedded twice (state map; county spread within each state).
- Lead with state policy. Trifecta stays as a neutral filter, described in plain facts.
- Denominator switches to people under 130% of poverty (method in DATASETS.md).

## Steps

| Step | What | Confirmed | Notes |
|---|---|---|---|
| 1  | Exploration and analysis | 2026-12-17 | tie-outs, why check, edits 1-6 applied |
| 2a | Draft with brackets resolved | 2026-12-18 | viz page: Claude's draft from the 2025 viz pages; Eric moved it to 2b |
| 2b | Eric's edit, Claude's look-over | 2026-12-18 | viz page; edits 1-6 |
| 2c | Slice markup | 2026-12-18 | viz page |
| 2d | Hero 1680x1080 + alt text | 2026-12-18 | viz page; words beside the 2025 state map |
| 2e | SEO | 2026-12-18 | viz page; Claude's draft kept |
| 2f | Pushed to Prismic (draft) | 2026-12-18 | viz page; 780px embed, card per measure |
| 2g | Mailchimp teaser | 2026-12-18 | viz page; EMAIL.md approved |
| 3  | Social posts | 2026-12-18 | viz page; X, Bluesky, LinkedIn |
| 4a | Outreach list | | |
| 4b | Outreach drafts in Gmail | | |

## Stale

None.

## Log

- 2026-12-15 Step 1 opened. Plan approved. Data pulled: SAIPE 2003-2025, FNS state monthly to Aug 2026, Census county SNAP to July 2024, ACS ratio tables, ERS policy database, FNS BBCE chart, Ballotpedia trifectas.
- 2026-12-15 Explorer built (dist/index.html): map embed 780px, spread embed 1220px, checker ok. Waiting on Eric's review before static charts and the two independent checks.
- 2026-12-15 Eric: keep the map colors; include the SNAP drop; add a play button and per-100,000 measures; hover card modeled on the 2025 Tableau card. Done. Spread embed is now 1280px.
- 2026-12-15 Eric: per-100,000 measures switched to percent of residents. Static charts for the post built in charts/ (01 monthly SNAP, 02 state change Aug 2025 to Aug 2026, 03 national coverage, 04 coverage by BBCE rule, 05 state map), all pass the overlap check.
- 2026-12-15 Independent tie-out done: states, US, 2026, trifectas, BBCE, chart CSVs all matched. Fixed: county code changes in AK (2007, 2008, 2014, 2019) and SD 2014; January 2019 dropped with February; wording (sources, CT note, hover coverage sentence, AR/NY BBCE, DC in chart text, chart 01 alt). Why check next.
- 2026-12-17 Why check researched; numbered edits 1-13 sent to Eric, waiting on his picks. Plan for the 2025 post and viz pages decided (above). 2025 Tableau extracts compared row by row with the rebuild (TIEOUT A2): states match except 2019 and 18 trifecta cells the 2025 table had wrong; counties differ by the July-to-annual scaling; scaling outliers (A22) open for Eric.
- 2026-12-17 Eric: keep the county scaling (nine outlier state-years named in the notes); accepted why-check edits 1-6. Applied: chart 04 and C3 regrouped by the rule at the end of 2025 (FNS page, Dec 29, 2025; the Aug 2025 PDF omits New Hampshire); ID/IN hover line; chart 01 alt names the fall 2024 hurricanes; DATASETS shutdown sentence; 2004-2005 SAIPE break in the notes and chart 03 caption; 50 states and DC in chart 01 and 03 captions. Rebuilt; viz check and overlap check pass. Edits 7-13 are context for Eric's draft.
- 2026-12-17 Step 1 confirmed by Eric.
- 2026-12-17 Repo made public (Eric); Pages on, explorer at https://data4thepeople.github.io/SNAP_Poverty/dist/. Five 2025 pages pulled from Prismic into posts/2025-<uid>/ (scripts/pull_prismic.py), each with prismic_id so the importer updates the same page. Plan: new viz page written into snap-state-map-viz; 2025 post's charts and Tableau embeds rebuilt as static charts; other three viz pages redirect; then the new post (Step 2a).
- 2026-12-17 2025 post rebuild started: 16 of 24 charts in posts/2025-snap-poverty-initiation/images/v2 (scripts/rebuild_2025_charts.py, numbers from the 2025 Tableau extracts, trimmed copies in data/processed/2025_*.csv); overlap check passes. Waiting on Eric: party colors, and whether to correct the 18 trifecta codes, before the 8 party charts.
- 2026-12-18: 2025 post: edits 1-11 accepted and applied (correction and update notes, Tableau-era wording); charts approved; POST.md now points at images/v2 with #### titles and new alt text.
- 2026-12-18: edit 12 (1,972 counties) applied; 2025 post pushed to Prismic as a draft (aThhYxIAACMAe19M, Migration Release).
- 2026-12-18: explorer spread view fits short frames (780px embed): rows sized to the frame, postal codes, every other label under 9.5px rows. Viz check ok at 360-1100 in 780 and 1280 frames.
- 2026-12-18 Viz page (snap-state-map-viz) moved to Step 2b by Eric; he edits POST.md directly. The 2025 post is pushed; the new post has not started.
- 2026-12-18 Viz page 2b: Eric edited Purpose and Read this first; look-over edits 1-6 accepted and applied.
- 2026-12-18 Viz page: 2b confirmed by Eric; 2c opened.
- 2026-12-18 Viz page: 2c confirmed; 2d hero made from the 2025 state map (charts/05), trimmed and padded to 1680x1080, alt text set.
- 2026-12-18 Viz page hero: words added beside the map (scripts/hero_viz.py); hero rules for words on a chart hero added to PROCESS.md 2d.
- 2026-12-18 Viz page: 2d confirmed; 2e opened, draft meta title, description and keywords written.
- 2026-12-18 Viz page: 2e confirmed; 2f opened.
- 2026-12-18 Viz page: Eric split the second Purpose paragraph in two; re-pushed to the same Prismic draft.
- 2026-12-18 Viz page embed 1280px -> 780px (Eric: play button and map not on screen together); all views pass at 780; re-pushed.
- 2026-12-18 Explorer: hover card follows the chosen measure (130%, poverty line, SNAP %, poverty %), with rank and U.S. figure and that measure's history; viz check ok. Viz page text about the card goes to Eric as numbered edits.
- 2026-12-18 Viz page: card edits 1-2 accepted and applied; Alaska and Hawaii note moved off the map into the key line; re-pushed.
- 2026-12-18 Viz page: 2f confirmed; 2g EMAIL.md drafted from Eric's Purpose text.
- 2026-12-18 Viz page: 2g confirmed (EMAIL.md approved).
- 2026-12-18 Eric: no separate one-year-later post. Redirects for the three old viz pages committed on branch fix/snap-viz-redirects (off production) in d4tp_website_design, pushed; not merged or deployed.
- 2026-12-18 Importer fixed for nested bold/italic and links inside bold; 2025 post re-pushed to its Prismic draft.
- 2026-12-18 Publish date fix: the corrections block's date lines had overwritten the post's date in the importer (fixed: top-level keys only). 2025 post re-pushed with published 2025-12-18, updated 2026-12-18.
- 2026-12-18 Carousel captions overlapped the charts (site draws them over the image bottom): carousel copies with bottom white space (*-carousel.png) and one-line captions; re-pushed.
- 2026-12-18 Step 3 done for the viz page: SOCIAL.md (X, Bluesky, LinkedIn).
