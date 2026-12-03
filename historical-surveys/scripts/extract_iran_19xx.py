#!/usr/bin/env python3
"""extract_iran_19xx: Iranian G6PD deficiency frequencies from two Iranian Journal of Public Health papers.

Two sources, both read from page images because neither PDF has a text layer.

1. Rahbar Sh, Mir Ahmadian M, Bahadory P, Berelian F. "Incidence of erythrocyte glucose-6-phosphate
   dehydrogenase deficiency." Iranian Journal of Public Health 1974;3(2):71-77. The article is in Persian
   with an English title and abstract. Its one table, on printed page 74, is the result: 738 professional
   blood donors of Tehran, all male, of whom 20 had no G6PD activity at all (2.71 per cent), 5 had activity
   below the normal range (0.67 per cent) and 713 were normal (96.62 per cent). Only the complete-deficiency
   figure is carried as a row; the partial cases and the normals are recorded in the row's notes.

2. Edrissian GhH, Montazemi K, Nasseri AR, Afshar A. "Malarial antibodies and glucose-6-phosphate
   dehydrogenase (G-6-PD) deficiency." Iranian Journal of Public Health 1983;12(1-4):9-25. Three samples,
   all male, all in Hormozgan province on the Persian Gulf, each with the collection period printed:
   a random sample of the province taken in the January-March 1975 health survey (297 subjects, 53
   deficient), Gohreh village in the Bandar-Abbas area sampled in August 1977 (140, 32), out-patients of
   the Malaria Laboratory of the Bandar-Abbas Malaria Unit in August 1977 (141, 27), and male children of
   Berentin village in the Minab area sampled in April 1981 after the 1980 outbreak (144, 27).

The year column is the year the people were examined, which for the 1975, 1977 and 1981 samples is not the
1983 imprint year; where the paper prints no collection period (the 1974 donors) it is the imprint year.
The imprint year of every source is in the source and verification columns.

What this lane did not get, and why: the Fars 1997-1998 school survey of 24,485 boys at 6.88 per cent
(Karimi, Alavian Ghavanini and Kadivar, Iran J Med Sci 2000;25(3-4):134-137) was not read. It is outside the
1970-1999 imprint window, it is not in PubMed, Europe PMC or PMC, ijms.sums.ac.ir answers every request with
"Request Rejected" from its WAF, sid.ir serves an ArcSight JavaScript challenge, and the Wayback Machine has
no capture of the volume 25 directories. No Fars row is written because no carrier count for it was read at
the source.

Every percentage row prints a recomputation check: the percentage must come back from n_affected and
n_examined within one unit of the last decimal place the source printed. A row that fails prints MISMATCH
and the script exits non-zero. The check is deliberately tight enough that a transposed count or a wrong
denominator cannot pass: the smallest denominator here is 140, where one unit in the last printed place is
about one and a half people.

Usage:
    python scripts/extract_iran_19xx.py
"""
from __future__ import annotations

import csv
import pathlib
import re
import sys
from decimal import Decimal

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "iran_1970_1999.csv"

SOURCE_1974 = (
    "Rahbar Sh, Mir Ahmadian M, Bahadory P, Berelian F. Incidence of erythrocyte glucose-6-phosphate "
    "dehydrogenase deficiency. Iranian Journal of Public Health. 1974;3(2):71-77. Article in Persian with "
    "an English title and abstract."
)
LINK_1974 = "https://ijph.tums.ac.ir/index.php/ijph/article/view/1444"
PDF_1974 = "https://ijph.tums.ac.ir/index.php/ijph/article/download/1444/1425"

SOURCE_1983 = (
    "Edrissian GhH, Montazemi K, Nasseri AR, Afshar A. Malarial antibodies and glucose-6-phosphate "
    "dehydrogenase (G-6-PD) deficiency. Iranian Journal of Public Health. 1983;12(1-4):9-25."
)
LINK_1983 = "https://ijph.tums.ac.ir/index.php/ijph/article/view/2793"
PDF_1983 = "https://ijph.tums.ac.ir/index.php/ijph/article/download/2793/2773"

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined",
    "n_affected", "pct_printed", "table", "source", "link", "verification", "notes",
]

VERIFY_1974 = (
    "VERIFIED: read from the 300 dpi page image of the PDF (the file is page images only, no text layer), "
    f"printed page 74, PDF page 4 of 7, from {PDF_1974} on 2026-12-02. The table is set in Persian numerals "
    "and was read twice. Its three printed counts sum to 738 and its three printed percentages sum to 100.00."
)
VERIFY_1983 = (
    "VERIFIED: read from the 300 dpi page image of the PDF (the file is page images only, no text layer), "
    f"printed page 13, PDF page 5 of 17, from {PDF_1983} on 2026-12-02, each figure read twice, the second "
    "time from an enlarged crop. The sample sizes and collection periods are printed on pages 11 and 12. "
    "G6PD status was read by the visual blue dye decolourization test of Motulsky and Campbell-Kraut, printed "
    "on page 12. Each denominator is confirmed by a second printed count in the same paragraph: 5 of the 140 "
    "Gohreh films were P. vivax (printed 3.5 per cent, 5/140 = 3.57) and 11 and 35 of the 141 out-patients "
    "were P. falciparum and P. vivax (printed 7.8 and 24.8 per cent, 11/141 = 7.80 and 35/141 = 24.82)."
)

ROWS = [
    {
        "row_id": "IR-1974-TEHRAN-G6PD",
        "country": "Iran",
        "place": "Tehran, blood transfusion centre of Razi Hospital (Razi Medical Centre)",
        "population": (
            "Professional blood donors, all male, who give blood at a Tehran transfusion centre on average "
            "once every 7 to 10 days"
        ),
        "sex": "male",
        "year": "1974",
        "phenotype": "G6PD deficiency",
        "n_examined": "738",
        "n_affected": "20",
        "pct_printed": "2.71",
        "table": "The article's only table, printed p. 74",
        "source": SOURCE_1974,
        "link": LINK_1974,
        "verification": VERIFY_1974,
        "notes": (
            "Complete deficiency only: 20 donors had no G6PD activity on the fluorescent spot test and a "
            "spectrophotometric reading of zero. Five further donors are printed as partial (activity 23-71 "
            "units against a normal 120-240) at 0.67 per cent, and 713 as normal at 96.62 per cent; those are "
            "not carried as rows. The 0.67 is rounded down from 0.6775 so that the three cells sum to 100.00, "
            "which is why the printed figure sits 0.0075 below its own counts. No collection period is "
            "printed, so the year is the imprint year. The paper is in Persian; the phenotype label follows "
            "its English title and abstract."
        ),
    },
    {
        "row_id": "IR-1975-HORMOZGAN-G6PD",
        "country": "Iran",
        "place": "Hormozgan province, Persian Gulf coast",
        "population": (
            "Male residents of Hormozgan province, random sample from the School of Public Health and "
            "Institute of Public Health Research health survey, January-March 1975"
        ),
        "sex": "male",
        "year": "1975",
        "phenotype": "G6PD deficiency",
        "n_examined": "297",
        "n_affected": "53",
        "pct_printed": "17.8",
        "table": "Results, samples A, printed p. 13",
        "source": SOURCE_1983,
        "link": LINK_1983,
        "verification": VERIFY_1983,
        "notes": (
            "Samples A of the 1983 paper, examined January-March 1975 and published in 1983. The province "
            "sample is the only one of the three that is a random sample of a general population. The paper "
            "truncates to one decimal rather than rounding: 53/297 is 17.845 per cent, printed 17.8."
        ),
    },
    {
        "row_id": "IR-1977-GOHREH-G6PD",
        "country": "Iran",
        "place": "Gohreh village, Bandar-Abbas area, Hormozgan province",
        "population": "Male residents of Gohreh village, a village with high malaria incidence, sampled August 1977",
        "sex": "male",
        "year": "1977",
        "phenotype": "G6PD deficiency",
        "n_examined": "140",
        "n_affected": "32",
        "pct_printed": "22.8",
        "table": "Results, samples B, printed p. 13",
        "source": SOURCE_1983,
        "link": LINK_1983,
        "verification": VERIFY_1983,
        "notes": (
            "Samples B of the 1983 paper, one village, August 1977. Truncated by the source: 32/140 is 22.857 "
            "per cent, printed 22.8. The same 140 is the denominator printed for the P. vivax count of 5 "
            "(3.5 per cent, itself truncated from 3.57), which is the cross-check that 140 is the sample size "
            "and not a sub-group."
        ),
    },
    {
        "row_id": "IR-1977-BANDARABBAS-G6PD",
        "country": "Iran",
        "place": "Bandar-Abbas, Malaria Laboratory of the Bandar-Abbas Malaria Unit",
        "population": (
            "Male out-patients of the Malaria Laboratory suspected of malaria, sampled August 1977; a selected "
            "group, not a population sample"
        ),
        "sex": "male",
        "year": "1977",
        "phenotype": "G6PD deficiency",
        "n_examined": "141",
        "n_affected": "27",
        "pct_printed": "19.1",
        "table": "Results, samples B, printed p. 13",
        "source": SOURCE_1983,
        "link": LINK_1983,
        "verification": VERIFY_1983,
        "notes": (
            "Samples B of the 1983 paper, the Malaria Laboratory out-patients, August 1977. Clinic attenders "
            "selected for suspected malaria, so this frequency is not comparable with the village and "
            "province rows and is kept as a contrast, not as a population estimate. 27/141 is 19.149 per "
            "cent, printed 19.1."
        ),
    },
    {
        "row_id": "IR-1981-BERENTIN-G6PD",
        "country": "Iran",
        "place": "Berentin village, Minab area, Hormozgan province",
        "population": (
            "Male children aged 1.5 to 14 years of Berentin village, sampled April 1981 after the 1980 "
            "malaria outbreak"
        ),
        "sex": "male",
        "year": "1981",
        "phenotype": "G6PD deficiency",
        "n_examined": "144",
        "n_affected": "27",
        "pct_printed": "18.7",
        "table": "Results, samples C, printed p. 13",
        "source": SOURCE_1983,
        "link": LINK_1983,
        "verification": VERIFY_1983,
        "notes": (
            "Samples C of the 1983 paper, children only, April 1981. The one row in this file whose subjects "
            "are not adults; age is printed as 1.5 to 14 years. Truncated by the source: 27/144 is 18.75 per "
            "cent, printed 18.7."
        ),
    },
]

# The 1974 table, cell for cell, so the whole table can be checked and not only the row carried over.
TABLE_1974 = [
    ("no G6PD activity", 20, "2.71"),
    ("activity 23-71 units, below normal", 5, "0.67"),
    ("normal, 120-240 units", 713, "96.62"),
    ("printed total", 738, "100"),
]

ROW_ID_PATTERN = re.compile(r"^IR-\d{4}-[A-Z0-9]+-(BTT|HBE|HBS|G6PD)$")


def decimals_of(text: str) -> int:
    """Number of decimal places a printed percentage carries, read from the text, not the float."""
    if "." not in text:
        return 0
    return len(text.split(".", 1)[1])


def last_place(text: str) -> Decimal:
    """One unit in the last decimal place the source printed: 0.01 for 2 dp, 0.1 for 1 dp."""
    return Decimal(1).scaleb(-decimals_of(text))


def check() -> int:
    problems = 0
    print(f"{len(ROWS)} rows in {OUT.name}")
    print()
    print("percentage recomputation, computed = 100 x n_affected / n_examined:")
    header = f"  {'row_id':<28} {'counts':>11}  {'computed':>8}  {'printed':>7}  {'delta':>7}  {'allow':>6}  status"
    print(header)
    for row in ROWS:
        n = int(row["n_examined"])
        k = int(row["n_affected"])
        printed_text = row["pct_printed"]
        printed = Decimal(printed_text)
        computed = Decimal(100) * Decimal(k) / Decimal(n)
        allowance = last_place(printed_text)
        delta = abs(computed - printed)
        ok = delta <= allowance
        status = "ok" if ok else "MISMATCH"
        if not ok:
            problems += 1
        flag = ""
        if ok and computed.quantize(allowance) != printed:
            flag = "  (source printed a value its own rounding does not produce; truncation)"
        print(
            f"  {row['row_id']:<28} {k:>4}/{n:<6}  {computed:>8.4f}  {printed:>7}  "
            f"{delta:>7.4f}  {allowance:>6}  {status}{flag}"
        )
    print()

    print("1974 table, whole table rather than the single row carried over:")
    counts = sum(cell[1] for cell in TABLE_1974[:3])
    pcts = sum(Decimal(cell[2]) for cell in TABLE_1974[:3])
    for label, count, pct in TABLE_1974[:3]:
        computed = Decimal(100) * Decimal(count) / Decimal(738)
        print(f"  {label:<38} {count:>4}  printed {pct:>6}  recomputed {computed:>8.4f}")
    print(f"  {'three cells':<38} {counts:>4}  printed total {pcts:.2f}  the printed total row is 738 and 100")
    if counts != 738:
        print("  MISMATCH: the three cells do not sum to the printed total of 738")
        problems += 1
    if pcts != Decimal("100.00"):
        print("  MISMATCH: the three printed percentages do not sum to 100.00")
        problems += 1
    print()

    print("structural checks:")
    seen = set()
    for row in ROWS:
        rid = row["row_id"]
        n = int(row["n_examined"])
        k = int(row["n_affected"])
        if rid in seen:
            print(f"  MISMATCH: duplicate row_id {rid}")
            problems += 1
        seen.add(rid)
        if not ROW_ID_PATTERN.match(rid):
            print(f"  MISMATCH: row_id {rid} is not IR-YYYY-PLACE-PHENOTYPE")
            problems += 1
        if k > n:
            print(f"  MISMATCH: {rid} has more affected than examined")
            problems += 1
        if not (1970 <= int(row["year"]) <= 1999):
            print(f"  MISMATCH: {rid} has year {row['year']} outside 1970-1999")
            problems += 1
        for field in ("source", "place", "population", "verification"):
            if not str(row[field]).strip():
                print(f"  MISMATCH: {rid} has an empty {field}")
                problems += 1
        if not row["link"].startswith("https://"):
            print(f"  MISMATCH: {rid} has a link that is not https")
            problems += 1
    print(f"  {len(seen)} unique row_id, all year values inside the 1970-1999 window, all sources and places named")
    print()

    print("what the file contains:")
    print(f"  years examined      {', '.join(sorted({row['year'] for row in ROWS}))}")
    print(f"  centres             {len({row['place'] for row in ROWS})} named places")
    print(f"  phenotypes          {', '.join(sorted({row['phenotype'] for row in ROWS}))}")
    print(f"  sex                 {', '.join(sorted({row['sex'] for row in ROWS}))}")
    print(f"  examined in total   {sum(int(row['n_examined']) for row in ROWS)} people, "
          f"{sum(int(row['n_affected']) for row in ROWS)} of them deficient")
    print("  the total is across four different samples and is not a pooled prevalence; the rows are separate")
    print()

    if problems:
        print(f"MISMATCH: {problems} problem(s) found, the file is not safe to use as it stands")
        return 1
    print("PASS: every printed percentage recomputes from its own counts, and every structural check holds")
    return 0


def write_csv() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(ROWS)


def main() -> int:
    write_csv()
    print(f"wrote {OUT}")
    print()
    return check()


if __name__ == "__main__":
    sys.exit(main())
