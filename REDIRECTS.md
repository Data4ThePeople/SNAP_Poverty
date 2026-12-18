# Redirects for the three retired 2025 viz pages

The explorer at /p/snap-state-map-viz/ replaces four Tableau pages from December 2025. Three of them
redirect to it (301). The site matches redirect paths exactly (`server/middleware/checkUrl.js` in
d4tp_website_design: `redirectUrls.find(route => route.path === url)`), so each page needs an entry with and
without the trailing slash.

Added to the `redirectUrls` array on branch `fix/snap-viz-redirects` (off `production`) in d4tp_website_design, December 18, 2026; not yet merged or deployed. The six entries:

```js
        // SNAP viz pages retired December 2026: one explorer replaces them
        { path: '/p/snap-state-box-whisker', redirect: '/p/snap-state-map-viz/' },
        { path: '/p/snap-state-box-whisker/', redirect: '/p/snap-state-map-viz/' },
        { path: '/p/snap-county-heat-map', redirect: '/p/snap-state-map-viz/' },
        { path: '/p/snap-county-heat-map/', redirect: '/p/snap-state-map-viz/' },
        { path: '/p/snap-county-box-whisker', redirect: '/p/snap-state-map-viz/' },
        { path: '/p/snap-county-box-whisker/', redirect: '/p/snap-state-map-viz/' },
```

The redirect cannot open the explorer in the matching view (county map, counties in each state): the page
embeds the explorer at a fixed address, so a query string on the page URL does not reach it. All three land
on the state map. Each view can still be linked directly on the explorer itself:

| Old page | Matching view of the explorer |
|---|---|
| snap-state-box-whisker | https://data4thepeople.github.io/SNAP_Poverty/dist/?view=spread |
| snap-county-heat-map | https://data4thepeople.github.io/SNAP_Poverty/dist/?geo=county |
| snap-county-box-whisker | https://data4thepeople.github.io/SNAP_Poverty/dist/?view=spread |

After the redirects are live, unpublish the three Prismic documents (snap-state-box-whisker
aTxxFxIAACMAgwta, snap-county-heat-map aTx1bRIAACIAgxOT, snap-county-box-whisker aTx6MxIAACIAgxuz) and
take them out of the sitemap. None of the five SNAP pages in this repo links to them.

## Pull requests (December 18, 2026)

- #26: fix/snap-viz-redirects into production (live site). Merge, then deploy (Bitbucket pipeline pushes production to Heroku).
- #27: fix/snap-viz-redirects-main into main (new design), so the redirects carry over at launch.

After deploy: check the six old URLs return 301, then unpublish the three Prismic documents.
