#!/usr/bin/env python3
"""geocode_promotable_other: the same geocoder for the 130 promotable G6PD and HbS rows.

Three rounds of work went into this, and each one is a fix to the previous round's mistake.

**Round 1 resolved 12 of 132.** Two faults, both mine: it queried the paper's full place string
("Delhi, 11 schools") which is not a gazetteer name, and it required the country's English name in a
display name that comes back in Chinese.

**Round 2 resolved 112 of 132.** Queries are built from the administrative core, and the country check is
a bounding box rather than a spelling.

**Round 3, this version, resolves the descriptor cases.** Round 2 refused 20 places, and most of those
refusals were wrong in the other direction: "Delhi, 11 schools" *is* Delhi. Descriptors are now stripped
instead of refused -- trailing clauses after a comma, parenthetical qualifiers, and the administrative
suffix words -- and a place is only refused when nothing locatable is left.

**What stays refused, deliberately.** A name that covers several places is not a point: "All Guangdong",
"East Area total", "All six cities", "Cagliari and Oristano provinces".

**When a village resolves only to its district**, the row is kept and the provenance says so, because a
coordinate at the parent unit with a larger radius is honest and a nearest-city snap is not.

Writes:
  pilot/genomeos/promotable_populations.tsv   the literature-populations shape, hits only
  pilot/genomeos/promotable_geocode.csv       every place, hit or refusal, with the reason

Usage:
    python pilot/genomeos/geocode_promotable_other.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROWS = HERE / "promotable_g6pd_hbs.csv"
OUT_POPULATIONS = HERE / "promotable_g6pd_hbs_populations.tsv"
OUT_AUDIT = HERE / "promotable_g6pd_hbs_geocode.csv"
CACHE = HERE / "promotable_geocode_cache_v5.json"

RADIUS_FLOOR_KM = 10.0

#: Names that cover several places, or none. Not a point, however it is queried.
AGGREGATE = re.compile(r"^\s*all\b|\btotal\b|six cities|\band\b\s+\w+\s+provinces", re.IGNORECASE)

#: Clause shapes that describe the survey rather than the place.
DESCRIPTOR = re.compile(
    r"^\s*(\d+\s+)?(schools?|cities and counties|villages?|newborns?|cord blood|deliveries|"
    r"military|hospital|random adults|recruits?|samples?|individuals|persons|cases)\b",
    re.IGNORECASE,
)

#: Suffixes that stop a name from being a gazetteer name.
SUFFIX = re.compile(r"\s+(district|governorate|province|prefecture|county|city|municipality|region|area)$",
                    re.IGNORECASE)

#: Classes and types a population can legitimately occupy. A car rental, a substation and a motorway
#: entrance all answered a place-name query, and every one of them would have entered as a coordinate.
PLACE_CATEGORIES = {"place", "boundary", "natural"}
PLACE_TYPES = {"administrative", "city", "town", "village", "hamlet", "suburb", "quarter",
               "neighbourhood", "locality", "region", "island", "islet", "county", "state",
               "province", "municipality", "district", "country", "archipelago", "city_district"}


def is_place(hit: dict) -> bool:
    return hit.get("category") in PLACE_CATEGORIES and hit.get("type") in PLACE_TYPES


POPULATION_COLUMNS = ["population_id", "lat", "lon", "uncertainty_radius_km", "location_type",
                      "provenance", "biocultural_notice", "registry_version"]
AUDIT_COLUMNS = ["population_id", "place", "country", "query", "status", "reason", "display_name",
                 "bounding_box", "lat", "lon", "radius_km"]


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]


def radius_from_box(box: list[str]) -> float:
    south, north, west, east = (float(v) for v in box)
    height = (north - south) * 111.0
    width = (east - west) * 111.0 * math.cos(math.radians((north + south) / 2))
    return math.hypot(height, width) / 2


def call(query: str, cache: dict) -> list:
    if query in cache:
        return cache[query]
    url = ("https://nominatim.openstreetmap.org/search?format=jsonv2&limit=5&"
           + urllib.parse.urlencode({"q": query}))
    request = urllib.request.Request(url, headers={"User-Agent": "historical-surveys-campaign/0.1 (pilot)"})
    try:
        payload = json.loads(urllib.request.urlopen(request, timeout=60).read().decode())
    except Exception:  # noqa: BLE001 - a failed lookup is a refusal, not a crash
        cache[query] = []
        return []
    time.sleep(1.1)
    cache[query] = [
        {
            "lat": float(hit["lat"]),
            "lon": float(hit["lon"]),
            "display_name": hit.get("display_name", ""),
            "boundingbox": hit.get("boundingbox"),
            "type": hit.get("type", ""),
            "category": hit.get("category", ""),
        }
        for hit in (payload or [])
    ]
    return cache[query]


def inside(hit: dict, box: list[float]) -> bool:
    south, north, west, east = box
    return south <= hit["lat"] <= north and west <= hit["lon"] <= east


def cores(place: str) -> list[tuple[str, bool]]:
    """Administrative cores of a place string, most specific first, with a parent-unit flag."""
    text = re.sub(r"\([^)]*\)", " ", place)  # parentheticals describe the survey
    segments = [s.strip() for s in text.split(",") if s.strip()]
    out: list[tuple[str, bool]] = []
    for index, segment in enumerate(segments):
        if DESCRIPTOR.match(segment):
            continue
        bare = SUFFIX.sub("", segment).strip()
        if not bare or AGGREGATE.search(bare):
            continue
        out.append((bare, index > 0))
    return out


def main() -> int:
    rows = list(csv.DictReader(ROWS.open(encoding="utf-8")))
    # the SMRU study reports by ethnic group, not by place: Mon, Shan, Kachin and the rest are people on the
    # Thai-Myanmar border. "Mon" resolves to a district in Kalasin and "Poe Karen" to a village in Myanmar,
    # so they are refused by name rather than left to the gazetteer.
    ethnic = {r["place"].strip() for r in rows if "smru" in r["ledger_file"]}
    places: dict[tuple[str, str], int] = {}
    for row in rows:
        key = (row["place"].strip(), row["country"].strip())
        places[key] = places.get(key, 0) + 1

    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}

    country_boxes: dict[str, list[float] | None] = {}
    for country in sorted({c for _p, c in places}):
        hits = call(country, cache) or call(f"{country} country", cache)
        box_hit = next((h for h in hits if h.get("boundingbox")), None)
        country_boxes[country] = ([float(v) for v in box_hit["boundingbox"]] if box_hit else None)

    populations, audit = [], []
    for (place, country), _count in sorted(places.items()):
        population_id = f"lit-{slug(country)}-{slug(place)}"
        base = {"population_id": population_id, "place": place, "country": country}

        if place in ethnic:
            audit.append({**base, "query": "", "status": "refused",
                          "reason": "names an ethnic group, not a location",
                          "display_name": "", "bounding_box": "", "lat": "", "lon": "", "radius_km": ""})
            continue
        if ":" in place:
            audit.append({**base, "query": "", "status": "refused",
                          "reason": "names a list of places, so it is not a point",
                          "display_name": "", "bounding_box": "", "lat": "", "lon": "", "radius_km": ""})
            continue
        if AGGREGATE.search(place):
            audit.append({**base, "query": "", "status": "refused",
                          "reason": "covers several places, so it is not a point",
                          "display_name": "", "bounding_box": "", "lat": "", "lon": "", "radius_km": ""})
            continue

        box = country_boxes.get(country)
        hit, used, parent = None, "", False
        for core, is_parent in cores(place):
            for query in (f"{core}, {country}", core):
                for candidate in call(query, cache):
                    if (candidate.get("boundingbox") and is_place(candidate)
                            and (box is None or inside(candidate, box))):
                        hit, used, parent = candidate, query, is_parent
                        break
                if hit:
                    break
            if hit:
                break
        if hit is None:
            audit.append({**base, "query": cores(place)[0][0] if cores(place) else "",
                          "status": "refused",
                          "reason": "no gazetteer hit inside the stated country",
                          "display_name": "", "bounding_box": "", "lat": "", "lon": "", "radius_km": ""})
            continue

        raw_radius = radius_from_box(hit["boundingbox"])
        radius = max(raw_radius, RADIUS_FLOOR_KM)
        notes = []
        if raw_radius < RADIUS_FLOOR_KM:
            notes.append("radius floored at 10 km")
        if parent:
            notes.append("matched a parent administrative unit, not the named settlement")
        populations.append({
            "population_id": population_id,
            "lat": f"{hit['lat']:.4f}",
            "lon": f"{hit['lon']:.4f}",
            "uncertainty_radius_km": f"{radius:.1f}",
            "location_type": "parent_administrative" if parent else (
                "administrative" if "admin" in hit["type"] else (hit["type"] or "place")),
            "provenance": (f"gazetteer match for {place!r} in {country}; query {used!r}; "
                           f"bounding box {'|'.join(hit['boundingbox'])}"
                           + ("; " + "; ".join(notes) if notes else "") + "; proposed_unreviewed"),
            "biocultural_notice": "not_reviewed",
            "registry_version": "pilot-2026-12-04",
        })
        audit.append({**base, "query": used, "status": "hit", "reason": "",
                      "display_name": hit["display_name"], "bounding_box": "|".join(hit["boundingbox"]),
                      "lat": f"{hit['lat']:.4f}", "lon": f"{hit['lon']:.4f}", "radius_km": f"{radius:.1f}"})

    CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    with OUT_POPULATIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=POPULATION_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(populations)
    with OUT_AUDIT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=AUDIT_COLUMNS)
        writer.writeheader()
        writer.writerows(audit)

    hits = [a for a in audit if a["status"] == "hit"]
    refused = [a for a in audit if a["status"] != "hit"]
    status = {(a["place"], a["country"]): a["status"] for a in audit}
    covered = sum(1 for r in rows if status.get((r["place"].strip(), r["country"].strip())) == "hit")

    print(f"distinct places            {len(places)}")
    print(f"resolved to a point        {len(hits)}")
    print(f"refused                    {len(refused)}")
    print(f"promotable rows covered    {covered} of {len(rows)}")
    print()
    print("refused:")
    for item in refused:
        print(f"  {item['place'][:56]:<58}{item['country']:<10}{item['reason'][:36]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
