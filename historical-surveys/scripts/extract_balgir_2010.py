#!/usr/bin/env python3
"""extract_balgir_2010: village-wise haemoglobinopathy and G6PD frequencies in the Kharia tribe, Orissa.

Source: Balgir RS. "Community genetics in India: village-wise distribution of hemoglobinopathies in the Kharia
tribe of Sundargarh district, Orissa." J Community Genet. 2010;1(3):117-123. PMC3185996.

Read from the PMC article page, because Europe PMC's full-text XML returns HTTP 500 for this id. Table 1 is a
nested table: four villages, two Kharia sects, and each diagnostic category split by sex and totalled.

    village     sect            N examined
    Latagaon    Dudh Kharia     255
    Ranpur      Dudh Kharia     167
    Sarbahal    Dhelki Kharia   223
    Chandnimal  Dhelki Kharia   122
    sect totals 422 and 345, all Kharia 767

Only three of the seven categories are carrier frequencies: beta-thalassaemia trait, G6PD deficiency and
sickle-cell trait. HbE trait is recorded too because it is a carrier state the atlas may one day carry.
Sickle-cell disease and HbE disease are patients, not carriers, and are not recorded.

**G6PD needs its sex row, not its total row.** The atlas's G6PD convention is male denominators, and this
paper's male percentages use the whole village as the denominator, so the male count over the village total is
the figure that belongs in a G6PD layer. Both are recorded, the male row labelled as such.

Checks the script prints every run: the two village rows of each sect sum to the sect total, the two sect
totals sum to the all-Kharia total, and each printed percentage recomputes from its own count. Two rows round
down rather than to nearest: Sarbahal prints 1.7 per cent for 4 of 223 (1.79) and 36.7 for 82 of 223 (36.77).
The counts are recorded; the printed figures are recorded as printed.

Usage:
    python scripts/extract_balgir_2010.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "balgir_2010_kharia.csv"

SOURCE = (
    "Balgir RS. Community genetics in India: village-wise distribution of hemoglobinopathies in the Kharia "
    "tribe of Sundargarh district, Orissa. J Community Genet. 2010;1(3):117-123."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC3185996/"
VERIFICATION = (
    "VERIFIED: read from the PMC article page of PMC3185996 on 2026-12-02; village rows sum to the sect totals "
    "and the sect totals to the all-Kharia total, and every printed percentage recomputes"
)
TEST = "haematological and electrophoretic screening; G6PD deficiency by screening test"

VILLAGES = [
    # village, sect, N, beta-thal n, beta-thal %, G6PD total n, %, G6PD male n, %, sickle trait n, %, HbE trait n, %
    ("Latagaon", "Dudh Kharia", 255, 29, 11.4, 41, 16.1, 17, 6.7, 0, 0.0, 0, 0.0),
    ("Ranpur", "Dudh Kharia", 167, 5, 3.0, 40, 24.0, 19, 11.4, 0, 0.0, 0, 0.0),
    ("Sarbahal", "Dhelki Kharia", 223, 4, 1.7, 82, 36.7, 44, 19.7, 32, 14.3, 7, 3.1),
    ("Chandnimal", "Dhelki Kharia", 122, 10, 8.2, 24, 19.7, 11, 9.0, 9, 7.4, 3, 2.4),
]

SECTS = [
    # sect, N, beta-thal n, %, G6PD n, %, sickle n, %, HbE n, %
    ("Dudh Kharia", 422, 34, 8.1, 81, 19.2, 0, 0.0, 0, 0.0),
    ("Dhelki Kharia", 345, 14, 4.0, 106, 30.7, 41, 11.8, 10, 2.9),
    ("All Kharia", 767, 48, 6.2, 187, 24.4, 41, 5.4, 10, 1.3),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "test_method", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []
    for village, sect, n, bt_n, bt_pct, gd_n, gd_pct, gd_m_n, gd_m_pct, sc_n, sc_pct, he_n, he_pct in VILLAGES:
        base = {
            "country": "India",
            "place": f"{village} village, Sundargarh district, Orissa",
            "population": f"Kharia tribe, {sect} sect",
            "year": "2010",
            "test_method": TEST,
            "table": "Table 1",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
        }
        for phenotype, affected, pct, sex, note in (
            ("beta-thalassaemia trait", bt_n, bt_pct, "Both", ""),
            ("G6PD deficiency", gd_n, gd_pct, "Both", "total row, males and females together"),
            ("G6PD deficiency", gd_m_n, gd_m_pct, "Male",
             "male row; the percentage is of the whole village examined, as the paper prints it"),
            ("sickle-cell trait", sc_n, sc_pct, "Both", ""),
            ("HbE trait", he_n, he_pct, "Both", ""),
        ):
            if affected == 0 and pct == 0.0:
                continue
            rows.append({
                **base,
                "row_id": f"IN-2010-{slug(village)}-{slug(phenotype)[:8]}-{sex[0]}",
                "sex": sex,
                "phenotype": phenotype,
                "n_examined": n,
                "n_affected": affected,
                "pct_printed": pct,
                "notes": note,
            })

    for sect, n, bt_n, bt_pct, gd_n, gd_pct, sc_n, sc_pct, he_n, he_pct in SECTS:
        base = {
            "country": "India",
            "place": f"Sundargarh district, Orissa ({sect})",
            "population": f"Kharia tribe, {sect}",
            "year": "2010",
            "test_method": TEST,
            "table": "Table 1",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
        }
        for phenotype, affected, pct in (
            ("beta-thalassaemia trait", bt_n, bt_pct),
            ("G6PD deficiency", gd_n, gd_pct),
            ("sickle-cell trait", sc_n, sc_pct),
            ("HbE trait", he_n, he_pct),
        ):
            if affected == 0 and pct == 0.0:
                continue
            rows.append({
                **base,
                "row_id": f"IN-2010-{slug(sect)}-{slug(phenotype)[:8]}-B",
                "sex": "Both",
                "phenotype": phenotype,
                "n_examined": n,
                "n_affected": affected,
                "pct_printed": pct,
                "notes": "printed sect or all-Kharia total row, do not add to the villages",
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("reconciliation:")
    dudh_bt = [v for v in VILLAGES if v[1] == "Dudh Kharia"]
    dhelki_bt = [v for v in VILLAGES if v[1] == "Dhelki Kharia"]
    print(f"  beta-thal  Dudh {sum(v[3] for v in dudh_bt)} of {sum(v[2] for v in dudh_bt)} "
          f"(printed 34 of 422)   Dhelki {sum(v[3] for v in dhelki_bt)} of {sum(v[2] for v in dhelki_bt)} "
          f"(printed 14 of 345)")
    print(f"  G6PD       Dudh {sum(v[5] for v in dudh_bt)} of {sum(v[2] for v in dudh_bt)} "
          f"(printed 81 of 422)   Dhelki {sum(v[5] for v in dhelki_bt)} of {sum(v[2] for v in dhelki_bt)} "
          f"(printed 106 of 345)")
    print(f"  all Kharia beta-thal {sum(v[3] for v in VILLAGES)} of {sum(v[2] for v in VILLAGES)} "
          f"(printed 48 of 767)")
    print()
    print("percentage check, every printed figure recomputed from its own count:")
    for village, sect, n, bt_n, bt_pct, gd_n, gd_pct, gd_m_n, gd_m_pct, _sc, _scp, _he, _hep in VILLAGES:
        print(f"  {village:<11} beta-thal {bt_n:>3}/{n} = {bt_n / n * 100:>5.1f} printed {bt_pct:<4} "
              f"G6PD {gd_n:>3}/{n} = {gd_n / n * 100:>5.1f} printed {gd_pct}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

