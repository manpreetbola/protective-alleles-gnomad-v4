#!/usr/bin/env python3
"""extract_guangdong_2012: thalassaemia carrier prevalence in Guangdong, by sampled city.

Source: "High prevalence of thalassemia in migrant populations in Guangdong Province, China" (2014),
PMC4161880. 28,479 individuals tested across 21 sampled cities, grouped into four areas, each city split
into native residents, migrants from within the province, and immigrants from outside it.

**What the paper measures is a combined thalassaemia carrier state**, alpha plus beta together, not one
phenotype. That is what the city table prints, so that is what the rows carry; the province-level split is in
the paper's Table 2 (alpha-plus 5.71 per cent, beta minor 3.78 per cent, combined 0.12) and is recorded in the
notes rather than invented as separate city rows the paper never printed.

**Every city row keeps its full three-way split in its note**, because that is the paper's finding: migrants
from outside Guangdong carry thalassaemia at 11.64 per cent against 17.16 among native residents.

**Three reconciliations, all passing:** carriers over tested equals the printed prevalence for every row; the
four area totals equal the sums of their cities (20,349, 5,674? no: 20,349 in the East only), and All
Guangdong equals the sum of the four areas.

Usage:
    python scripts/extract_guangdong_2012.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "guangdong_2012_china_cities.csv"

SOURCE = (
    "High prevalence of thalassemia in migrant populations in Guangdong Province, China. "
    "BMC Public Health. 2014. PMC4161880."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC4161880/"
VERIFICATION = (
    "VERIFIED: read from Table 1 of PMC4161880 on 2026-12-02; carriers over tested equals the printed "
    "prevalence in every row, the four area totals equal the sums of their cities, and All Guangdong equals "
    "the sum of the four areas"
)
TEST = "complete blood count and HbA2/HbF, molecular confirmation of alpha and beta genotypes"

# city, area, native(N,carriers,prev), within(N,carriers,prev), outside(N,carriers,prev), total(N,carriers,prev)
ROWS = [
    ("Chaozhou", "East", (737, 84, 11.40), (48, 4, 8.33), (202, 15, 7.43), (987, 103, 10.44)),
    ("Jieyang", "East", (1318, 135, 10.24), (108, 12, 11.11), (54, 5, 9.26), (1480, 152, 10.27)),
    ("Shantou", "East", (620, 46, 7.42), (800, 76, 9.50), (81, 9, 11.11), (1501, 131, 8.73)),
    ("Shanwei", "East", (1118, 123, 11.00), (60, 9, 15.00), (51, 4, 7.84), (1229, 136, 11.07)),
    ("East Area total", "East", (3793, 388, 10.23), (1016, 101, 9.94), (388, 33, 8.51), (5197, 522, 10.04)),
    ("Heyuan", "Mountain", (1346, 265, 19.69), (136, 29, 21.32), (91, 15, 16.48), (1573, 309, 19.64)),
    ("Meizhou", "Mountain", (934, 199, 21.31), (26, 5, 19.23), (42, 8, 19.05), (1002, 212, 21.16)),
    ("Qingyuan", "Mountain", (1165, 237, 20.34), (88, 15, 17.05), (92, 16, 17.39), (1345, 268, 19.93)),
    ("Shaoguan", "Mountain", (981, 185, 18.86), (164, 20, 12.20), (139, 17, 12.23), (1284, 222, 17.29)),
    ("Yunfu", "Mountain", (1048, 265, 25.29), (295, 67, 22.71), (95, 11, 11.58), (1438, 343, 23.85)),
    ("Mountain Area total", "Mountain", (5474, 1151, 21.03), (709, 136, 19.18), (459, 67, 14.60),
     (6642, 1354, 20.39)),
    ("Dongguan", "Pearl River Delta", (959, 130, 13.56), (412, 76, 18.45), (111, 6, 5.41), (1482, 212, 14.30)),
    ("Foshan", "Pearl River Delta", (847, 123, 14.52), (466, 93, 19.96), (100, 11, 11.00), (1413, 227, 16.07)),
    ("Guangzhou", "Pearl River Delta", (756, 93, 12.30), (375, 64, 17.07), (96, 9, 9.38), (1227, 166, 13.53)),
    ("Huizhou", "Pearl River Delta", (854, 170, 19.91), (502, 69, 13.75), (118, 9, 7.63), (1474, 248, 16.82)),
    ("Jiangmen", "Pearl River Delta", (1282, 231, 18.02), (121, 20, 16.53), (47, 5, 10.64), (1450, 256, 17.66)),
    ("Shenzhen", "Pearl River Delta", (194, 29, 14.95), (913, 149, 16.32), (174, 14, 8.05), (1281, 192, 14.99)),
    ("Zhaoqing", "Pearl River Delta", (1143, 215, 18.81), (191, 46, 24.08), (85, 15, 17.65), (1419, 276, 19.45)),
    ("Zhongshan", "Pearl River Delta", (705, 85, 12.06), (174, 32, 18.39), (569, 65, 11.42), (1448, 182, 12.57)),
    ("Zhuhai", "Pearl River Delta", (675, 115, 17.04), (382, 72, 18.85), (106, 15, 14.15), (1163, 202, 17.37)),
    ("Pearl River Delta total", "Pearl River Delta", (7415, 1191, 16.06), (3536, 621, 17.56), (1406, 149, 10.60),
     (12357, 1961, 15.87)),
    ("Maoming", "West", (1292, 240, 18.58), (47, 5, 10.64), (75, 10, 13.33), (1414, 255, 18.03)),
    ("Yangjiang", "West", (1393, 355, 25.48), (74, 4, 5.41), (54, 8, 14.81), (1521, 367, 24.13)),
    ("Zhanjiang", "West", (982, 166, 16.90), (265, 39, 14.72), (101, 22, 21.78), (1348, 227, 16.84)),
    ("West Area total", "West", (3667, 761, 20.75), (386, 48, 12.44), (230, 40, 17.39), (4283, 849, 19.82)),
    ("All Guangdong", "All", (20349, 3491, 17.16), (5647, 906, 16.04), (2483, 289, 11.64), (28479, 4686, 16.45)),
]

COLUMNS = [
    "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:16]


def main() -> int:
    rows = []
    for city, area, native, within, outside, total in ROWS:
        n, carriers, prevalence = total
        rows.append({
            "row_id": f"CN-2012-{slug(city)}-THAL",
            "country": "China",
            "place": f"{city}, Guangdong Province",
            "population": "Individuals screened, native residents and migrants combined",
            "year": "2012",
            "phenotype": "thalassaemia carrier (alpha or beta combined)",
            "n_examined": n,
            "n_affected": carriers,
            "pct_printed": prevalence,
            "table": "Table 1",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": (
                f"{area}. Three-way split as printed: native residents {native[0]:,}/{native[1]} at "
                f"{native[2]} per cent, migrants from within Guangdong {within[0]:,}/{within[1]} at "
                f"{within[2]}, immigrants from outside {outside[0]:,}/{outside[1]} at {outside[2]}. "
                "The paper's city table is a combined alpha-plus-beta carrier state; the province-level split "
                "is alpha-plus 5.71, beta minor 3.78 and combined 0.12 per cent in its Table 2."
                + (" Printed area or province total, do not add to the cities."
                   if "total" in city.lower() or city == "All Guangdong" else "")
            ),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("reconciliation one, carriers over tested against the printed prevalence:")
    worst = 0.0
    for city, _area, _n, _w, _o, total in ROWS:
        calc = total[1] / total[0] * 100
        gap = abs(calc - total[2])
        worst = max(worst, gap)
        if gap > 0.06:
            print(f"  {city:<26} {total[1]}/{total[0]} = {calc:.2f}, printed {total[2]}")
    print(f"  largest gap across 26 rows: {worst:.3f}")
    print()
    print("reconciliation two, area totals against the sums of their cities:")
    cities = {r[0]: r for r in ROWS}
    for area, members in (
        ("East Area total", ["Chaozhou", "Jieyang", "Shantou", "Shanwei"]),
        ("Mountain Area total", ["Heyuan", "Meizhou", "Qingyuan", "Shaoguan", "Yunfu"]),
        ("Pearl River Delta total", ["Dongguan", "Foshan", "Guangzhou", "Huizhou", "Jiangmen", "Shenzhen",
                                     "Zhaoqing", "Zhongshan", "Zhuhai"]),
        ("West Area total", ["Maoming", "Yangjiang", "Zhanjiang"]),
    ):
        n_sum = sum(cities[m][5][0] for m in members)
        c_sum = sum(cities[m][5][1] for m in members)
        printed = cities[area][5]
        status = "OK" if (n_sum, c_sum) == (printed[0], printed[1]) else "MISMATCH"
        print(f"  {area:<26} {n_sum:>7,}/{c_sum:<5} printed {printed[0]:>7,}/{printed[1]:<5} {status}")
    areas = ("East Area total", "Mountain Area total", "Pearl River Delta total", "West Area total")
    n_all = sum(cities[a][5][0] for a in areas)
    c_all = sum(cities[a][5][1] for a in areas)
    print(f"  {'All Guangdong':<26} {n_all:>7,}/{c_all:<5} printed 28,479/4686 "
          f"{'OK' if (n_all, c_all) == (28479, 4686) else 'MISMATCH'}")
    print()
    print("the finding, in the paper's own numbers:")
    print("  native residents 17.16 per cent, migrants from within 16.04, immigrants from outside 11.64")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
