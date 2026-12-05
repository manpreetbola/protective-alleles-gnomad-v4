#!/usr/bin/env python3
"""build_promotable_evidence: the 130 geocoded rows in the carrier-observation shape.

This is the last mechanical step before issue #515 stops being a question. It joins three things:

  promotable_thalassaemia.csv   the rows with a printed denominator, a printed count and a percentage
                                that recomputes
  promotable_populations.tsv    the coordinate, radius and gazetteer provenance for each place
  CARRIER_OBSERVATIONS_SCHEMA   the 16 columns genomeOS already accepts

**Six fields are required and four of them are judgement, so rows drop.** `assay`, `sampling_design`,
`disease_ascertainment_excluded` and the date range are not in every ledger row, and their rules forbid
defaulting any of them. A row is refused when a field cannot be read from the source, and the refusal is
counted and named. That is the honest form of the claim in #515: how many rows survive contact with the
contract, not how many exist.

`carriers` and `n_individuals` are the printed counts. Nothing is derived here, which is the whole point
of the promotable set.

Writes:
  pilot/genomeos/promotable_evidence.csv         the 16 contract columns
  pilot/genomeos/promotable_evidence_refusals.csv  every refused row and which field stopped it

Usage:
    python pilot/genomeos/build_promotable_evidence.py
"""
from __future__ import annotations

import csv
import glob
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ROWS = HERE / "promotable_thalassaemia.csv"
POPULATIONS = HERE / "promotable_populations.tsv"
OUT = HERE / "promotable_evidence.csv"
REFUSALS = HERE / "promotable_evidence_refusals.csv"

VARIANT_ID = "phenotype:thalassaemia-trait"
INGEST_VERSION = "pilot-2026-12-04"

CONTRACT = ["variant_id", "rsid", "population_id", "lat", "lon", "radius_km", "carriers", "n_individuals",
            "source_record_id", "source", "assay", "date_lower", "date_upper", "sampling_design",
            "disease_ascertainment_excluded", "cohort_id", "ingest_version"]
REFUSAL_COLUMNS = ["ledger_row_id", "place", "country", "missing", "why"]

#: Mirrors DESIGN_HINTS in scripts/genomeos_offer.py, so sampling design is judged the same way there.
DESIGN_HINTS = [
    ("newborn_screening", r"newborn|nouveau-n|neugeb|cord blood|sang de cordon"),
    ("carrier_screening", r"premarital|pre-marital|couple|pregnant|antenatal|carrier screening|"
                          r"prevention programme|screening programme|screening"),
    ("healthy_reference", r"blood donor|donor|healthy|reference"),
    ("clinical_case", r"patient|hospital|case"),
    ("clinical_control", r"control"),
    ("population_random", r"random|population sample|schoolchild|village|province|region|district|woreda|"
                          r"school|recruit|general population"),
]

#: A design that samples people without regard to their disease status excludes ascertainment by
#: construction. A clinical case series does not, and is refused rather than flagged false.
ASCERTAINMENT_EXCLUDED_BY_DESIGN = {"population_random", "carrier_screening", "newborn_screening",
                                    "healthy_reference"}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]


def population_id_for(place: str, country: str) -> str:
    return f"lit-{slug(country)}-{slug(place)}"


def design_of(text: str) -> str | None:
    low = (text or "").lower()
    for name, pattern in DESIGN_HINTS:
        if re.search(pattern, low):
            return name
    return None


def years_of(text: str) -> tuple[int, int] | None:
    found = [int(y) for y in re.findall(r"\b(1[89]\d\d|20\d\d)\b", text or "")]
    if not found:
        return None
    return min(found), max(found)


def main() -> int:
    populations = {}
    for row in csv.DictReader(POPULATIONS.open(encoding="utf-8"), delimiter="\t"):
        populations[row["population_id"]] = row

    by_place = {}
    for population_id, row in populations.items():
        # the population id encodes country and place; keep the lookup by the pair instead
        by_place[population_id] = row

    ledger = {}
    for row in csv.DictReader(ROWS.open(encoding="utf-8")):
        ledger[row["ledger_row_id"]] = row

    # the promotable table is a projection and drops `population` and `notes`, which is where the
    # sampling design is written, so the full source row is recovered by id
    full: dict[str, dict] = {}
    for path in glob.glob(str(ROOT / "data" / "*.csv")):
        if "backup" in path:
            continue
        for row in csv.DictReader(open(path, encoding="utf-8")):
            row_id = row.get("row_id")
            if row_id:
                full[row_id] = row

    evidence, refusals, used_populations = [], [], set()
    for row in ledger.values():
        population_id = population_id_for(row["place"].strip(), row["country"].strip())
        if population_id not in by_place:
            refusals.append({"ledger_row_id": row["ledger_row_id"], "place": row["place"],
                             "country": row["country"], "missing": "coordinate",
                             "why": "the place was refused by the geocoder"})
            continue

        population = by_place[population_id]
        missing = []

        assay = (row.get("phenotype") or "").strip()
        if not assay:
            missing.append("assay")

        years = years_of(row.get("year", ""))
        if years is None:
            missing.append("date")

        original = full.get(row["ledger_row_id"], {})
        design_source = " ".join(filter(None, [
            original.get("population", ""), original.get("test_method", ""), original.get("sampling_frame", ""),
            original.get("notes", ""), original.get("quote", ""), row.get("place", ""),
        ]))
        design = design_of(design_source)
        if design is None:
            missing.append("sampling_design")
        elif design not in ASCERTAINMENT_EXCLUDED_BY_DESIGN:
            missing.append("disease_ascertainment_excluded")

        if missing:
            refusals.append({"ledger_row_id": row["ledger_row_id"], "place": row["place"],
                             "country": row["country"], "missing": ",".join(sorted(set(missing))),
                             "why": "a required field is not readable from the source"})
            continue

        evidence.append({
            "variant_id": VARIANT_ID,
            "rsid": "",
            "population_id": population_id,
            "lat": population["lat"],
            "lon": population["lon"],
            "radius_km": population["uncertainty_radius_km"],
            "carriers": row["n_affected"],
            "n_individuals": row["n_examined"],
            "source_record_id": row["ledger_row_id"],
            "source": row["source"],
            "assay": assay,
            "date_lower": years[0],
            "date_upper": years[1],
            "sampling_design": design,
            "disease_ascertainment_excluded": "True",
            "cohort_id": f"lit-{row['ledger_row_id'].lower()}",
            "ingest_version": INGEST_VERSION,
        })
        used_populations.add(population_id)

    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CONTRACT)
        writer.writeheader()
        writer.writerows(evidence)
    with REFUSALS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REFUSAL_COLUMNS)
        writer.writeheader()
        writer.writerows(refusals)

    print(f"evidence rows      {len(evidence)} of {len(ledger)} promotable rows")
    print(f"distinct places    {len(used_populations)}")
    print(f"refused            {len(refusals)}")
    print()
    reasons: dict[str, int] = {}
    for item in refusals:
        reasons[item["missing"]] = reasons.get(item["missing"], 0) + 1
    for reason, count in sorted(reasons.items(), key=lambda kv: -kv[1]):
        print(f"  {count:>4}  stopped by {reason}")
    print()
    designs: dict[str, int] = {}
    for row in evidence:
        designs[row["sampling_design"]] = designs.get(row["sampling_design"], 0) + 1
    for name, count in sorted(designs.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<20}{count:>4}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
