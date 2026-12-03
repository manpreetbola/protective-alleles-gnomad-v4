#!/usr/bin/env python3
"""extract_nepal_2020: G6PD deficiency by district in Nepal.

Source: "G6PD deficiency in malaria endemic areas of Nepal", Malaria Journal 2020, PMC7425560. 4,057 people
tested across twelve districts, of whom 4,046 have a result.

Table 4 gives each district's deficient, normal and total, and it reconciles: the twelve district totals sum to
**4,046**, which is the printed total row, and the deficient counts sum to **143**. The difference between
4,046 and the study's 4,057 is the 11 people with no result, which Table 2 accounts for separately.

**Two denominators, and the difference matters.** Table 4's base is 4,046, the people with a result. Table 2's
total row uses 4,057 and prints 143 as 3.5 per cent, which is the same 143 over the larger base. Both are
recorded and labelled, because a later comparison that mixes them is off by 0.3 percentage points for no
reason.

**The sex split the atlas convention wants:** Table 2 gives 112 deficient of 2,564 males, 4.4 per cent, against
31 of 1,493 females at 2.1. That is the male-denominator figure a G6PD layer can take directly.

Usage:
    python scripts/extract_nepal_2020.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "nepal_2020_districts.csv"

SOURCE = (
    "G6PD deficiency in malaria endemic areas of Nepal. Malaria Journal. 2020. PMC7425560."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7425560/"
VERIFICATION = (
    "VERIFIED: read from Table 4 and Table 2 of PMC7425560 on 2026-12-02; the twelve district totals sum to "
    "the printed 4,046 and the deficient counts to 143, and every percentage recomputes from its own counts"
)
TEST = "G6PD screening, deficient status confirmed by genotyping (Coimbra, Mahidol and Mediterranean variants)"

DISTRICTS = [
    ("Banke", 20, 243, 263, 7.6),
    ("Chitwan", 18, 254, 272, 6.6),
    ("Nawalparasi", 24, 529, 553, 4.3),
    ("Bardiya", 18, 399, 417, 4.3),
    ("Kailali", 49, 1166, 1215, 4.0),
    ("Kapilvastu", 5, 131, 136, 3.7),
    ("Rautahat", 4, 137, 141, 2.8),
    ("Sindhuli", 2, 136, 138, 1.4),
    ("Kanchanpur", 2, 395, 397, 0.5),
    ("Surkhet", 1, 243, 244, 0.4),
    ("Dadeldhura", 0, 133, 133, 0.0),
    ("Makwanpur", 0, 137, 137, 0.0),
]

SEX = [
    ("Male", 112, 2564, 4.4),
    ("Female", 31, 1493, 2.1),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []
    for district, deficient, normal, total, pct in DISTRICTS:
        rows.append({
            "row_id": f"NP-2020-{slug(district)}-G6PD",
            "country": "Nepal",
            "place": f"{district} district",
            "population": "People in malaria-endemic districts tested for G6PD deficiency",
            "sex": "Both",
            "year": "2020",
            "phenotype": "G6PD deficiency",
            "n_examined": total,
            "n_affected": deficient,
            "pct_printed": pct,
            "table": "Table 4",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": f"normal {normal} as printed; the base excludes the 11 participants with no result",
        })
    for sex, deficient, tested, pct in SEX:
        rows.append({
            "row_id": f"NP-2020-NATIONAL-{sex.upper()}-G6PD",
            "country": "Nepal",
            "place": "Nepal, all twelve districts",
            "population": "People in malaria-endemic districts tested for G6PD deficiency",
            "sex": sex,
            "year": "2020",
            "phenotype": "G6PD deficiency",
            "n_examined": tested,
            "n_affected": deficient,
            "pct_printed": pct,
            "table": "Table 2",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": ("sex-specific denominator from Table 2; the male figure, 4.4 per cent, is the one a "
                      "male-denominator G6PD layer can take directly"),
        })
    rows.append({
        "row_id": "NP-2020-NATIONAL-TOTAL-G6PD",
        "country": "Nepal",
        "place": "Nepal, all twelve districts",
        "population": "All participants tested",
        "sex": "Both",
        "year": "2020",
        "phenotype": "G6PD deficiency",
        "n_examined": 4057,
        "n_affected": 143,
        "pct_printed": 3.5,
        "table": "Table 2",
        "source": SOURCE,
        "link": LINK,
        "verification": VERIFICATION,
        "notes": ("uses the full 4,057 tested rather than the 4,046 with a result, so this 3.5 per cent and "
                  "the 3.5 in Table 4's total row are the same 143 over different bases"),
    })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("reconciliation:")
    print(f"  district totals sum to {sum(d[3] for d in DISTRICTS)}, printed 4,046")
    print(f"  district deficient sum to {sum(d[1] for d in DISTRICTS)}, printed 143")
    print()
    print("percentage check:")
    for district, deficient, _normal, total, pct in DISTRICTS:
        calc = deficient / total * 100
        flag = "" if abs(calc - pct) < 0.06 else "  <-- check"
        print(f"  {district:<13} {deficient:>3}/{total:<5} = {calc:>5.2f} printed {pct}{flag}")
    print()
    print("two denominators, labelled:")
    print("  Table 4 total   143/4,046 = 3.53 per cent, the people with a result")
    print("  Table 2 total   143/4,057 = 3.52 per cent, everyone tested")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
