# Wenzel's — branch expansion dataset (1975 → 2026)

Tracking the growth of **Wenzel's the Bakers**, the family bakery chain founded in
Sudbury Hill (north-west London) in 1975, from a hyper-local Harrow institution
into a chain spreading across southern England. Built to power a time-lapse map of
where and when branches opened.

## The story the data tells

- **First shop: Sudbury Hill, 1975** (Peter Wenzel; still founder/CEO, run with daughter Sarah). That original shop **closed around 2020** — it's in the data as a closed branch (`HA1 3QS`).
- **For ~34 years it was a Harrow secret.** The earliest web snapshot (2009) shows just **13 shops**, every one in the Harrow / Pinner / Ruislip / Wembley / Watford belt. (Confirms the "it was everywhere but only in NW London" memory.)
- **The breakout is a 2010s story:** 13 (2009) → 31 (2015) → 60 (2019) → 79 (2021) → 108 (2023) → **106 live (2026)**.
- **2023 is the crossover year:** for the first time, branches *outside* Greater London (56) outnumbered those inside it (52). Greater London has been flat at ~52 since 2022 — all net growth is now outside London (Herts, Bucks, Essex, Hampshire, Dorset, Wiltshire…).
- **First franchise:** Aug 2025 (Southern Co-op), Guildford. Everything before that was company-owned/organic. Stated target: 200 shops.

### Branch count timeline
| Year | Shops | Basis |
|---|---|---|
| 1975 | 1 | company history (Sudbury Hill) |
| 2009 | 13 | web.archive.org snapshot |
| 2013 | 26 | British Baker (reported) |
| 2015 | 31 | web.archive.org snapshot |
| 2016 | 41 | web.archive.org snapshot |
| 2019 | 60 | web.archive.org snapshot |
| 2020 | 68 | web.archive.org snapshot (FoodChain reported "70") |
| 2021 | 79 | web.archive.org snapshot |
| 2022 | 90 | web.archive.org snapshot |
| 2023 | 108 | web.archive.org snapshot |
| 2024 | 108 | web.archive.org snapshot |
| 2025 | 109 | Wikipedia / store locator |
| 2026 | 106 | live wenzels.co.uk store API (Jun 2026) |

## Files

- **`data/wenzels_branches.csv`** — one row per branch ever observed (122 total: 106 open, 16 closed/relocated).
  Columns: `name, slug, county, postcode, lat, lng, status, first_seen_year, last_seen_year, years_present`.
- **`data/wenzels_timeline.json`** — the same data plus the milestone curve, structured for visualisation:
  - `milestones` — `[{year, count}]` headline count per year.
  - `snapshot_years` — the years for which a full branch list exists: `[2009,2015,2016,2019,2020,2021,2022,2023,2024,2026]`.
  - `branches` — `[{name, slug, county, postcode, lat, lng, open, first_seen, last_seen, years, coord_approx}]`.
    `years` = the snapshot years that branch was present → for a year-Y map, show branches where `Y in years`.
- **`data/raw/`** — the live store-API responses + the simplified coastline used by the build. (The bulky Wayback HTML snapshots are *not* committed — re-fetch them with `scripts/fetch_snapshots.py`.)
- **`scripts/build_dataset.py`** — rebuilds the CSV + JSON from `data/raw/`. Re-fetches nothing; deterministic.

## Where the data came from

1. **Current branches (the *where*):** Wenzel's runs WordPress; its store locator is backed by a REST endpoint
   (`/wp-json/wp/v2/store`) that returns all 106 shops with **exact lat/lng**, address, postcode and county — no scraping or geocoding of live shops needed.
2. **Historical branches (the *when*):** per-branch opening dates are **not published anywhere**. Reconstructed by
   diffing **Internet Archive (Wayback Machine)** snapshots of the store locator across the years. The locator changed
   technology three times, so each era is parsed differently:
   - 2009: static HTML store list (13 shops, with addresses).
   - 2015: `wp-google-maps` marker JSON (address + coords).
   - 2016–2021: `cardinal-locator` plugin (`/shop/<slug>/` + embedded JSON with coords + postcodes).
   - 2022–2024: `/our-stores/<slug>/` slug list.
   - 2026: live REST API.
   Branches are reconciled across eras by **slug** (stable in the CMS) with **postcode** used to bridge the older
   slug schemes, so the same physical shop stays one record even when its URL slug changed.
3. A handful of far-flung closed shops with no recoverable postcode were geocoded to the **town centroid** via
   OpenStreetMap/Nominatim (`coord_approx: true`). UK postcodes were geocoded via the free **postcodes.io** API.

## Caveats (read before trusting a specific date)

- **`first_seen_year` is an *upper bound* on the opening date** — it's the first archive snapshot a branch appears in.
  Snapshots exist for 2009 then 2015, 2016, 2019, 2020, 2021, 2022, 2023, 2024, 2026. There are **gaps (no 2010–2014, 2017–2018, 2025)**, so a shop that opened in 2017 first shows up in 2019.
- **1975–2008 is a genuine blind spot** for *locations* — only the count trajectory (1 → 13) is known. The 13 shops of 2009 are the earliest mapped set.
- A couple of entries are likely listing artefacts (e.g. `Edgware 2`, a 2016-only duplicate) rather than distinct shops.
- "Closed" means *disappeared from the locator* — usually a closure, sometimes a relocation a few doors down or a rename the reconciliation couldn't bridge.

## Reproduce

```bash
python3 scripts/fetch_snapshots.py   # re-download Wayback store-locator snapshots into data/raw/wb/
python3 scripts/build_dataset.py     # reconcile -> data/wenzels_branches.csv + wenzels_timeline.json
python3 scripts/build_map.py         # regenerate the self-contained index.html
```
