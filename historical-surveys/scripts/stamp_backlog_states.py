#!/usr/bin/env python3
"""stamp_backlog_states: give every live backlog line a state that says what it is, per document.

The 105 remaining lines sit in 26 documents, and the documents are not the same kind of thing. Seven of them
are the authors' own surveys. The rest are reviews, memoranda, programme reports and Update articles that
compile other people's numbers, plus three that are not about carrier frequency at all.

That distinction decides the state, because the campaign's own rule already says a row read inside another
paper is SECONDARY until its own paper is opened:

    TO_READ          a primary survey with a table this campaign has not read yet
    SECONDARY        a compilation, review, memorandum or programme report: leads, not rows
    NO_CARRIER_TERM  the line matched the vocabulary but the document has no carrier-frequency data

Nothing is deleted and no snippet changes. Only `state` moves, and the mapping is written down here with the
evidence for each document: the first page of its OCR text.

Usage:
    python scripts/stamp_backlog_states.py            # report
    python scripts/stamp_backlog_states.py --apply    # write the states
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import pathlib
import shutil
import sys

VAULT = pathlib.Path(__file__).resolve().parents[4]

# file -> (state, why). The evidence is the document's own first page.
MAPPING: dict[str, tuple[str, str]] = {
    # the authors' own surveys, a table still to be read
    "10665_262935.txt": ("TO_READ", "primary: Siniscalco 1966, the authors' own 52 Sardinian villages"),
    "10665_266683.txt": ("TO_READ", "primary: Kruatrachue 1969, the authors' own Thailand province table"),
    "10665_261244.txt": ("TO_READ", "primary: Sangani and Sukumaran, thalassaemia in Bombay"),
    "10665_266436.txt": ("TO_READ", "primary: G6PD deficiency in Saudi Arabia, a previous survey reported"),
    "10665_267092.txt": ("TO_READ", "primary: Edozien 1964, G6PD deficiency in Nigeria"),
    "10665_262019.txt": ("TO_READ", "primary: G6PD deficiency in relation to altitude, 1980"),
    "10665_262424.txt": ("TO_READ", "primary: Kruatrachue 1970, morbidity and mortality in Thailand"),
    "10665_48031.txt": ("TO_READ", "primary: Angastiniotis and colleagues on the Cyprus programme"),
    # compilations and reviews: leads, not rows
    "10665_263207.txt": ("SECONDARY", "review: Haemoglobinopathies and allied problems in the Indian subcontinent"),
    "10665_59294.txt": ("SECONDARY", "working-group report: 1985 update, tables already extracted"),
    "10665_264831.txt": ("SECONDARY", "memorandum: community control of hereditary anaemias, WHO meeting"),
    "10665_264889.txt": ("SECONDARY", "memorandum, French: same meeting as 264831"),
    "10665_264817.txt": ("SECONDARY", "review: hereditary anaemias, Update series article"),
    "10665_264888.txt": ("SECONDARY", "review, French: same article as 264817"),
    "10665_260451.txt": ("SECONDARY", "programme survey: community genetics services in Europe, a report on a survey"),
    "10665_51284.txt": ("SECONDARY", "review: Modell and Bulyzhenkov, distribution and control of genetic disorders"),
    "10665_261788.txt": ("SECONDARY", "review: nutritional anaemia, an Update series article"),
    "10665_265042.txt": ("SECONDARY", "review: fetal diagnosis of hereditary diseases, an Update series article"),
    "10665_222088.txt": ("SECONDARY", "note: sickle cell disease in the Caribbean, bilingual summary"),
    "10665_222093.txt": ("SECONDARY", "serial: Weekly Epidemiological Record issue, same Caribbean note"),
    "10665_162140.txt": ("SECONDARY", "report: Executive Board, blood and blood products"),
    "10665_39849.txt": ("SECONDARY", "guide: iron deficiency anaemia through primary care, no carrier survey"),
    "10665_265748.txt": ("SECONDARY", "discussion: Edington and Lehmann 1956, read in full, no table"),
    # vocabulary match with no carrier data in the document
    "10665_365440.txt": ("NO_CARRIER_TERM", "onchocerciasis epidemiology in Ghana, not a haemoglobinopathy document"),
    "10665_261141.txt": ("NO_CARRIER_TERM", "laboratory study: P. falciparum invasion of erythrocyte types"),
    "10665_261161.txt": ("NO_CARRIER_TERM", "laboratory study: cofactors and vitamins in malarial parasites"),
}


def find_backlog() -> pathlib.Path:
    for parent in pathlib.Path(__file__).resolve().parents:
        candidate = parent / "research" / "corpus" / "era_backlog.csv"
        if candidate.exists():
            return candidate
    raise SystemExit("cannot find era_backlog.csv")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backlog", default=None)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    path = pathlib.Path(args.backlog) if args.backlog else find_backlog()
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = list(reader)

    live = [row for row in rows if row["state"] == "UNEXTRACTED"]
    unknown = sorted({row["file"] for row in live} - set(MAPPING))
    if unknown:
        print("REFUSED: these live documents have no classification:", unknown)
        return 1

    changed = 0
    plan: dict[str, int] = collections.Counter()
    for row in rows:
        if row["state"] != "UNEXTRACTED":
            continue
        state, _why = MAPPING[row["file"]]
        if state != "UNEXTRACTED":
            row["state"] = state
            changed += 1
            plan[state] += 1

    print(f"live lines before   {len(live)}")
    print(f"lines restamped     {changed}")
    for state, count in plan.most_common():
        print(f"  {state:<18} {count}")
    leftovers = [row for row in rows if row["state"] == "UNEXTRACTED"]
    print(f"still TO_READ-class {len(leftovers)} in {len({r['file'] for r in leftovers})} documents")

    print()
    print("documents, in the order they matter:")
    for file, (state, why) in sorted(MAPPING.items(), key=lambda kv: (kv[1][0], kv[0])):
        count = sum(1 for row in live if row["file"] == file)
        print(f"  {state:<18} {count:>3} lines  {file:<20} {why}")

    if not args.apply:
        print("\nreport only. pass --apply to write the states.")
        return 0

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(f"{path.stem}.backup-{stamp}.csv")
    shutil.copy2(path, backup)
    print(f"\nbackup written {backup}")

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print("states now:", dict(collections.Counter(row["state"] for row in rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
