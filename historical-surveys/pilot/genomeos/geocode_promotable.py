#!/usr/bin/env python3
"""geocode_promotable: put the 142 promotable rows' places on the map, or refuse them by name.

The first version of this script resolved 12 of 132 places, and the reason was its own fault, not the
data's. Two things were wrong and both are fixed here.

**Compound place strings.** The ledger records places as the paper names them: "Delhi, 11 schools",
"Akre district, Dohuk governorate", "Chaozhou, Guangdong Province". Those are not gazetteer names, so the
lookup returned nothing for 80 of them. This version builds candidate queries by trimming the descriptive
tail off the front of the string and trying the administrative core.

**Language-mismatched country checks.** The gate required the country's English name in the gazetteer's
display name, which rejects a correct hit returned in Chinese. This version geocodes each country once,
takes its bounding box, and requires the hit to fall inside it. Geography, not spelling.

**The radius has a floor, not a default.** Half the diagonal of the hit's bounding box, with a floor of
10 km, because a village is a real place and a zero radius is not. The floor is stated in the provenance
of every row it touches.

Writes:
  pilot/genomeos/promotable_populations.tsv   the literature-populations shape, hits only
  pilot/genomeos/promotable_geocode.csv       every place, hit or refusal, with the reason

Usage:
    python pilot/genomeos/geocode_promotable.py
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
ROWS = HERE / "promotable_thalassaemia.csv"
OUT_POPULATIONS = HERE / "promotable_populations.tsv"
OUT_AUDIT = HERE / "promotable_geocode.csv"
CACHE = HERE / "promotable_geocode_cache_v2.json"

RADIUS_FLOOR_KM = 10.0

# A place that names more than one location, or a survey rather than a place, cannot become a point.
AGGREGATE = re.compile(
    r"\ball\b|\bsix cities\b|military hospital|random adults|island-wide|"
    r"\bcities and counties\b|\bcord blood\b|\bnewborns\b|\bschools?\b$|\bhospital\b",
    re.IGNORECASE,
)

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


def call(query: str, cache: dict) -> dict | None:
    if query in cache:
        return cache[query]
    url = ("https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&"
           + urllib.parse.urlencode({"q": query}))
    request = urllib.request.Request(url, headers={"User-Agent": "historical-surveys-campaign/0.1 (pilot)"})
    try:
        payload = json.loads(urllib.request.urlopen(request, timeout=60).read().decode())
    except Exception:  # noqa: BLE001 - a failed lookup is a refusal, not a crash
        cache[query] = None
        return None
    time.sleep(1.1)
    if not payload:
        cache[query] = None
        return None
    hit = payload[0]
    cache[query] = {
        "lat": float(hit["lat"]),
        "lon": float(hit["lon"]),
        "display_name": hit.get("display_name", ""),
        "boundingbox": hit.get("boundingbox"),
        "type": hit.get("type", ""),
        "class": hit.get("class", ""),
    }
    return cache[query]


def inside(hit: dict, box: list[float]) -> bool:
    south, north, west, east = box
    return south <= hit["lat"] <= north and west <= hit["lon"] <= east


def candidates(place: str, country: str) -> list[str]:
    """Query strings to try, most specific first, each one a real administrative core."""
    parts = [p.strip() for p in place.split(",") if p.strip()]
    out: list[str] = []
    if parts:
        out.append(f"{parts[0]}, {country}")
        out.append(parts[0])
        if len(parts) > 1:
            out.append(f"{parts[0]}, {parts[1]}, {country}")
    out.append(f"{place}, {country}")
    seen, ordered = set(), []
    for item in out:
        if item and item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def main() -> int:
    rows = list(csv.DictReader(ROWS.open(encoding="utf-8")))
    places: dict[tuple[str, str], int] = {}
    for row in rows:
        key = (row["place"].strip(), row["country"].strip())
        places[key] = places.get(key, 0) + 1

    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}

    countries = sorted({country for _place, country in places})
    country_boxes: dict[str, list[float] | None] = {}
    for country in countries:
        hit = call(country, cache) or call(f"{country} country", cache)
        country_boxes[country] = [float(v) for v in hit["boundingbox"]] if hit and hit.get("boundingbox") else None
        print(f"  country box {country:<10}{'ok' if country_boxes[country] else 'MISSING'}")

    populations, audit = [], []
    for (place, country), _count in sorted(places.items()):
        population_id = f"lit-{slug(country)}-{slug(place)}"
        base = {"population_id": population_id, "place": place, "country": country}

        if AGGREGATE.search(place):
            audit.append({**base, "query": "", "status": "refused",
                          "reason": "names a survey or several places, not one location",
                          "display_name": "", "bounding_box": "", "lat": "", "lon": "", "radius_km": ""})
            continue

        box = country_boxes.get(country)
        hit, used = None, ""
        for query in candidates(place, country):
            candidate = call(query, cache)
            if candidate and candidate.get("boundingbox"):
                if box is None or inside(candidate, box):
                    hit, used = candidate, query
                    break
                # an out-of-country hit is worth recording so the refusal is checkable
                if used == "":
                    used = query
        if hit is None:
            audit.append({**base, "query": used or candidates(place, country)[0], "status": "refused",
                          "reason": "no gazetteer hit inside the stated country",
                          "display_name": "", "bounding_box": "", "lat": "", "lon": "", "radius_km": ""})
            continue

        raw_radius = radius_from_box(hit["boundingbox"])
        radius = max(raw_radius, RADIUS_FLOOR_KM)
        floored = " floored at 10 km" if raw_radius < RADIUS_FLOOR_KM else ""
        populations.append({
            "population_id": population_id,
            "lat": f"{hit['lat']:.4f}",
            "lon": f"{hit['lon']:.4f}",
            "uncertainty_radius_km": f"{radius:.1f}",
            "location_type": "administrative" if "admin" in hit["type"] else (hit["type"] or "place"),
            "provenance": (f"gazetteer match for {place!r} in {country}; query {used!r}; "
                           f"bounding box {'|'.join(hit['boundingbox'])}; radius{floored}; "
                           "proposed_unreviewed"),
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
    print()
    print(f"distinct places            {len(places)}")
    print(f"resolved to a point        {len(hits)}")
    print(f"refused                    {len(refused)}")
    print()
    by_country: dict[str, list[int]] = {}
    for item in audit:
        entry = by_country.setdefault(item["country"], [0, 0])
        entry[0 if item["status"] == "hit" else 1] += 1
    print(f"{'country':<12}{'hit':>6}{'refused':>9}")
    for country, (hit_count, miss_count) in sorted(by_country.items(), key=lambda kv: -kv[1][0]):
        print(f"{country:<12}{hit_count:>6}{miss_count:>9}")
    print()
    print("still refused:")
    for item in refused[:20]:
        print(f"  {item['place'][:58]:<60}{item['country']:<10}{item['reason'][:34]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
