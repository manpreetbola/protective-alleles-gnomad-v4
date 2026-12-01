#!/usr/bin/env python3
"""extract_edoziEn_1964: Edozien 1964, G6PD deficiency in Nigerian blood donors.

Source: J. C. Edozien, "Deficiency of glucose-6-phosphate dehydrogenase (G-6-PD) in Nigeria", Bulletin of the
World Health Organization 1964;31:417-421 (page 419 carries the table). WHO IRIS handle 10665/267092,
PDF PMC2555119.

Read from the 300 dpi page image of page 419. The table prints counts per haemoglobin genotype, split on
G-6-PD activity above and below 15 units, and prints no percentage of its own:

    All 100 | AA G-6-PD>15 52 | AA <15 14 | AS >15 19 | AS <15 6 | AC >15 9

The columns sum to 100, so 20 of the 100 men are below the 15-unit line: 14 AA and 6 AS, with no AC deficient.
The percentage is derived from the printed counts and is recorded as derived, not as printed.

**Ascertainment matters here.** The 100 men are blood donors, not a population sample. Donors are screened
for health, which is a mild bias for a trait this one, and the paper's own framing is a pool of deficient
subjects for experimental work, not a population survey.

**A conflict worth knowing about:** the running text on page 420 says the series "includes three males with
haemoglobin genotype AC and G-6-PD deficiency", but the table has AC at 9 men, all G-6-PD above 15. The table
and the text disagree; the table is recorded and the sentence is noted, not reconciled.

Usage:
    python scripts/extract_edozien_1964.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "edozien_1964_nigeria.csv"

SOURCE = (
    "Edozien JC. Deficiency of glucose-6-phosphate dehydrogenase (G-6-PD) in Nigeria. "
    "Bull Wld Hlth Org. 1964;31:417-421."
)
LINK = "https://iris.who.int/handle/10665/267092"
VERIFICATION = (
    "VERIFIED: read from the 300 dpi page image of PMC2555119.pdf page 419 on 2026-12-01; the counts are "
    "printed as they appear, the percentage is derived from them and is not printed by the paper"
)


def main() -> int:
    groups = [("AA", 52, 14), ("AS", 19, 6), ("AC", 9, 0)]
    total_n = sum(normal + deficient for _g, normal, deficient in groups)
    total_def = sum(deficient for _g, _normal, deficient in groups)

    row = {
        "row_id": "NG-1964-IBADAN-G6PD",
        "country": "Nigeria",
        "place": "Ibadan",
        "population": "Adult male Nigerian blood donors, 100 examined",
        "year": "1964",
        "phenotype": "G6PD deficiency",
        "n_examined": total_n,
        "n_affected": total_def,
        "pct_printed": "",
        "pct_derived": round(total_def / total_n * 100, 2),
        "test_method": "G-6-PD activity by the method of Dawson et al., deficient below 15 units",
        "source": SOURCE,
        "page": "419",
        "link": LINK,
        "verification": VERIFICATION,
        "notes": (
            "Genotype split, counts as printed: AA 52 normal and 14 deficient, AS 19 normal and 6 deficient, "
            "AC 9 normal and 0 deficient. The paper prints no percentage, so 20 per cent is derived from the "
            "counts. The running text on page 420 says three AC men were deficient, which contradicts the "
            "table; the table is recorded. Blood donors, not a population sample."
        ),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row.keys()))
        writer.writeheader()
        writer.writerow(row)

    print(f"1 row written to {OUT}")
    print(f"  {total_def} deficient of {total_n} = {total_def / total_n * 100:.1f} per cent (derived)")
    print("  genotype split:", ", ".join(f"{g} {n + d}/{n + d} with {d} deficient" for g, n, d in groups))
    print(f"  columns sum to {total_n}, which is the printed 100")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
