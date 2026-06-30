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
| 2008 | ~11 | first website, via web.archive.org |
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

## Before 2009 — the first 33 years

Per-shop opening dates for 1975–2008 are **not in the public record**, and this was researched
thoroughly rather than guessed. What the sources do establish:

- **The first shop opened in Sudbury Hill, NW London, in 1975** (Peter Wenzel; daughter Sarah Wenzel
  is now CEO) — confirmed by the [Watford Observer](https://www.watfordobserver.co.uk/news/25570682.wenzels-bakers-founder-peter-wenzel-humbled-award/). That original shop has since closed (`HA1 3QS`, last seen 2020).
- **Wenzel's stayed tiny and hyper-local for ~33 years.** Its first website (2008) listed only ~11–13
  shops, all in the Harrow / Pinner / Ruislip / Wealdstone / Sudbury belt along the Metropolitan line,
  with Watford the lone outlier — matching the earliest mapped set here (2009).
- The website wasn't archived before 2008, Companies House holds no shop-level dates, and the company
  hasn't published the order shops opened. An independent investigator,
  [diamond geezer](https://diamondgeezer.blogspot.com/2026/01/wenzels.html), who mapped the same Wayback
  snapshots, reached the same conclusion.

So treat a `first_seen` of 2009 as **"present by 2008 / original NW-London core"**, not "opened in 2009".

## Files

- **`data/wenzels_branches.csv`** — one row per branch ever observed (122 total: 106 open, 16 closed/relocated).
  Columns: `name, slug, county, postcode, lat, lng, status, first_seen_year, last_seen_year, years_present`.
- **`data/wenzels_timeline.json`** — the same data plus the milestone curve, structured for visualisation:
  - `milestones` — `[{year, count}]` headline count per year.
  - `snapshot_years` — the years for which a full branch list exists: `[2009,2015,2016,2019,2020,2021,2022,2023,2024,2026]`.
  - `branches` — `[{name, slug, county, postcode, lat, lng, open, first_seen, last_seen, years, coord_approx}]`.
    `years` = the snapshot years that branch was present → for a year-Y map, show branches where `Y in years`.
- **`data/raw/`** — the live store-API responses + the simplified coastline used by the build. (The bulky Wayback HTML snapshots are *not* committed — re-fetch them with `scripts/fetch_snapshots.py`.)
- **`index.html`** — the interactive time-lapse map (self-contained; open locally or deploy).
- **`data.html`** — browse & download the dataset as JSON / CSV / GeoJSON.
- **`scripts/`** — `fetch_snapshots.py`, `build_dataset.py` (→ CSV+JSON), `build_map.py` (→ index.html), `build_data_page.py` (→ data.html). Deterministic.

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
python3 scripts/build_map.py         # regenerate the interactive map (index.html)
python3 scripts/build_data_page.py   # regenerate the data download page (data.html)
```

## Deploy

Static site — `index.html` at the repo root deploys on **Vercel** with zero config. Both pages carry the
Vercel Web Analytics tag (`/_vercel/insights/script.js`), which stays inert until you enable **Web Analytics**
in the Vercel project dashboard.
