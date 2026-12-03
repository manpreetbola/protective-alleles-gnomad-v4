#!/usr/bin/env python3
"""overlap_atlas: which of the ledger's G6PD rows the atlas already holds, and which are new.

The atlas layer `data/raw/map_g6pd_surveys.csv` in the genomeOS repo carries `number_males` and
`number_males_deficient` per row plus a citation. The ledger's G6PD rows carry a denominator, an affected count
where the source printed one, and a percentage everywhere else.

The comparison that survives rounding is the pair (denominator, affected count), because the same survey
entered in both places will have the same two integers. A row whose pair is not in the atlas is either a study
the atlas never took, or a study it took with a different count, and those are different findings.

For rows that carry a percentage but no count, no pair exists to match on, so the script reports the country's
atlas coverage instead of pretending to match.

Usage:
    python scripts/overlap_atlas.py
"""
from __future__ import annotations

import collections
import csv
import glob
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ATLAS = pathlib.Path(r"C:\Users\Bola\vault\genomeos\genomeos-upstream\data\raw\map_g6pd_surveys.csv")


COUNTRY_ALIAS = {
    "TH": "Thailand",
    "Lao PDR": "Lao People's Democratic Republic",
    "Viet Nam": "Vietnam",
    "USA": "United States of America",
    "UK": "United Kingdom",
}


def normalise(country: str) -> str:
    country = (country or "").strip()
    return COUNTRY_ALIAS.get(country, country)


def load_ledger() -> list[dict]:
    rows = []
    for path in sorted(glob.glob(str(DATA / "*.csv"))):
        name = pathlib.Path(path).name
        if name == "era_backlog.csv" or "backup" in name:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                row["_file"] = name
                rows.append(row)
    return [r for r in rows if "G6PD" in (r.get("phenotype") or "")]


def integer(row: dict, key: str) -> int | None:
    value = (row.get(key) or "").strip()
    if not value:
        return None
    try:
        return int(float(value.replace(",", "")))
    except ValueError:
        return None


def main() -> int:
    ledger = load_ledger()
    with ATLAS.open(encoding="utf-8", newline="") as handle:
        atlas = list(csv.DictReader(handle))

    atlas_pairs = collections.defaultdict(list)
    atlas_countries = collections.Counter()
    for row in atlas:
        country = (row.get("country") or "").strip()
        atlas_countries[country] += 1
        n = row.get("number_males")
        d = row.get("number_males_deficient")
        if n and d and d not in ("-", "") and n not in ("-", ""):
            try:
                atlas_pairs[(country, int(n), int(d))].append(row)
            except ValueError:
                pass

    matched = []
    unmatched = []
    no_count = []
    for row in ledger:
        country = normalise(row.get("country"))
        n = integer(row, "n_examined")
        d = integer(row, "n_affected")
        if n is None or d is None:
            no_count.append(row)
            continue
        if (country, n, d) in atlas_pairs:
            matched.append((row, atlas_pairs[(country, n, d)][0]))
        elif any(key[0] == country and key[1] == n for key in atlas_pairs):
            unmatched.append(row)
        else:
            unmatched.append(row)

    print(f"G6PD rows in the ledger   {len(ledger)}")
    print(f"  with a count pair       {len(matched) + len(unmatched)}")
    print(f"  percentage only         {len(no_count)}")
    print()
    print(f"exact (country, tested, deficient) match in the atlas   {len(matched)}")
    print(f"no exact match                                          {len(unmatched)}")
    print()

    print("matched, so already in the atlas:")
    per_country = collections.Counter((row.get("country") or "").strip() for row, _a in matched)
    for country, count in per_country.most_common():
        print(f"  {count:>3}  {country}")
    print()

    print("not matched, so either new or counted differently by the atlas:")
    for row in unmatched:
        print(f"  {row.get('country','?'):<14} n={row.get('n_examined',''):<6} affected={row.get('n_affected',''):<6} "
              f"{row.get('place','')[:38]:<38} [{row['_file']}]")
    print()

    print("countries with a percentage-only G6PD row, and their atlas coverage:")
    for country in sorted({(row.get("country") or "").strip() for row in no_count}):
        print(f"  {country:<14} {atlas_countries.get(country, 0):>3} atlas rows, "
              f"{sum(1 for r in no_count if (r.get('country') or '').strip() == country):>2} ledger rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
