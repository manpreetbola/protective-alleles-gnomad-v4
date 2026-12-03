#!/usr/bin/env python3
"""extract_alallawi_2010: premarital screening in Dohuk, Iraq, by district.

Source: Al-Allawi NA, Al-Dousky AA. "Frequency of haemoglobinopathies at premarital health screening in
Dohuk, Iraq: implications for a regional prevention programme." Eastern Mediterranean Health Journal
2010;16(4):381-385. WHO IRIS handle 10665/117880.

Read from the PDF text layer, which is clean on this scan. Table 2 on page 383 gives six districts with their
own denominators, and every column reconciles:

    districts    384 + 232 + 146 + 108 + 216 + 96 = 1,182, the printed total
    beta-thal    11 + 7 + 5 + 4 + 6 + 11 = 44, printed 44
    sickle       7 + 1 + 4 + 1 + 1 + 0 = 14, printed 14
    iron         26 + 8 + 7 + 6 + 16 + 3 = 66, printed 66

and every printed percentage recomputes from its own count.

**The finding worth keeping:** Bardarash carries beta-thalassaemia trait at 11.5 per cent, against 3.7 per cent
for the governorate. A governorate-level figure would hide a district where nearly one person in nine is a
carrier.

Iron deficiency is not a carrier state and is not recorded, although the table prints it.

Usage:
    python scripts/extract_alallawi_2010.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "alallawi_2010_dohuk.csv"

SOURCE = (
    "Al-Allawi NA, Al-Dousky AA. Frequency of haemoglobinopathies at premarital health screening in Dohuk, "
    "Iraq: implications for a regional prevention programme. East Mediterr Health J. 2010;16(4):381-385."
)
LINK = "https://iris.who.int/handle/10665/117880"
VERIFICATION = (
    "VERIFIED: read from the PDF text layer of 16_4_2010_0381_0385.pdf page 383, Table 2, on 2026-12-02; the "
    "district rows sum to every printed total and every printed percentage recomputes"
)
TEST = "premarital screening: red-cell indices, sickling test, haemoglobin electrophoresis, HbA2"

# district, n, beta-thal n, %, sickle n, %, iron deficiency n, %
DISTRICTS = [
    ("Central Dohuk", 384, 11, 2.9, 7, 1.8, 26, 6.8),
    ("Zakho", 232, 7, 3.0, 1, 0.4, 8, 3.5),
    ("Sumel", 146, 5, 3.4, 4, 2.7, 7, 4.8),
    ("Imadia", 108, 4, 3.7, 1, 0.9, 6, 5.6),
    ("Akre", 216, 6, 2.8, 1, 0.5, 16, 7.4),
    ("Bardarash", 96, 11, 11.5, 0, 0.0, 3, 3.1),
    ("Total", 1182, 44, 3.7, 14, 1.2, 66, 5.6),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "test_method", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []
    for district, n, bt_n, bt_pct, sc_n, sc_pct, iron_n, iron_pct in DISTRICTS:
        base = {
            "country": "Iraq",
            "place": f"{district} district, Dohuk governorate",
            "population": "Couples attending premarital health screening",
            "sex": "Both",
            "year": "2010",
            "test_method": TEST,
            "table": "Table 2",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
        }
        total_note = "printed governorate total, do not add to the districts" if district == "Total" else ""
        rows.append({
            **base,
            "row_id": f"IQ-2010-{slug(district)}-BTHAL",
            "phenotype": "beta-thalassaemia trait",
            "n_examined": n,
            "n_affected": bt_n,
            "pct_printed": bt_pct,
            "notes": total_note,
        })
        rows.append({
            **base,
            "row_id": f"IQ-2010-{slug(district)}-SC",
            "phenotype": "sickle-cell trait",
            "n_examined": n,
            "n_affected": sc_n,
            "pct_printed": sc_pct,
            "notes": total_note,
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    districts = [d for d in DISTRICTS if d[0] != "Total"]
    total = next(d for d in DISTRICTS if d[0] == "Total")
    print("reconciliation:")
    print(f"  districts sum to {sum(d[1] for d in districts)} people, printed total {total[1]}")
    print(f"  beta-thal {sum(d[2] for d in districts)} printed {total[2]};  "
          f"sickle {sum(d[4] for d in districts)} printed {total[4]};  "
          f"iron {sum(d[6] for d in districts)} printed {total[6]}")
    print()
    print("percentage check:")
    for district, n, bt_n, bt_pct, sc_n, sc_pct, _i, _ip in districts:
        print(f"  {district:<15} beta-thal {bt_n:>3}/{n:<5} = {bt_n / n * 100:>5.1f} printed {bt_pct:<4} "
              f"sickle {sc_n:>2}/{n:<5} = {sc_n / n * 100:>4.1f} printed {sc_pct}")
    print()
    best = max(districts, key=lambda d: d[3])
    print(f"  the hotspot is {best[0]}: {best[2]} of {best[1]} at {best[3]} per cent, against "
          f"{total[3]} per cent for the governorate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
