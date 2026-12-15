# Status

Project: SNAP coverage of people in or near poverty, rebuilt (2025 post and its four Tableau pages)
Process: ~/.claude/d4tp-process/PROCESS.md

## Current

Post: none yet (a new "one year later" post, plus the December 18, 2025 post's embeds swapped)
Step: 1
Since: 2026-12-15

## Decisions (Eric, December 15, 2026)

- Both: a new post, and the old post's four Tableau embeds replaced by the new viz.
- One explorer file, embedded twice (state map; county spread within each state).
- Lead with state policy. Trifecta stays as a neutral filter, described in plain facts.
- Denominator switches to people under 130% of poverty (method in DATASETS.md).

## Steps

| Step | What | Confirmed | Notes |
|---|---|---|---|
| 1  | Exploration and analysis | | |
| 2a | Draft with brackets resolved | | |
| 2b | Eric's edit, Claude's look-over | | |
| 2c | Slice markup | | |
| 2d | Hero 1680x1080 + alt text | | |
| 2e | SEO | | |
| 2f | Pushed to Prismic (draft) | | |
| 2g | Mailchimp teaser | | |
| 3  | Social posts | | |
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
