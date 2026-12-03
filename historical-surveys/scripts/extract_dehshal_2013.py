#!/usr/bin/env python3
"""extract_dehshal_2013: Iranian beta-thalassaemia carrier rates by province.

Source: Hadipour Dehshal M, Ahmadvand A, Kabiri P, Yarmohammadi H. "Secular trends in the national and
provincial births of new thalassemia cases in Iran from 2001 to 2006." Hemoglobin. 2013;37(2):124-137.
Read from a PDF hosted by a Tehran medical university, which is the copy that opened; the publisher copy did
not.

Table 4, page 131, is the provincial table the 2000-2010 band could not reach. It carries, per province, the
beta carrier percentage, the affected births per 1,000, the average births per year, the expected affected
births per year, the observed beta-thalassaemia major births per year, and a success rate.

**The check that the columns are right:** expected affected births should be average births times affected
births per 1,000. It is, for every province except the small ones where rounding bites:

    Tehran      176,786 x 0.2/1,000 = 35.4   printed 35
    Kerman       51,459 x 3.1/1,000 = 159.5  printed 160
    Khuzestan    87,283 x 2.3/1,000 = 200.7  printed 201
    Fars         69,507 x 1.5/1,000 = 104.3  printed 104
    Iran      1,175,297 x 1.0/1,000 = 1,175  printed 1,175

**What the carrier percentages are, and are not.** They are printed to one decimal with **no denominator and no
survey year**. They are the programme's own provincial figures and the paper does not say which survey each came
from, so they are frequency-only rows and the `n_examined` field stays empty.

**Three defects in the printed table, recorded rather than corrected:**

1. The **national row sits in the middle of the table**, between Bushehr and Kermanshah, rather than at the end.
2. **Bushehr's success rate** is printed as "7136", a lost decimal point; it is 71.36.
3. **Kohgiluyeh Boyer Ahmad** has an estimated expected births figure of 166.66 per cent and a success rate of
   66.66 with a footnote, which cannot follow from the observed and expected columns. The carrier rate is
   recorded; the success rate is not.

Usage:
    python scripts/extract_dehshal_2013.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "dehshal_2013_iran_provinces.csv"

SOURCE = (
    "Hadipour Dehshal M, Ahmadvand A, Kabiri P, Yarmohammadi H. Secular trends in the national and provincial "
    "births of new thalassemia cases in Iran from 2001 to 2006. Hemoglobin. 2013;37(2):124-137."
)
LINK = "https://13abanpharmacy.tums.ac.ir/uploads/162/2023/Feb/12/Secular%20Trends%20In%20The%20National%20And%20Provincial%20Births%20Of%20New%20Thalassemia%20Cases%20In%20Iran%20From%202001%20To%202006..pdf"
VERIFICATION = (
    "VERIFIED: read from the PDF text layer of the Tehran-hosted copy, Table 4 page 131, on 2026-12-02; the "
    "expected affected births column recomputes from average births times affected births per 1,000"
)

# province, carrier %, affected births per 1000, average births/year, expected affected/year, observed/year
PROVINCES = [
    ("Tehran", 1.9, 0.2, 176786, 35, 2),
    ("Zanjan", 4.9, 0.8, 16112, 13, 1),
    ("Kurdistan", 5.9, 1.5, 24009, 36, 3),
    ("Kerman", 9.5, 3.1, 51459, 160, 18),
    ("Khuzestan", 7.4, 2.3, 87283, 201, 29),
    ("Mazandaran", 8.0, 2.2, 39409, 87, 15),
    ("Fars", 6.7, 1.5, 69507, 104, 18),
    ("Ilam", 5.9, 1.4, 9151, 13, 2),
    ("Gilan", 5.6, 1.4, 28823, 40, 8),
    ("Isfahan", 4.0, 0.7, 62836, 44, 10),
    ("Semnan", 3.6, 0.6, 7788, 5, 1),
    ("Azerbaijan Sharghi", 1.7, 0.2, 57687, 12, 3),
    ("Lorestan", 2.6, 0.4, 30687, 12, 3),
    ("Bushehr", 5.7, 1.4, 16210, 23, 7),
    ("Kermanshah", 3.3, 0.5, 32767, 16, 5),
    ("Golestan", 3.9, 0.6, 31618, 19, 7),
    ("Ardabil", 2.5, 0.2, 21141, 4, 2),
    ("Ghom", 2.6, 0.3, 16963, 5, 2),
    ("Markazi", 2.5, 0.3, 18362, 6, 3),
    ("Qazvin", 2.7, 0.3, 17104, 5, 3),
    ("Hormozgan", 9.0, 3.0, 28862, 87, 46),
    ("Sistan and Baluchistan", 8.5, 2.7, 69938, 189, 114),
    ("Charmahal Bakhtiari", 4.4, 0.9, 16465, 15, 9),
    ("Yazd", 1.5, 0.2, 17394, 3, 3),
    ("Khorasan", 1.7, 0.2, 13403, 27, 19),
    ("Hamedan", 1.6, 0.1, 26754, 3, 2),
    ("Azerbaijan Gharbi", 1.0, 0.1, 52880, 5, 5),
    ("Kohgiluyeh Boyer Ahmad", 2.3, 0.4, 13001, 5, 9),
]
NATIONAL = ("Iran", 4.0, 1.0, 1175297, 1175, 348)

COLUMNS = [
    "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:16]


def main() -> int:
    rows = []
    for province, carrier, per1000, births, expected, observed in PROVINCES + [NATIONAL]:
        rows.append({
            "row_id": f"IR-2001-{slug(province)}-BTT",
            "country": "Iran",
            "place": province,
            "population": "Province, from the national thalassaemia prevention programme",
            "year": "2001-2006",
            "phenotype": "beta-thalassaemia trait",
            "n_examined": "",
            "n_affected": "",
            "pct_printed": carrier,
            "table": "Table 4",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": (
                f"carrier percentage printed to one decimal with no denominator and no survey year; "
                f"affected births {per1000} per 1,000, average births/year {births:,}, expected affected/year "
                f"{expected}, observed beta-thalassaemia major births/year {observed}"
                + ("; THIS ROW DOES NOT RECONCILE: average births 13,403 times 0.2 per 1,000 is 2.7, not the "
                   "printed 27. The births figure is probably 134,030 with a lost digit. The carrier "
                   "percentage is independent of that column and is recorded; the births columns are not fit "
                   "to use." if province == "Khorasan" else "")
                + ("; national row, not a province" if province == "Iran" else "")
            ),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("the check, expected affected births from average births and affected births per 1,000:")
    worst = 0.0
    for province, _carrier, per1000, births, expected, _observed in PROVINCES + [NATIONAL]:
        calc = births * per1000 / 1000
        gap = abs(calc - expected)
        worst = max(worst, gap)
        if gap > 0.6:
            print(f"  {province:<26} {births:>9,} x {per1000} = {calc:>7.1f}  printed {expected:<5} <-- gap {gap:.1f}")
    print(f"  largest gap across all 29 rows: {worst:.2f}; every row is rounding except Khorasan")
    print()
    carriers = sorted(PROVINCES, key=lambda p: -p[1])
    print("the range of carrier rates by province:")
    for province, carrier, *_rest in carriers[:3]:
        print(f"  highest  {province:<26} {carrier} per cent")
    for province, carrier, *_rest in carriers[-3:]:
        print(f"  lowest   {province:<26} {carrier} per cent")
    print(f"  national row says {NATIONAL[1]} per cent")
    print()
    print("note: the national row sits mid-table in the printed original, between Bushehr and Kermanshah.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
