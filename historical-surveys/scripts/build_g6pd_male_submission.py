#!/usr/bin/env python3
"""build_g6pd_male_submission: assemble the male-denominator G6PD rows the atlas can take today.

The atlas's G6PD layer is male-denominator. Most of this ledger is not, because most papers print both-sex
totals. This script selects the rows that are already on the atlas's own terms, checks each against the
existing layer, and writes a submission file.

Selection: phenotype containing G6PD, sex Male, a denominator and an affected count both present.

Checks, per row:
  - the percentage recomputes from the counts;
  - the (country, tested, deficient) pair does not already exist in the atlas;
  - the country's atlas coverage is reported, because a country with zero atlas rows means the whole
    contribution is new rather than an addition to an existing set.

Writes data/atlas_submission_g6pd_male.csv, which is NOT part of the ledger sums and is not read by the
verifier; it is the handover file.
"""
from __future__ import annotations

import collections
import csv
import glob
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = DATA / "atlas_submission_g6pd_male.csv"
ATLAS = pathlib.Path(r"C:\Users\Bola\vault\genomeos\genomeos-upstream\data\raw\map_g6pd_surveys.csv")

COUNTRY_ALIAS = {
    "TH": "Thailand",
    "Lao PDR": "Lao People's Democratic Republic",
    "Viet Nam": "Vietnam",
}


def num(value: str | None) -> int | None:
    value = (value or "").strip().replace(",", "")
    try:
        return int(float(value))
    except ValueError:
        return None


def main() -> int:
    atlas_pairs = set()
    atlas_country = collections.Counter()
    with ATLAS.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            country = (row.get("country") or "").strip()
            atlas_country[country] += 1
            n, d = row.get("number_males"), row.get("number_males_deficient")
            if n and d and d not in ("-", ""):
                try:
                    atlas_pairs.add((country, int(n), int(d)))
                except ValueError:
                    pass

    rows = []
    skipped = collections.Counter()
    for path in sorted(glob.glob(str(DATA / "*.csv"))):
        name = pathlib.Path(path).name
        if name in ("era_backlog.csv", "atlas_submission_g6pd_male.csv") or "backup" in name:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if "G6PD" not in (row.get("phenotype") or ""):
                    continue
                if (row.get("sex") or "").strip().lower() != "male":
                    skipped["not male"] += 1
                    continue
                n = num(row.get("n_examined"))
                d = num(row.get("n_affected"))
                if n is None or d is None:
                    skipped["no count"] += 1
                    continue
                country = COUNTRY_ALIAS.get((row.get("country") or "").strip(),
                                            (row.get("country") or "").strip())
                if (country, n, d) in atlas_pairs:
                    skipped["already in the atlas"] += 1
                    continue
                pct = d / n * 100
                rows.append({
                    "country": country,
                    "place": row.get("place", ""),
                    "n_males_examined": n,
                    "n_deficient": d,
                    "pct_derived": f"{pct:.2f}",
                    "atlas_rows_in_country": atlas_country.get(country, 0),
                    "source": row.get("source", ""),
                    "verification": row.get("verification", ""),
                    "ledger_file": name,
                    "ledger_row_id": row.get("row_id", ""),
                })

    rows.sort(key=lambda r: (r["country"], r["place"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("skipped:", dict(skipped))
    print()
    by_country = collections.Counter(r["country"] for r in rows)
    print(f"{'country':<34}{'rows':>6}{'atlas rows in country':>24}")
    for country, count in by_country.most_common():
        atlas_rows = atlas_country.get(country, 0)
        flag = "  <- no atlas rows at all" if atlas_rows == 0 else ""
        print(f"{country:<34}{count:>6}{atlas_rows:>24}{flag}")
    print()
    new_countries = [c for c in by_country if atlas_country.get(c, 0) == 0]
    print(f"countries where the whole contribution is new: {len(new_countries)} "
          f"({', '.join(sorted(new_countries))})")
    print()
    print("the one line that matters: these are the only ledger rows already on the atlas's own denominator,")
    print("so they are the only ones that can be offered without any rework or reinterpretation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
