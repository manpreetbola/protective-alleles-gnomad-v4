#!/usr/bin/env python3
"""triage_backlog: mark the lines in the era backlog that cannot yield a carrier row.

The backlog was measured by a harvest threshold, not by relevance: a printed percentage plus a
capitalised token. That produced 957 lines across 97 WHO documents, and most of them are budget
reports, staffing tables and general public-health text. A line that does not carry a
haemoglobinopathy term, in a document whose title does not carry one either, cannot become a carrier
frequency row from this corpus.

This does not delete anything. It changes `state` from UNEXTRACTED to NO_CARRIER_TERM, keeps every
snippet in place, and writes a backup beside the file first. The vocabulary is wide on purpose:
trait, carrier, heterozygote and the older spelling of the disease count. Anaemia alone does not
count, because a prevalence of anaemia is not a carrier frequency.

Usage:
    python scripts/triage_backlog.py            # report only
    python scripts/triage_backlog.py --apply    # rewrite state on the files that have no carrier term
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import pathlib
import re
import shutil
import sys

VAULT = pathlib.Path(__file__).resolve().parents[4]
DEFAULT = VAULT / "research" / "corpus" / "era_backlog.csv"


def find_backlog() -> pathlib.Path:
    """Walk up from the script until the corpus turns up; the repo sits inside the vault tree."""
    for parent in pathlib.Path(__file__).resolve().parents:
        candidate = parent / "research" / "corpus" / "era_backlog.csv"
        if candidate.exists():
            return candidate
    return DEFAULT

WIDE = re.compile(
    r"sickle|sickl|thalass|thalassaem|haemoglobin|hemoglobin|g6pd|g-6-pd|glucose-6|microcyt|"
    r"erythrocyt|osmotic|electrophor|carrier|heterozygot|\btrait\b",
    re.I,
)

MARK = "NO_CARRIER_TERM"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backlog", default=str(find_backlog()))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    path = pathlib.Path(args.backlog)
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = list(reader)

    keep, drop = [], []
    for row in rows:
        if row.get("state") != "UNEXTRACTED":
            continue
        if WIDE.search(row.get("snippet", "")) or WIDE.search(row.get("title", "")):
            keep.append(row)
        else:
            drop.append(row)

    print(f"backlog        {path}")
    print(f"rows           {len(rows)}")
    print(f"keep           {len(keep)}  in {len({r['file'] for r in keep})} documents")
    print(f"mark {MARK:<12} {len(drop)}  in {len({r['file'] for r in drop})} documents")
    print()
    print("documents that keep lines:")
    counts = collections.Counter((r["handle"], r["title"][:58]) for r in keep)
    for (handle, title), count in counts.most_common(12):
        print(f"  {count:>3}  {handle:<14} {title}")

    if not args.apply:
        print("\nreport only. pass --apply to write the states.")
        return 0

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(f"{path.stem}.backup-{stamp}.csv")
    shutil.copy2(path, backup)
    print(f"\nbackup written {backup}")

    for row in drop:
        row["state"] = MARK

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    states = collections.Counter(row["state"] for row in rows)
    print(f"written {path}")
    print("states now:", dict(states))
    return 0


if __name__ == "__main__":
    sys.exit(main())
