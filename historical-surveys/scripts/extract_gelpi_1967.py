#!/usr/bin/env python3
"""extract_gelpi_1967: Gelpi 1967, G6PD deficiency by locality and sex in Saudi Arabia.

Source: A. P. Gelpi, "Glucose-6-phosphate dehydrogenase deficiency in Saudi Arabia: a survey",
Bulletin of the World Health Organization 1967;37(4):539-546. WHO IRIS handle 10665/266436,
PDF PMC2554365. Table 1 on page 541.

Read from the 300 dpi page image of page 541. Table 1 distributes DCPIP decolorization times by locality and
sex in eight columns, from under 5 minutes to over 120.

**The first version of this file used the wrong column and was caught by arithmetic, not by opinion.**
It treated the ">120 minutes" column as the deficient count, which gives 35 of 329 males, 10.6 per cent. The
paper states 0.23 overall, 0.35 for oasis males, 0.44 for Qatif males and 0.07 for non-oasis males, and none
of those reproduce. The methods section gives the reason: the upper limit of normal decolorization with the
DCPIP test is **20 minutes**. Deficient is therefore every subject above 20 minutes, which is the 20-30, 30-60,
60-120 and over-120 columns summed.

With that criterion every one of the paper's four stated frequencies reproduces:

    Qatif males            51/116  = 44.0 per cent   the paper says 0.44
    oasis males            64/181  = 35.4 per cent   the paper says 0.35
    non-oasis males        11/148  =  7.4 per cent   the paper says 0.07
    all males              75/329  = 22.8 per cent   the paper says 0.23

The rows are printed counts, and the percentages are derived. The check that the columns were read on the
right axis is the paper's own four figures, not our arithmetic alone.

Usage:
    python scripts/extract_gelpi_1967.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "gelpi_1967_saudi_arabia.csv"

SOURCE = (
    "Gelpi AP. Glucose-6-phosphate dehydrogenase deficiency in Saudi Arabia: a survey. "
    "Bull Wld Hlth Org. 1967;37(4):539-546."
)
LINK = "https://iris.who.int/handle/10665/266436"
VERIFICATION = (
    "VERIFIED: read from the 300 dpi page image of PMC2554365.pdf page 541 on 2026-12-01; deficient is every "
    "decolorization time above 20 minutes, which is the paper's own normal limit, and the four frequencies the "
    "paper states reproduce from these counts"
)

# locality, sex, total, deficient (>20 minutes)
ROWS = [
    ("Qatif oasis", "Male", 116, 51),
    ("Qatif oasis", "Female", 67, 17),
    ("Hasa oasis", "Male", 65, 13),
    ("Hasa oasis", "Female", 38, 4),
    ("Eastern Province", "Male", 85, 6),
    ("Eastern Province", "Female", 171, 7),
    ("Western Province", "Male", 63, 5),
    ("Western Province", "Female", 74, 7),
    ("Total", "Male", 329, 75),
    ("Total", "Female", 350, 35),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_derived", "test_method", "table", "page", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []
    for locality, sex, total, deficient in ROWS:
        rows.append({
            "row_id": f"SA-1967-{slug(locality)}-{sex[0]}",
            "country": "Saudi Arabia",
            "place": locality,
            "population": f"{sex} Saudi subjects screened by DCPIP",
            "sex": sex,
            "year": "1967",
            "phenotype": "G6PD deficiency",
            "n_examined": total,
            "n_affected": deficient,
            "pct_derived": round(deficient / total * 100, 2),
            "test_method": "DCPIP screening test, deficient when decolorization time exceeded 20 minutes",
            "table": "Table 1",
            "page": "541",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": (
                "printed total row, do not add to the localities"
                if locality == "Total"
                else "deficient is the sum of the 20-30, 30-60, 60-120 and over-120 minute columns; "
                     "females include heterozygotes"
            ),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("the paper's own four figures, recomputed from these counts:")
    checks = [
        ("Qatif males", 51, 116, 0.44),
        ("oasis males", 51 + 13, 116 + 65, 0.35),
        ("non-oasis males", 6 + 5, 85 + 63, 0.07),
        ("all males", 75, 329, 0.23),
    ]
    for label, deficient, total, stated in checks:
        print(f"  {label:<17} {deficient:>3}/{total:<4} = {deficient / total * 100:>5.1f} per cent   "
              f"paper says {stated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
