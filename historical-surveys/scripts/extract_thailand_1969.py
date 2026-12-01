#!/usr/bin/env python3
"""extract_thailand_1969: Table 1 of Kruatrachue et al. 1969, read from the page image.

Source: M. Kruatrachue, M. Bhaibulaya, K. Klongkamnaunkarn and C. Harinasuta, "Haemoglobinopathies and
malaria in Thailand", Bulletin of the World Health Organization 1969;40(3):459-463, Table 1 on page 460.
WHO IRIS handle 10665/266683, PDF PMC2554649.

**This file exists because the first extraction of this table was wrong.** That one was read from the WHO
OCR text bundle, where the numbers come through in the right order but with no column boundaries. The CSV
written from it put every measure one column to the left: the Haemoglobin E count was recorded as
malaria-positive, the beta-thalassaemia count as HbE, the alpha-thalassaemia count as beta-thalassaemia,
and the malaria count as alpha-thalassaemia. Every number was real and every label was wrong.

The rule this campaign already carries is that a table is read from the page image and never from the OCR
text. This is that rule catching a real error rather than a hypothetical one.

The page image, at 300 dpi, gives:

    Province          examined  HbE n/%      beta-thal n/%   alpha-thal n/%   malaria n/%    P.f. n/% of positives / % of examined
    Rayong            348       80 / 23.0    12 / 3.4        64 / 18.4        44 / 12.6      28 / 63.6 / 8.0
    Nakorn Rajsrima    54       28 / 51.9     2 / 3.7         9 / 16.7         6 / 11.1       4 / 66.7 / 7.4
    Nakorn Nayok      140       44 / 31.4    16 / 11.4       27 / 19.3        19 / 13.6      11 / 57.9 / 7.9
    Total             542      152 / 28.0    30 / 5.5       100 / 18.5        69 / 12.7      43 / 62.3 / 7.9

Every percentage in that table recomputes from the counts and its own denominator, which is the check that
the columns are now in the right places: 80/348 = 23.0, 28/54 = 51.9, 44/140 = 31.4, 152/542 = 28.0, and
28/44 = 63.6 with 28/348 = 8.0.

Usage:
    python scripts/extract_thailand_1969.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "thailand_1969_provinces.csv"

SOURCE = (
    "Kruatrachue M, Bhaibulaya M, Klongkamnaunkarn K, Harinasuta C. Haemoglobinopathies and malaria in "
    "Thailand. Bull Wld Hlth Org. 1969;40(3):459-463."
)
LINK = "https://iris.who.int/handle/10665/266683"
VERIFICATION = (
    "VERIFIED_WITH_CORRECTION: read from the 300 dpi page image of PMC2554649.pdf page 460 on 2026-12-01; "
    "the earlier OCR-based read of the same table assigned every measure one column to the left"
)
CAVEAT = (
    "The paper's summary gives thalassaemia at 3.2 to 10.6 per cent of the population against 18.5 in the "
    "table, and the table's heading is 'persons with' a haemoglobinopathy, so these are phenotype counts "
    "from a malaria-endemic survey and not carrier frequencies. The 58 discarded cases are described in the "
    "methods: 2 homozygous HbE, 12 beta-thalassaemia/HbE double heterozygotes, 1 suspected thalassaemia-HbH "
    "and 43 with decreased fragility and low plasma iron."
)

ROWS = [
    # province, examined, hbe n, hbe %, beta n, beta %, alpha n, alpha %, malaria n, malaria %, pf n, pf of malaria, pf of examined
    ("Rayong", 348, 80, 23.0, 12, 3.4, 64, 18.4, 44, 12.6, 28, 63.6, 8.0),
    ("Nakorn Rajsrima", 54, 28, 51.9, 2, 3.7, 9, 16.7, 6, 11.1, 4, 66.7, 7.4),
    ("Nakorn Nayok", 140, 44, 31.4, 16, 11.4, 27, 19.3, 19, 13.6, 11, 57.9, 7.9),
    ("Total", 542, 152, 28.0, 30, 5.5, 100, 18.5, 69, 12.7, 43, 62.3, 7.9),
]

COLUMNS = [
    "province", "persons_examined",
    "haemoglobin_e_n", "haemoglobin_e_pct",
    "beta_thalassaemia_n", "beta_thalassaemia_pct",
    "alpha_thalassaemia_n", "alpha_thalassaemia_pct",
    "malaria_positive_n", "malaria_positive_pct",
    "falciparum_n", "falciparum_pct_of_malaria_positive", "falciparum_pct_of_examined",
    "table", "page", "source", "link", "verification", "caveat",
]


def main() -> int:
    rows = []
    for (
        province, examined, hbe_n, hbe_pct, beta_n, beta_pct, alpha_n, alpha_pct,
        malaria_n, malaria_pct, pf_n, pf_of_malaria, pf_of_examined,
    ) in ROWS:
        rows.append({
            "province": province,
            "persons_examined": examined,
            "haemoglobin_e_n": hbe_n,
            "haemoglobin_e_pct": hbe_pct,
            "beta_thalassaemia_n": beta_n,
            "beta_thalassaemia_pct": beta_pct,
            "alpha_thalassaemia_n": alpha_n,
            "alpha_thalassaemia_pct": alpha_pct,
            "malaria_positive_n": malaria_n,
            "malaria_positive_pct": malaria_pct,
            "falciparum_n": pf_n,
            "falciparum_pct_of_malaria_positive": pf_of_malaria,
            "falciparum_pct_of_examined": pf_of_examined,
            "table": "Table 1",
            "page": "460",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "caveat": CAVEAT,
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("column check, every printed percentage recomputed from its own counts:")
    total_examined = 0
    for (province, examined, hbe_n, hbe_pct, beta_n, beta_pct, alpha_n, alpha_pct,
         malaria_n, malaria_pct, pf_n, pf_of_malaria, pf_of_examined) in ROWS:
        total_examined += examined if province != "Total" else 0
        checks = [
            ("HbE", hbe_n / examined * 100, hbe_pct),
            ("beta-thal", beta_n / examined * 100, beta_pct),
            ("alpha-thal", alpha_n / examined * 100, alpha_pct),
            ("malaria", malaria_n / examined * 100, malaria_pct),
            ("P.f. of positives", pf_n / malaria_n * 100, pf_of_malaria),
            ("P.f. of examined", pf_n / examined * 100, pf_of_examined),
        ]
        worst = max(abs(calc - printed) for _name, calc, printed in checks)
        print(f"  {province:<17} worst gap {worst:.2f} points")
    print(f"\n  provinces examined sum to {total_examined}, the printed Total is 542")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
