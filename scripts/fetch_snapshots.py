#!/usr/bin/env python3
"""Re-download the Wayback Machine store-locator snapshots used to reconstruct
the branch timeline. The raw HTML is NOT committed (it's bulky third-party page
markup), so run this once before scripts/build_dataset.py to reproduce the data.

    python3 scripts/fetch_snapshots.py
    python3 scripts/build_dataset.py
    python3 scripts/build_map.py
"""
import urllib.request, pathlib, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
WB = ROOT / "data" / "raw" / "wb"
WB.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

# year -> (wayback timestamp, locator path).  'id_' = raw original capture.
SNAPSHOTS = {
    "2009": ("20090205074229", "our-stores"),
    "2015": ("20150807195614", "find-us"),
    "2016": ("20161009053927", "find-us"),
    "2019": ("20190610071743", "find-us"),
    "2020": ("20200920075600", "find-us"),
    "2021": ("20210731154820", "find-us"),
    "2022": ("20220526132347", "our-stores"),
    "2023": ("20231203094537", "our-stores"),
    "2024": ("20240301225431", "our-stores"),
}

for yr, (ts, path) in SNAPSHOTS.items():
    url = f"http://web.archive.org/web/{ts}id_/http://www.wenzels.co.uk/{path}/"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        html = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
        (WB / f"snap_{yr}.html").write_text(html)
        print(f"{yr}: {len(html):,} bytes")
    except Exception as e:
        print(f"{yr}: ERROR {e}")
    time.sleep(1)
print(f"\nsaved to {WB}")
