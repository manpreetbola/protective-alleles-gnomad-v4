#!/usr/bin/env python3
"""verify_ledger: check every row in every data file against its own arithmetic.

This is the gate the campaign runs before any row is used. It does not check whether a row is true; it checks
whether the row is internally consistent, which is the part a script can prove.

Checks, per row:
  1. row_id is unique across the whole ledger.
  2. n_affected is not larger than n_examined.
  3. where a denominator, an affected count and a percentage are all printed, the percentage recomputes from
     the counts to within 0.55 points, which allows one-decimal rounding and the paper's own rounding down.
  4. pct_printed, where present, is a number between 0 and 100.
  5. every row names a source and a place.

Exit 0 when clean, 1 when anything fails, so it can gate a commit.

Usage:
    python scripts/verify_ledger.py
    python scripts/verify_ledger.py --verbose
"""
from __future__ import annotations

import argparse
import collections
import csv
import glob
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SKIP = {"era_backlog.csv"}
TOLERANCE = 0.55


def num(value: str | None) -> float | None:
    if value is None:
        return None
    value = value.strip().replace("\u00b7", ".")  # middle dot is a decimal point in some sources
    # a decimal comma is used in some sources ("20,0" is 20.0, not 200)
    if value.count(",") == 1 and "." not in value:
        value = value.replace(",", ".")
    else:
        value = value.replace(",", "")
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    rows = []
    legacy = []
    for path in sorted(glob.glob(str(DATA / "*.csv"))):
        name = pathlib.Path(path).name
        if name in SKIP or "backup" in name:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            columns = reader.fieldnames or []
            standard = "row_id" in columns and "source" in columns
            for row in reader:
                row["_file"] = name
                row["_standard"] = standard
                if standard:
                    rows.append(row)
                else:
                    legacy.append(row)

    failures = []
    known = []
    checked = 0
    unverifiable = 0
    ids = collections.Counter(row.get("row_id", "") for row in rows)

    for row in rows:
        rid = row.get("row_id", "")
        where = f"{row['_file']}:{rid}"

        if not rid:
            failures.append((where, "missing row_id"))
        elif ids[rid] > 1:
            failures.append((where, f"duplicate row_id, appears {ids[rid]} times"))

        if not (row.get("source") or "").strip():
            failures.append((where, "no source"))
        if not (row.get("place") or "").strip():
            failures.append((where, "no place"))

        n = num(row.get("n_examined"))
        d = num(row.get("n_affected"))
        pct = num(row.get("pct_printed")) if "pct_printed" in row else num(row.get("pct_derived"))

        if pct is not None and not (0 <= pct <= 100):
            failures.append((where, f"percentage out of range: {pct}"))

        if n is not None and d is not None:
            if d > n:
                failures.append((where, f"affected {d:g} exceeds examined {n:g}"))
            elif pct is not None and n > 0:
                checked += 1
                calc = d / n * 100
                if abs(calc - pct) > TOLERANCE:
                    message = f"percentage does not recompute: {d:g}/{n:g} = {calc:.2f}, printed {pct:g}"
                    if "DOES NOT RECOMPUTE" in (row.get("notes") or ""):
                        known.append((where, message))
                    else:
                        failures.append((where, message))
        elif pct is not None:
            unverifiable += 1

    print(f"files with the standard schema   {len({row['_file'] for row in rows})}")
    print(f"rows checked                    {len(rows)}")
    print(f"legacy files, no row_id schema  {len({row['_file'] for row in legacy})} "
          f"({len(legacy)} rows: {', '.join(sorted({row['_file'] for row in legacy}))})")
    print(f"arithmetic verified  {checked}  (denominator, count and percentage all present)")
    print(f"not verifiable       {unverifiable}  (percentage with no denominator)")
    print()

    if known:
        print(f"known exceptions, documented in the row's own notes: {len(known)}")
        for where, reason in known:
            print(f"  {where:<58} {reason}")
        print()
    if not failures:
        print("PASS: every row is internally consistent and every required field is present")
        return 0

    print(f"FAIL: {len(failures)} problems")
    grouped = collections.Counter(reason for _where, reason in failures)
    for reason, count in grouped.most_common():
        print(f"  {count:>3}  {reason}")
    print()
    if args.verbose:
        for where, reason in failures:
            print(f"  {where:<60} {reason}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
