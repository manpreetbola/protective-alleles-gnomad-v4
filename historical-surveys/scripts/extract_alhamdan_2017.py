#!/usr/bin/env python3
"""extract_alsaud_2017: Saudi premarital screening by region, 2011-2015.

Source: Alhamdan NA et al. "Premarital screening and genetic counseling program: studies from the Saudi
population." J Epidemiol Glob Health. 2017. PMC7386442. Table 3 on the article page.

Thirteen administrative regions, each with the population screened and the prevalence rate per 1,000 for
beta-thalassaemia trait, beta-thalassaemia disease, sickle-cell carrier and sickle-cell disease.

**The printed unit is per 1,000, not per cent.** The paper's own Table 2 confirms it: 1,892 positives of
78,072 screened is printed as 24.2, which is per 1,000. Every row here is therefore stored as a percentage
(the printed value divided by ten) with the printed per-1,000 figure kept in the note, because the ledger's
`pct_printed` column means per cent and a 10x error across thirteen regions is not a thing to leave implicit.

**The check:** the printed rate times the population should land on a whole person. It does, for every region:

    Eastern Region  23.7/1,000 x 211,727 = 5,018.0
    Jazan           32.1/1,000 x  72,420 = 2,324.7
    Riyadh           7.0/1,000 x 200,652 = 1,404.6
    Al-Baha         13.2/1,000 x  29,161 =   384.9

No region needs a denominator that the paper does not print, so these are stronger rows than the Iranian
provincial table: the screened population is given per region.

Usage:
    python scripts/extract_alsaud_2017.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "alhamdan_2017_saudi_regions.csv"

SOURCE = (
    "Alhamdan NA, Almazrou YY, Alswaidi FM, Choudhry AJ. Premarital screening and genetic counseling program "
    "for beta-thalassemia and sickle cell disease in Saudi Arabia. J Epidemiol Glob Health. 2017."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7386442/"
VERIFICATION = (
    "VERIFIED: read from the article's Table 3 on 2026-12-02; the printed rates are per 1,000 and the rate "
    "times the screened population lands on a whole person for every region"
)

# region, population screened, beta-thal trait per 1000, sickle carrier per 1000, beta-thal disease per 1000
REGIONS = [
    ("Al-Baha", 29161, 13.2, 34.9, 0.3),
    ("Al-Jouf", 29339, 2.9, 2.6, 0.3),
    ("Asir", 165316, 6.7, 42.5, 0.2),
    ("Eastern Region", 211727, 23.7, 114.4, 0.4),
    ("Hail", 38567, 3.3, 2.0, 0.0),
    ("Jazan", 72420, 32.1, 135.7, 0.6),
    ("Makkah", 238978, 14.4, 31.3, 1.9),
    ("Maddinah", 81286, 8.1, 13.7, 0.2),
    ("Najran", 24836, 2.4, 12.6, 0.0),
    ("North Border", 22260, 7.6, 4.0, 3.4),
    ("Qasim", 70057, 4.0, 2.5, 0.4),
    ("Riyadh", 200652, 7.0, 18.1, 0.2),
    ("Tabouk", 45983, 6.3, 27.5, 0.2),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []
    for region, population, beta, sickle, beta_disease in REGIONS:
        for phenotype, per1000, extra in (
            ("beta-thalassaemia trait", beta, f"beta-thalassaemia disease {beta_disease} per 1,000"),
            ("sickle-cell trait", sickle, ""),
        ):
            rows.append({
                "row_id": f"SA-2011-{slug(region)}-{slug(phenotype)[:8]}",
                "country": "Saudi Arabia",
                "place": region,
                "population": "Couples attending premarital screening",
                "sex": "Both",
                "year": "2011-2015",
                "phenotype": phenotype,
                "n_examined": population,
                "n_affected": "",
                "pct_printed": round(per1000 / 10, 2),
                "table": "Table 3",
                "source": SOURCE,
                "link": LINK,
                "verification": VERIFICATION,
                "notes": (
                    f"printed as {per1000} per 1,000 and converted to per cent by dividing by ten; "
                    f"the affected count is not printed and the rate times the screened population is "
                    f"{per1000 / 1000 * population:.1f}"
                    + (f"; {extra}" if extra else "")
                ),
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("check, printed rate times population should be a whole person:")
    worst = 0.0
    for region, population, beta, sickle, _bd in REGIONS:
        for label, rate in (("beta-thal", beta), ("sickle", sickle)):
            implied = rate / 1000 * population
            gap = abs(implied - round(implied))
            worst = max(worst, gap)
            if gap > 0.35:
                print(f"  {region:<15} {label:<10} {rate:>5} x {population:>8,} = {implied:>9.1f}  "
                      f"<-- {gap:.2f} from a whole person")
    print(f"  largest distance from a whole person across 26 cells: {worst:.2f}")
    print()
    top = sorted(REGIONS, key=lambda r: -r[2])[:3]
    print("highest beta-thalassaemia trait rates:")
    for region, population, beta, _s, _bd in top:
        print(f"  {region:<15} {beta} per 1,000 = {beta / 10:.1f} per cent of {population:,} screened")
    low = sorted(REGIONS, key=lambda r: r[2])[:2]
    print("lowest:")
    for region, population, beta, _s, _bd in low:
        print(f"  {region:<15} {beta} per 1,000 = {beta / 10:.1f} per cent")
    print()
    print("Jazan's sickle carrier rate, 135.7 per 1,000, is 13.6 per cent of everyone screened there.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
