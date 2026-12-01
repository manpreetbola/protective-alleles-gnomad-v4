#!/usr/bin/env python3
"""extract_tzoneva_1980: Tables 1 and 2 of Tzoneva et al. 1980, read from the page image.

Source: M. Tzoneva, D. I. Bulanov, E. Moutafova, L. Lalchev, M. Toncheva and M. Tzonev, "Frequency of
glucose-6-phosphate dehydrogenase deficiency in relation to altitude: a malaria hypothesis", Bulletin of the
World Health Organization 1980;58(4):659-662. WHO IRIS handle 10665/262019, PDF PMC2395929.

Read from the 300 dpi page image of page 660, which carries both tables. The text layer of this PDF happens
to be clean and it agrees with the image cell for cell; the image was still the authority, per the campaign
rule.

Table 1 is G6PD deficiency by altitude band in five Bulgarian areas: 9,962 individuals tested, 344 deficient.
Table 2 is the same bands among the 1,496 people tested for both G6PD and the beta-thalassaemia trait, giving
both G6PD deficiency and the number who carry the trait as well.

**What this paper does not give:** a beta-thalassaemia carrier frequency. The 6 in Table 2 are double
carriers, not the total number of thalassaemia carriers in the sample, and the paper does not print that
total. Only the G6PD figures are population frequencies.

Usage:
    python scripts/extract_tzoneva_1980.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "tzoneva_1980_bulgaria.csv"

SOURCE = (
    "Tzoneva M, Bulanov DI, Moutafova E, Lalchev L, Toncheva M, Tzonev M. Frequency of "
    "glucose-6-phosphate dehydrogenase deficiency in relation to altitude: a malaria hypothesis. "
    "Bull Wld Hlth Org. 1980;58(4):659-662."
)
LINK = "https://iris.who.int/handle/10665/262019"
VERIFICATION = (
    "VERIFIED: read from the 300 dpi page image of PMC2395929.pdf page 660 on 2026-12-01, and cross-checked "
    "cell for cell against the PDF text layer, which agreed"
)
PLACE = "Bulgaria, altitude band {band} (Plovdiv, Blagoevgrad, Smolyan, Vratsa, Vidin)"
POPULATION = "Individuals aged mainly 18 and over, sampled by altitude band"

# Table 1: band, deficient, tested, printed percentage
TABLE_ONE = [
    ("I: 0-199 m", 205, 5739, 3.57),
    ("II: 200-999 m", 136, 3944, 3.45),
    ("III: 1000+ m", 3, 279, 1.08),
    ("Total", 344, 9962, 3.45),
]

# Table 2: band, tested for both traits, G6PD deficient n, %, double carriers n, %,
# and the printed percentage of G6PD-deficient people who also carry the trait
TABLE_TWO = [
    ("I: 0-199 m", 886, 38, 4.29, 1, 0.11, 2.63),
    ("II: 200-999 m", 532, 15, 2.82, 5, 0.94, 33.33),
    ("III: 1000+ m", 78, 1, 1.28, 0, 0.0, 0.0),
    ("Total", 1496, 54, 3.61, 6, 0.40, 11.11),
]

COLUMNS = [
    "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "page", "source", "link", "verification", "notes",
]


def slug(band: str) -> str:
    return band.split(":")[0].strip().replace(" ", "").upper()


def main() -> int:
    rows = []
    for band, deficient, tested, pct in TABLE_ONE:
        rows.append({
            "row_id": f"BG-1980-{slug(band)}-G6PD",
            "country": "Bulgaria",
            "place": PLACE.format(band=band),
            "population": POPULATION,
            "year": "1980",
            "phenotype": "G6PD deficiency",
            "n_examined": tested,
            "n_affected": deficient,
            "pct_printed": pct,
            "table": "Table 1",
            "page": "660",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": "printed total row, do not add to the bands" if band == "Total" else "",
        })
    for band, tested, gd_n, gd_pct, double_n, double_pct, share in TABLE_TWO:
        rows.append({
            "row_id": f"BG-1980-{slug(band)}-G6PDBTH",
            "country": "Bulgaria",
            "place": PLACE.format(band=band),
            "population": "Individuals tested for both G6PD deficiency and the beta-thalassaemia trait",
            "year": "1980",
            "phenotype": "G6PD deficiency",
            "n_examined": tested,
            "n_affected": gd_n,
            "pct_printed": gd_pct,
            "table": "Table 2",
            "page": "660",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": "printed total row, do not add to the bands" if band == "Total" else "",
        })
        rows.append({
            "row_id": f"BG-1980-{slug(band)}-DOUBLE",
            "country": "Bulgaria",
            "place": PLACE.format(band=band),
            "population": "Individuals tested for both G6PD deficiency and the beta-thalassaemia trait",
            "year": "1980",
            "phenotype": "G6PD deficiency with beta-thalassaemia trait",
            "n_examined": tested,
            "n_affected": double_n,
            "pct_printed": double_pct,
            "table": "Table 2",
            "page": "660",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": (
                f"double carriers only, {share} per cent of the G6PD-deficient in this band; "
                "the total number of thalassaemia carriers in the sample is not printed, so this is not a "
                "carrier frequency"
            ),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("table 1 check, percentage from counts and bands summing to the printed total:")
    band_sum = 0
    deficient_sum = 0
    for band, deficient, tested, pct in TABLE_ONE[:3]:
        band_sum += tested
        deficient_sum += deficient
        print(f"  {band:<15} {deficient:>4}/{tested:<5} = {deficient / tested * 100:>5.2f}  printed {pct}")
    print(f"  bands sum to {band_sum} tested and {deficient_sum} deficient; the printed Total is "
          f"{TABLE_ONE[3][2]} and {TABLE_ONE[3][1]}")
    print()
    print("table 2 check:")
    for band, tested, gd_n, gd_pct, double_n, double_pct, share in TABLE_TWO[:3]:
        print(f"  {band:<15} G6PD {gd_n:>3}/{tested:<5} = {gd_n / tested * 100:>5.2f} printed {gd_pct}   "
              f"double {double_n}/{tested} = {double_n / tested * 100:.2f} printed {double_pct}   "
              f"share of deficient {share}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
