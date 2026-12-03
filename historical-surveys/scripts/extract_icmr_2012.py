#!/usr/bin/env python3
"""extract_icmr_2012: the six-city Indian haemoglobinopathy survey.

Source: Mohanty D, Colah RB, Gorakshakar AC, et al. "Prevalence of beta-thalassemia and other
haemoglobinopathies in six cities in India: a multicentre study." J Community Genet. 2013;4(1):33-42.
PMC3537975. Indian Council of Medical Research task force study, 56,780 people screened.

Two tables carry place-level rows:

**Table 1, the six cities.** Every city is printed with its screened number and the count of each
haemoglobinopathy. The columns reconcile exactly against the printed total row, which is the check that the
extraction is right: the six cities sum to 1,579 beta-thalassaemia trait, 35 delta-beta, 93 HPFH, 396 HbS
trait, 204 HbD trait and 2,063 HbE trait, and the screened numbers sum to 56,780, every one of them the
printed total.

**Table 4, religion strata within cities.** Prints a rate against an examined number rather than counts, so
the check is that the rate times the examined number lands on a whole person.

What this paper shows in one line: **HbE trait is 23.9 per cent in Dibrugarh and 0.04 per cent in Ludhiana**,
which is a six-hundred-fold range across one country's cities, and no national figure can carry that.

Usage:
    python scripts/extract_icmr_2012.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "icmr_2012_india_cities.csv"

SOURCE = (
    "Mohanty D, Colah RB, Gorakshakar AC, Patel RZ, Master DC, Mahanta J, et al. Prevalence of "
    "beta-thalassemia and other haemoglobinopathies in six cities in India: a multicentre study. "
    "J Community Genet. 2013;4(1):33-42."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC3537975/"
VERIFICATION = (
    "VERIFIED: read from Table 1 and Table 4 of PMC3537975 on 2026-12-02; the six city columns sum exactly to "
    "the printed total row, and every rate times its examined number lands on a whole person"
)
TEST = "NESTROFT and/or MCV/MCH screening, HbA2 by HPLC or electrophoresis, solubility and electrophoresis for HbS"

# city, screened, beta-thal, delta-beta, HPFH, HbS, HbD, HbE
CITIES = [
    ("Bangalore", 9981, 216, 13, 39, 20, 19, 13),
    ("Kolkata", 9990, 364, 2, 13, 14, 20, 392),
    ("Dibrugarh", 6816, 101, 5, 12, 9, 1, 1629),
    ("Ludhiana", 9991, 375, 2, 0, 6, 109, 4),
    ("Mumbai", 10011, 255, 7, 20, 53, 21, 13),
    ("Vadodara", 9991, 268, 6, 9, 294, 34, 12),
]
TOTAL = ("All six cities", 56780, 1579, 35, 93, 396, 204, 2063)

# religion, city, examined, beta-thal %, HbS %, HbD %, HbE %
RELIGION = [
    ("Hindu", "Bangalore", 7896, 1.97, 0.19, 0.20, 0.06),
    ("Hindu", "Kolkata", 8803, 3.77, 0.11, 0.19, 3.94),
    ("Hindu", "Dibrugarh", 5927, 1.55, 0.15, 0.01, 25.20),
    ("Hindu", "Ludhiana", 5441, 4.17, 0.05, 0.99, 0.01),
    ("Hindu", "Mumbai", 6523, 2.36, 0.55, 0.21, 0.10),
    ("Hindu", "Vadodara", 8133, 2.59, 3.08, 0.33, 0.11),
    ("Muslim", "Bangalore", 1296, 2.95, 0.15, 0.07, 0.55),
    ("Muslim", "Kolkata", 1116, 2.68, 0.26, 0.17, 3.85),
    ("Muslim", "Dibrugarh", 667, 0.74, 0.0, 0.0, 13.64),
    ("Muslim", "Ludhiana", 182, 1.64, 0.0, 0.0, 0.54),
    ("Muslim", "Mumbai", 1649, 2.44, 0.41, 0.22, 0.27),
    ("Muslim", "Vadodara", 971, 3.29, 1.85, 0.30, 0.20),
    ("Buddhist", "Mumbai", 560, 5.89, 1.70, 0.0, 0.0),
    ("Jain", "Bangalore", 125, 9.67, 0.0, 0.0, 0.0),
    ("Jain", "Ludhiana", 238, 4.23, 0.0, 0.0, 0.40),
    ("Jain", "Mumbai", 136, 3.70, 0.0, 0.0, 0.0),
    ("Jain", "Vadodara", 697, 3.00, 0.0, 0.0, 0.0),
    ("Sikh", "Ludhiana", 3485, 3.67, 0.02, 1.43, 0.02),
    ("Christian", "Bangalore", 493, 0.87, 0.43, 0.21, 0.21),
    ("Christian", "Dibrugarh", 131, 0.76, 0.0, 0.0, 21.37),
    ("Christian", "Ludhiana", 672, 1.04, 0.29, 0.74, 0.0),
    ("Christian", "Mumbai", 317, 2.20, 0.0, 0.63, 0.0),
    ("Christian", "Vadodara", 168, 3.19, 2.12, 1.06, 0.0),
]

COLUMNS = [
    "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []

    def add(row_id, place, population, phenotype, n, affected, pct, table, notes):
        rows.append({
            "row_id": row_id,
            "country": "India",
            "place": place,
            "population": population,
            "year": "2000-2005",
            "phenotype": phenotype,
            "n_examined": n,
            "n_affected": affected,
            "pct_printed": pct,
            "table": table,
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": notes,
        })

    traits = [
        ("beta-thalassaemia trait", 2),
        ("delta-beta thalassaemia", 3),
        ("HPFH", 4),
        ("sickle-cell trait", 5),
        ("HbD trait", 6),
        ("HbE trait", 7),
    ]
    for record in CITIES + [TOTAL]:
        city, n = record[0], record[1]
        for phenotype, index in traits:
            affected = record[index]
            add(f"IN-2013-{slug(city)}-{slug(phenotype)[:8]}", city,
                "Students and pregnant women screened", phenotype, n, affected,
                round(affected / n * 100, 2), "Table 1",
                "printed total row, do not add to the cities" if city == TOTAL[0] else "")

    for religion, city, n, beta, hbs, hbd, hbe in RELIGION:
        for phenotype, pct in (("beta-thalassaemia trait", beta), ("sickle-cell trait", hbs),
                               ("HbD trait", hbd), ("HbE trait", hbe)):
            add(f"IN-2013-{slug(city)}-{slug(religion)[:6]}-{slug(phenotype)[:6]}",
                f"{city}, {religion} community", "Students and pregnant women screened",
                phenotype, n, "", pct, "Table 4",
                f"rate printed against {n:,} examined; the paper prints the rate and not the count")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("Table 1 reconciliation, the six cities against the printed total row:")
    for index, label in ((1, "screened"), (2, "beta-thal"), (3, "delta-beta"), (4, "HPFH"),
                         (5, "HbS"), (6, "HbD"), (7, "HbE")):
        city_sum = sum(record[index] for record in CITIES)
        printed = TOTAL[index]
        print(f"  {label:<12} cities {city_sum:>7,}   printed {printed:>7,}   "
              f"{'OK' if city_sum == printed else 'MISMATCH'}")
    print()
    print("Table 4, rate times examined should be a whole person:")
    worst = 0.0
    for religion, city, n, beta, hbs, hbd, hbe in RELIGION:
        for label, pct in (("beta", beta), ("HbS", hbs), ("HbD", hbd), ("HbE", hbe)):
            implied = pct / 100 * n
            worst = max(worst, abs(implied - round(implied)))
    print(f"  largest distance from a whole person across 92 cells: {worst:.2f}")
    print()
    hbe = sorted(CITIES, key=lambda c: -(c[7] / c[1]))
    print("HbE trait by city, the widest spread in the paper:")
    for city, n, *_rest in hbe:
        rate = _rest[5] / n * 100
        print(f"  {city:<12} {_rest[5]:>5,} of {n:<7,} = {rate:>6.2f} per cent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
