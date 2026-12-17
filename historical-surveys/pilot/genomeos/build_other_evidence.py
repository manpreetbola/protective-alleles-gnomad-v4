#!/usr/bin/env python3
"""build_other_evidence: the 102 geocoded G6PD and HbS rows in the carrier-observation shape.

Same contract as the thalassaemia table, with two differences that come from the data rather than from taste.

**1. Two variant identities, both of which already exist.**
  G6PD deficiency -> phenotype:g6pd-deficiency
  sickle-cell trait -> chr11-5227002-T-A with rsid rs334
This is the half of the promotable set that needs no name from anyone.

**2. Sex is a stratum and the schema has no sex column.** G6PD is X-linked, so a male-only denominator and a
both-sex denominator are not the same measurement. 43 of the 102 rows are single-sex. Those rows get the sex
appended to the population id (…-male, …-female) and to the assay text, and this builder writes the matching
stratum rows into the populations table so every id has a home. Whether the house wants sex encoded that way
or as a new column is a question for the maintainer and is flagged in the accompanying note.

Fields that the source does not give are refused, not defaulted: assay, date, sampling design and
ascertainment follow the same rules as the thalassaemia table.

Writes:
  pilot/genomeos/promotable_other_evidence.csv
  pilot/genomeos/promotable_other_evidence_refusals.csv
  pilot/genomeos/promotable_other_populations.tsv   place rows plus one stratum row per sex-specific id

Usage:
    python pilot/genomeos/build_other_evidence.py
"""
from __future__ import annotations

import csv
import glob
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ROWS = HERE / "promotable_g6pd_hbs.csv"
POPULATIONS_IN = HERE / "promotable_g6pd_hbs_populations.tsv"
OUT = HERE / "promotable_other_evidence.csv"
REFUSALS = HERE / "promotable_other_evidence_refusals.csv"
POPULATIONS_OUT = HERE / "promotable_other_populations.tsv"

INGEST_VERSION = "pilot-2026-12-16"
CONTRACT = ["variant_id", "rsid", "population_id", "lat", "lon", "radius_km", "carriers", "n_individuals",
            "source_record_id", "source", "assay", "date_lower", "date_upper", "sampling_design",
            "disease_ascertainment_excluded", "cohort_id", "ingest_version"]
REFUSAL_COLUMNS = ["ledger_row_id", "bucket", "place", "country", "missing", "why"]
POPULATION_COLUMNS = ["population_id", "lat", "lon", "uncertainty_radius_km", "location_type",
                      "provenance", "biocultural_notice", "registry_version"]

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
ASCERTAINMENT_EXCLUDED_BY_DESIGN = {"population_random", "carrier_screening", "newborn_screening",
                                    "healthy_reference"}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]


def years_of(text: str) -> tuple[int, int] | None:
    found = [int(y) for y in re.findall(r"\b(1[89]\d\d|20\d\d)\b", text or "")]
    if not found:
        return None
    return min(found), max(found)


def design_of(text: str) -> str | None:
    low = (text or "").lower()
    for name, pattern in DESIGN_HINTS:
        if re.search(pattern, low):
            return name
    return None


def sex_suffix(sex: str) -> str:
    s = (sex or "").strip().lower()
    if s == "male":
        return "male"
    if s == "female":
        return "female"
    return ""


def main() -> int:
    places = {row["population_id"]: row for row in csv.DictReader(
        POPULATIONS_IN.open(encoding="utf-8"), delimiter="\t")}

    full: dict[str, dict] = {}
    for path in glob.glob(str(ROOT / "data" / "*.csv")):
        if "backup" in path:
            continue
        for row in csv.DictReader(open(path, encoding="utf-8")):
            if row.get("row_id"):
                full[row["row_id"]] = row

    evidence, refusals, stratum_populations = [], [], []
    seen_strata: set[str] = set()

    for row in csv.DictReader(ROWS.open(encoding="utf-8")):
        bucket = row["bucket"]
        base_id = f"lit-{slug(row['country'])}-{slug(row['place'])}"
        if base_id not in places:
            refusals.append({"ledger_row_id": row["ledger_row_id"], "bucket": bucket, "place": row["place"],
                             "country": row["country"], "missing": "coordinate",
                             "why": "the place was refused by the geocoder"})
            continue

        original = full.get(row["ledger_row_id"], {})
        missing = []

        test_method = (original.get("test_method") or "").strip()
        assay = test_method or row["phenotype"].strip()
        if not assay:
            missing.append("assay")

        years = years_of(row.get("year", ""))
        if years is None:
            missing.append("date")

        design_source = " ".join(filter(None, [
            original.get("population", ""), original.get("test_method", ""),
            original.get("sampling_frame", ""), original.get("notes", ""), row.get("place", ""),
        ]))
        design = design_of(design_source)
        if design is None:
            missing.append("sampling_design")
        elif design not in ASCERTAINMENT_EXCLUDED_BY_DESIGN:
            missing.append("disease_ascertainment_excluded")

        if missing:
            refusals.append({"ledger_row_id": row["ledger_row_id"], "bucket": bucket, "place": row["place"],
                             "country": row["country"], "missing": ",".join(sorted(set(missing))),
                             "why": "a required field is not readable from the source"})
            continue

        suffix = sex_suffix(row.get("sex", ""))
        population_id = f"{base_id}-{suffix}" if suffix else base_id
        if suffix and population_id not in seen_strata:
            seen_strata.add(population_id)
            base = places[base_id]
            stratum_populations.append({
                **base,
                "population_id": population_id,
                "provenance": base["provenance"] + f"; sex stratum '{suffix}' of {base_id}",
            })

        if suffix:
            assay = f"{assay}; {suffix} only"

        evidence.append({
            "variant_id": ("phenotype:g6pd-deficiency" if bucket == "G6PD" else "chr11-5227002-T-A"),
            "rsid": ("" if bucket == "G6PD" else "rs334"),
            "population_id": population_id,
            "lat": places[base_id]["lat"],
            "lon": places[base_id]["lon"],
            "radius_km": places[base_id]["uncertainty_radius_km"],
            "carriers": row["n_affected"],
            "n_individuals": row["n_examined"],
            "source_record_id": row["ledger_row_id"],
            "source": row["source"],
            "assay": assay[:300],
            "date_lower": years[0],
            "date_upper": years[1],
            "sampling_design": design,
            "disease_ascertainment_excluded": "True",
            "cohort_id": f"lit-{row['ledger_row_id'].lower()}",
            "ingest_version": INGEST_VERSION,
        })

    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CONTRACT)
        writer.writeheader()
        writer.writerows(evidence)
    with REFUSALS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REFUSAL_COLUMNS)
        writer.writeheader()
        writer.writerows(refusals)

    # places table: every place row that has evidence, plus the sex-stratum rows
    used_base = {re.sub(r"-(male|female)$", "", e["population_id"]) for e in evidence}
    place_rows = [places[pid] for pid in used_base if pid in places]
    all_populations = place_rows + stratum_populations
    with POPULATIONS_OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=POPULATION_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(all_populations)

    print(f"evidence rows   {len(evidence)} of {sum(1 for _ in csv.DictReader(ROWS.open(encoding='utf-8')))}")
    print(f"refused         {len(refusals)}")
    print(f"places + strata {len(all_populations)} ({len(place_rows)} places, {len(stratum_populations)} sex strata)")
    print()
    from collections import Counter
    print("by variant:", dict(Counter(e["variant_id"] for e in evidence)))
    print("by design:", dict(Counter(e["sampling_design"] for e in evidence)))
    print("sex strata:", len(stratum_populations))
    r = Counter(x["missing"] for x in refusals)
    print("refusals by field:", dict(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
