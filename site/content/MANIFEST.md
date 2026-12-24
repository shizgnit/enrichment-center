# Content Manifest & License Policy

Every item served by the Enrichment Center must be **public domain** or
**open-licensed**, and every item must be recorded here with its source and
license. When in doubt, leave it out.

## Policy

1. Public-domain or open-licensed sources only.
2. No copyrighted commercial handbooks (e.g. commercially published survival
   guides) — even if "widely shared".
3. No weapons or explosives manufacturing instructions.
4. Medical/first-aid material must come from established institutions
   (government health agencies, national Red Cross societies, WHO) and carry
   the institution's own disclaimer.
5. Verify downloads against the official source; record URL and date.

## Sources

| Item | Source / URL | License | Notes |
|---|---|---|---|
| *Are You Ready?* (FEMA citizen preparedness guide) | ready.gov / fema.gov | U.S. Gov — public domain | via `make fetch-content` |
| ATP 3-05.70 / FM 21-76 *Survival* (US Army) | armpubs.army.mil | U.S. Gov — public domain | flagship survival manual: water, food, fire, shelter, signaling |
| USDA NCHFP home canning guides (7 vols) | nchfp.uga.edu | U.S. Gov — public domain | fetch manually from the complete-publications index |
| Nuclear detonation guidance | remm.hhs.gov | U.S. Gov — public domain | via `make fetch-content` |
| NWS/NOAA hazard sheets (incl. Spanish) | weather.gov / nws.noaa.gov | U.S. Gov — public domain | good mobile-size reference cards |
| Kiwix: Wikipedia (any language, pics/no-pics) | browse.library.kiwix.org | CC BY-SA | drop `.zim` in `data/zim/` |
| Kiwix: iFixit | browse.library.kiwix.org | CC BY-NC-SA 2.0 | **NC** — fine for community use, not for resale |
| Kiwix: Project Gutenberg | browse.library.kiwix.org | Public domain (US) | |
| Kiwix: Wikivoyage / Wiktionary / Stack Exchange | browse.library.kiwix.org | CC BY-SA | |
| OpenStreetMap regional extract | download.geofabrik.de | ODbL | attribution required; build MBTiles with `tilemaker` |
| Map UI (MapLibre GL) | maplibre.org | BSD | client-side renderer |

## Attribution notes

- OSM data: "© OpenStreetMap contributors" must appear wherever maps are shown.
- CC BY-SA items: keep Kiwix/ZIM attribution intact (kiwix-serve displays it).
- Record fetch dates in the log below and commit manifest changes.

## Fetch log

| Date | Item | Fetched by |
|---|---|---|
| _pending_ | — | — |