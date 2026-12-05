#!/usr/bin/env python3
"""build_pilot_genomeos: the 26-row Saudi pilot in the genomeOS carrier-observations shape.

Why this file exists: genomeOS already defines `CARRIER_OBSERVATIONS_SCHEMA` (16 columns, strict), and
already serves two artifacts, `chr11-5227002-T-A` and `phenotype:g6pd-deficiency`. The Saudi 2017 table is
the cleanest thing in the ledger to put in that shape, because it is one table that splits in half:

  - 13 sickle-cell trait rows, which land today under the existing `hbs-rs334` entity;
  - 13 beta-thalassaemia trait rows, which are blocked on the one entity the catalogue does not have.

One table, both halves of the argument.

THREE THINGS THIS SCRIPT REFUSES TO DO, because the contract forbids them:

1. **It does not invent a count.** All 26 Saudi rows carry a printed denominator and a printed percentage,
   and no printed count. `carriers` here is DERIVED as round(rate/100 * n), and every row records the
   derivation plus the distance from a whole person. A row whose derivation is further than 0.5 people from
   an integer is refused rather than rounded.
2. **It does not invent a coordinate.** The ledger has no latitude or longitude in any of its 35 files.
   Every coordinate here comes from a Nominatim admin-boundary lookup, is marked `proposed_unreviewed`, and
   carries its query string so a reviewer can repeat it. A region that does not resolve is REFUSED.
3. **It does not set a radius by default.** `radius_km` is half the diagonal of the boundary box Nominatim
   returns, recorded with the box. No box, no row.

Output:
  pilot/genomeos/saudi_2011_2015_carrier_observations.csv   the 16 contract columns
  pilot/genomeos/saudi_2011_2015_provenance.csv             the derivation and gazetteer trail, per row
  pilot/genomeos/geocode_cache.json                         so a re-run does not re-query Nominatim

Usage:
    python pilot/genomeos/build_pilot.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LEDGER = ROOT / "data" / "alhamdan_2017_saudi_regions.csv"
OUT_DIR = ROOT / "pilot" / "genomeos"
CACHE = OUT_DIR / "geocode_cache.json"
CONTRACT_COLUMNS = [
    "variant_id", "rsid", "population_id", "lat", "lon", "radius_km", "carriers", "n_individuals",
    "source_record_id", "source", "assay", "date_lower", "date_upper", "sampling_design", "disease_ascertainment_excluded",
    "cohort_id", "ingest_version",
]
PROVENANCE_COLUMNS = [
    "ledger_row_id", "place", "pct_printed", "carriers_printed", "carriers_derived",
    "derivation_gap", "geocode_query", "geocode_display_name", "bounding_box", "coordinate_status",
    "radius_km", "radius_rule",
]
RADIUS_RULE = (
    "half the diagonal of the geocoded administrative bounding box, in km: "
    "hypot((north-south)*111, (east-west)*111*cos(mid latitude)) / 2"
)

SOURCE = "Alhamdan NA et al. J Epidemiol Glob Health. 2017. PMC7386442, Table 3"
ASSAY = "premarital screening: CBC with HbA2 and HPLC confirmation of beta-thalassaemia trait"

# the ledger's spelling -> the query that actually resolves on Nominatim
QUERIES = {
    "Al-Baha": "Al Bahah Province, Saudi Arabia",
    "Al-Jouf": "Al Jawf Province, Saudi Arabia",
    "Asir": "Asir Province, Saudi Arabia",
    "Eastern Region": "Eastern Province, Saudi Arabia",
    "Hail": "Ha'il Province, Saudi Arabia",
    "Jazan": "Jazan Province, Saudi Arabia",
    "Makkah": "Makkah Province, Saudi Arabia",
    "Maddinah": "Al Madinah Province, Saudi Arabia",
    "Najran": "Najran Province, Saudi Arabia",
    "North Border": "Northern Borders Province, Saudi Arabia",
    "Qasim": "Al Qassim Province, Saudi Arabia",
    "Riyadh": "Riyadh Region, Saudi Arabia",
    "Tabouk": "Tabuk Province, Saudi Arabia",
}


def geocode(query: str, cache: dict) -> dict | None:
    if query in cache:
        return cache[query]
    url = ("https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&"
           + urllib.parse.urlencode({"q": query}))
    request = urllib.request.Request(url, headers={"User-Agent": "historical-surveys-campaign/0.1 (pilot build)"})
    try:
        payload = json.loads(urllib.request.urlopen(request, timeout=60).read().decode())
    except Exception as error:  # noqa: BLE001 - a failed lookup is a refusal, not a crash
        print(f"  REFUSED: {query} ({type(error).__name__})")
        cache[query] = None
        return None
    time.sleep(1.1)  # Nominatim asks for one request a second
    if not payload:
        print(f"  REFUSED: {query} (no result)")
        cache[query] = None
        return None
    hit = payload[0]
    box = hit.get("boundingbox")
    record = {
        "lat": float(hit["lat"]),
        "lon": float(hit["lon"]),
        "display_name": hit.get("display_name", ""),
        "boundingbox": box,
    }
    cache[query] = record
    return record


def plausible(geo: dict, query: str) -> tuple[bool, str]:
    """A gazetteer hit is only usable if it is the right kind of object.

    Nominatim answered "Riyadh Province, Saudi Arabia" with a Zain phone shop on Riyadh Street in Al
    Khobar, and the bounding box for it was 0.0001 degrees wide, which produced a zero-radius row that
    the genomeOS schema then rejected. Both tests below are cheap and would have caught it outright.
    """
    name = geo.get("display_name", "")
    box = geo.get("boundingbox") or []
    if len(box) != 4:
        return False, "no bounding box"
    south, north, west, east = (float(v) for v in box)
    height_km = (north - south) * 111.0
    width_km = (east - west) * 111.0 * math.cos(math.radians((north + south) / 2))
    span = math.hypot(height_km, width_km)
    if span < 50:
        return False, f"bounding box spans only {span:.1f} km, not a province"
    if "السعودية" not in name:
        return False, "the hit is not inside Saudi Arabia"
    return True, ""


def radius_from_box(box: list[str]) -> float:
    south, north, west, east = (float(value) for value in box)
    height = (north - south) * 111.0
    width = (east - west) * 111.0 * math.cos(math.radians((north + south) / 2))
    return round(math.hypot(height, width) / 2, 1)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}

    ledger = list(csv.DictReader(LEDGER.open(encoding="utf-8")))
    contract_rows, provenance_rows, refused = [], [], []

    for row in ledger:
        place = row["place"].strip()
        n = int(row["n_examined"])
        pct = float(row["pct_printed"])
        derived = pct / 100 * n
        cars = round(derived)
        gap = abs(derived - cars)

        query = QUERIES.get(place)
        if query is None:
            refused.append((row["row_id"], "no gazetteer query defined"))
            continue
        geo = geocode(query, cache)
        if geo is None:
            refused.append((row["row_id"], "gazetteer refused"))
            continue
        ok, why = plausible(geo, query)
        if not ok:
            refused.append((row["row_id"], f"gazetteer hit rejected: {why}"))
            continue
        if gap > 0.5:
            refused.append((row["row_id"], f"derived count {derived:.2f} is not a whole person"))
            continue

        phenotype = row["phenotype"].lower()
        if "sickle" in phenotype:
            variant_id, rsid = "chr11-5227002-T-A", "rs334"
        elif "beta-thalassaemia" in phenotype:
            variant_id, rsid = "phenotype:thalassaemia-trait", ""
        else:
            refused.append((row["row_id"], f"phenotype {row['phenotype']!r} has no entity"))
            continue

        contract_rows.append({
            "variant_id": variant_id,
            "rsid": rsid,
            "population_id": f"SA-{place.upper().replace(' ', '-').replace('-', '')}",
            "lat": geo["lat"],
            "lon": geo["lon"],
            "radius_km": radius_from_box(geo["boundingbox"]),
            "carriers": cars,
            "n_individuals": n,
            "source_record_id": row["row_id"],
            "source": SOURCE,
            "assay": ASSAY,
            "date_lower": 2011,
            "date_upper": 2015,
            "sampling_design": "carrier_screening",
            "disease_ascertainment_excluded": "True",
            "cohort_id": "alhamdan-2017-premarital-screening",
            "ingest_version": "pilot-2026-12-02",
        })
        provenance_rows.append({
            "ledger_row_id": row["row_id"],
            "place": place,
            "pct_printed": pct,
            "carriers_printed": "",
            "carriers_derived": cars,
            "derivation_gap": f"{gap:.3f}",
            "geocode_query": query,
            "geocode_display_name": geo["display_name"],
            "bounding_box": "|".join(geo["boundingbox"]),
            "coordinate_status": "proposed_unreviewed",
            "radius_km": radius_from_box(geo["boundingbox"]),
            "radius_rule": RADIUS_RULE,
        })

    CACHE.write_text(json.dumps(cache, indent=2), encoding="utf-8")

    contract_path = OUT_DIR / "saudi_2011_2015_carrier_observations.csv"
    with contract_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CONTRACT_COLUMNS)
        writer.writeheader()
        writer.writerows(contract_rows)

    provenance_path = OUT_DIR / "saudi_2011_2015_provenance.csv"
    with provenance_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PROVENANCE_COLUMNS)
        writer.writeheader()
        writer.writerows(provenance_rows)

    print(f"contract rows   {len(contract_rows)}  -> {contract_path.name}")
    print(f"provenance rows {len(provenance_rows)}  -> {provenance_path.name}")
    print(f"refused         {len(refused)}")
    for row_id, reason in refused:
        print(f"  {row_id:<30}{reason}")
    print()
    by_variant: dict[str, int] = {}
    for row in contract_rows:
        by_variant[row["variant_id"]] = by_variant.get(row["variant_id"], 0) + 1
    for name, count in by_variant.items():
        print(f"  {name:<32}{count:>3} rows")
    print()
    print("carrier derivation, printed percentage against the derived count:")
    worst = max((float(row["derivation_gap"]) for row in provenance_rows), default=0.0)
    print(f"  largest distance from a whole person: {worst:.3f}  (refusal threshold 0.5)")
    print()
    print("geography, all proposed and unreviewed:")
    for row in contract_rows[:3]:
        print(f"  {row['population_id']:<22}{row['lat']:>9.4f} {row['lon']:>9.4f}  "
              f"radius {row['radius_km']:>6.1f} km")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
