#!/usr/bin/env python3
"""build_blocked_evidence: the thalassaemia rows that need the missing entity, as a table a reader can check.

The issue claims 321 thalassaemia rows, 270 with a printed denominator, and attaches nothing. This builds the
evidence table so the claim is checkable by opening one file.

It reads the ledger's `data/*.csv` and writes `pilot/genomeos/thalassaemia_blocked.csv` with one row per
thalassaemia phenotype row. Nothing in `data/` is modified; this is a read-only projection into the pilot
folder, which is the only place this session writes.

Counts it prints are expected to equal `scripts/genomeos_offer.py`: 321 rows, 270 with a denominator. If they
do not, this script is wrong and says so rather than adjusting the target.

Usage:
    python pilot/genomeos/build_blocked_evidence.py
"""
from __future__ import annotations

import csv
import glob
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data"
OUT = HERE / "thalassaemia_blocked.csv"

COLUMNS = ["ledger_row_id", "country", "place", "year", "phenotype", "n_examined", "pct_printed",
           "n_affected", "source", "ledger_file"]

# Mirrors scripts/genomeos_offer.py exactly, precedence included, so these counts can be compared with its
# output row for row. A substring test for "thalassaemia" alone gave 323 and 272, which is the wrong answer.
SKIP = {"era_backlog.csv", "leads.csv", "sources.csv", "india_1966_review_leads.csv"}


def bucket(pheno: str) -> str:
    p = (pheno or "").lower()
    if not p:
        return "no phenotype column"
    if "g6pd" in p or "glucose" in p or "favism" in p or "dehydrogenase" in p:
        return "G6PD deficiency"
    if "sickle" in p or "hbs" in p or "drepan" in p:
        return "HbS and sickle-cell"
    if "thal" in p:
        return "thalassaemia"
    if re.search(r"\bhbe\b|hbe ", p):
        return "HbE"
    if re.search(r"\bhbd\b|hbd ", p):
        return "HbD"
    if "hbcs" in p or "constant spring" in p:
        return "HbCS"
    if "hpfh" in p:
        return "HPFH"
    return "other"


def main() -> int:
    rows = []
    for path in sorted(glob.glob(str(DATA / "*.csv"))):
        name = pathlib.Path(path).name
        if "backup" in name or name in SKIP:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                phenotype = (row.get("phenotype") or "").strip()
                if bucket(phenotype) != "thalassaemia":
                    continue
                rows.append({
                    "ledger_row_id": row.get("row_id", ""),
                    "country": row.get("country", ""),
                    "place": row.get("place", ""),
                    "year": row.get("year", ""),
                    "phenotype": phenotype,
                    "n_examined": row.get("n_examined", ""),
                    "pct_printed": row.get("pct_printed", ""),
                    "n_affected": row.get("n_affected", ""),
                    "source": (row.get("source") or "")[:120],
                    "ledger_file": name,
                })

    rows.sort(key=lambda r: (r["country"], r["place"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    with_count = [r for r in rows if r["n_examined"].strip()]
    print(f"{len(rows)} thalassaemia rows -> {OUT.name}")
    print(f"  with a printed denominator: {len(with_count)}")
    print(f"  expected by scripts/genomeos_offer.py: 321 rows, 270 with a denominator")
    status = "MATCH" if (len(rows), len(with_count)) == (321, 270) else "MISMATCH"
    print(f"  {status}")
    print()

    countries: dict[str, int] = {}
    for row in with_count:
        countries[row["country"]] = countries.get(row["country"], 0) + 1
    print("rows with a denominator, by country:")
    for country, count in sorted(countries.items(), key=lambda kv: -kv[1]):
        print(f"  {country:<16}{count:>4}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
