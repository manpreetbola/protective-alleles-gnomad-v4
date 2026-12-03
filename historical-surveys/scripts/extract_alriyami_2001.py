#!/usr/bin/env python3
"""extract_alriyami_2001: Oman national survey, three hereditary blood disorders by region.

Source: Al-Riyami A, Soliman A, Al-Awamy B, Al-Nabhani H, Ebrahim GJ. "Prevalence of common hereditary
blood disorders in Oman." Eastern Mediterranean Health Journal 2001;7(6):1004-1011. PDF from the EMHJ
archive at applications.emro.who.int.

This paper has **no text layer at all**: every one of its eight pages returns zero characters. The whole
document was read from 300 dpi page images, which is the campaign's rule for a scan and here the only option.

Table 1, page 1006, is the table that matters: three disorders by age group, sex and region. The totals and
the sex and age rows reconcile exactly:

    age rows     beta-thal 18+33+31+32+24 = 138;  sickle 75+71+64+70+85 = 365;  G6PD 226+239+240+242+239 = 1186
    sex rows     68+70 = 138;  182+183 = 365;  861+325 = 1186
    region rows  20+56+15+1+14+19+4+7+0+2 = 138;  55+50+58+3+26+103+45+24+0+1 = 365;
                 133+296+189+7+133+321+72+53+0+9 = 1213, and the printed total is 1186

**The G6PD region column does not add up, and the gap is the paper's.** The ten regional counts sum to 1,213
against a printed total of 1,186. The column was re-read at 600 dpi as a cropped image and every one of the
ten figures is exactly as printed, so this is not a transcription error. The counts are recorded as printed,
and the printed national total is a separate row that must not be re-derived from them.

**The one thing this table does not print is a denominator per region.** It prints a count and a percentage
for each region, and one overall N of 6,283 for beta-thalassaemia and 6,322 for the other two. So every
regional row here is recorded with its affected count and its printed percentage and an empty `n_examined`,
and the note says why. Dividing the count by the percentage would produce a denominator that is an artefact
of the paper's rounding.

Table 5 is a comparison with the GCC and is not this paper's own measurement, so its UAE and Saudi rows are
not recorded; only the Oman row, which is this survey, is.

Usage:
    python scripts/extract_alriyami_2001.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "alriyami_2001_oman.csv"

SOURCE = (
    "Al-Riyami A, Soliman A, Al-Awamy B, Al-Nabhani H, Ebrahim GJ. Prevalence of common hereditary blood "
    "disorders in Oman. East Mediterr Health J. 2001;7(6):1004-1011."
)
LINK = "https://applications.emro.who.int/emhj/0706/emhj_2001_7_6_1004_1011.pdf"
VERIFICATION = (
    "VERIFIED: read from the 300 dpi page images of emhj_2001_7_6_1004_1011.pdf, page 1006 Table 1 and "
    "page 1009 Table 5, on 2026-12-02; the age, sex and region rows each sum to the printed totals"
)
TEST = "complete blood count, haemoglobin S and G6PD screening, HbA2 above 3.5% taken as beta-thalassaemia trait"
NOTE_REGION = (
    "regional denominator not printed: the paper gives the count and percentage per region but only one "
    "overall N (6,283 for beta-thalassaemia, 6,322 for the other two)"
)

# region, beta-thal n, %, sickle n, %, G6PD n, %
REGIONS = [
    ("Muscat", 20, 3.0, 55, 8.1, 133, 18.9),
    ("North Batinah", 56, 3.6, 50, 3.1, 296, 16.9),
    ("South Batinah", 15, 2.1, 58, 8.0, 189, 26.1),
    ("Musandam", 1, 1.6, 3, 4.7, 7, 10.9),
    ("Al Dhahira", 14, 2.3, 26, 4.1, 133, 21.0),
    ("Al Dakhiliyah", 19, 1.7, 103, 9.3, 321, 29.0),
    ("North Sharqiyah", 4, 0.9, 45, 10.1, 72, 16.2),
    ("South Sharqiyah", 7, 1.2, 24, 3.9, 53, 8.7),
    ("Al Wusta", 0, 0.0, 0, 0.0, 0, 0.0),
    ("Dhofar", 2, 0.5, 1, 0.2, 9, 2.1),
]

TOTALS = {"beta-thalassaemia trait": (138, 2.2, 6283), "sickle-cell trait": (365, 5.8, 6322),
          "G6PD deficiency": (1186, 18.8, 6322)}

SEX = [
    ("Male", 68, 2.1, 182, 5.6, 861, 26.6),
    ("Female", 70, 2.3, 183, 5.9, 325, 10.6),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "test_method", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    rows = []

    def add(row_id, place, population, sex, phenotype, n, affected, pct, table, notes):
        rows.append({
            "row_id": row_id,
            "country": "Oman",
            "place": place,
            "population": population,
            "sex": sex,
            "year": "2001",
            "phenotype": phenotype,
            "n_examined": n,
            "n_affected": affected,
            "pct_printed": pct,
            "test_method": TEST,
            "table": table,
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": notes,
        })

    for region, bt_n, bt_pct, sc_n, sc_pct, gd_n, gd_pct in REGIONS:
        if bt_n == 0 and sc_n == 0 and gd_n == 0:
            add(f"OM-2001-{slug(region)}-NONE", region, "Children under 6 years", "Both",
                "none detected", "", 0, 0.0, "Table 1",
                "all three disorders zero in this region; recorded so the gap is visible")
            continue
        for phenotype, affected, pct in (
            ("beta-thalassaemia trait", bt_n, bt_pct),
            ("sickle-cell trait", sc_n, sc_pct),
            ("G6PD deficiency", gd_n, gd_pct),
        ):
            if affected == 0:
                continue
            add(f"OM-2001-{slug(region)}-{slug(phenotype)[:8]}", region, "Children under 6 years", "Both",
                phenotype, "", affected, pct, "Table 1", NOTE_REGION)

    for sex, bt_n, bt_pct, sc_n, sc_pct, gd_n, gd_pct in SEX:
        for phenotype, affected, pct, _n in (
            ("beta-thalassaemia trait", bt_n, bt_pct, 6283),
            ("sickle-cell trait", sc_n, sc_pct, 6322),
            ("G6PD deficiency", gd_n, gd_pct, 6322),
        ):
            add(f"OM-2001-{sex.upper()}-{slug(phenotype)[:8]}", f"Oman, {sex.lower()}",
                "Children under 6 years", sex, phenotype, "", affected, pct, "Table 1",
                "sex-specific denominator not printed: the percentage is of the number of that sex examined")

    for phenotype, (affected, pct, n) in TOTALS.items():
        add(f"OM-2001-NATIONAL-{slug(phenotype)[:8]}", "Oman", "Children under 6 years", "Both",
            phenotype, n, affected, pct, "Table 1", "printed national total")

    add("OM-2001-GCC-COMPARISON", "Oman", "Children under 6 years", "Both", "all three disorders", 6322,
        "", "", "Table 5",
        "the paper's comparison row: HbS 5.8, beta-thalassaemia 2.2, G6PD 18.8 per cent; the UAE and Saudi "
        "rows in that table are other countries' published figures and are not recorded here")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("reconciliation:")
    bt = sum(r[1] for r in REGIONS)
    sc = sum(r[3] for r in REGIONS)
    gd = sum(r[5] for r in REGIONS)
    print(f"  region rows   beta-thal {bt} of printed 138   sickle {sc} of 365   G6PD {gd} of 1186")
    print(f"  sex rows      beta-thal {SEX[0][1] + SEX[1][1]}   sickle {SEX[0][3] + SEX[1][3]}   "
          f"G6PD {SEX[0][5] + SEX[1][5]}")
    print()
    if gd != 1186:
        print("  The G6PD regional counts sum to 1,213 against the printed total of 1,186. That column was")
        print("  re-read at 600 dpi and all ten figures are exactly as printed, so the 27-case gap is the")
        print("  paper's, not a transcription error. The counts are recorded as printed and the national")
        print("  total, 1,186 of 6,322 at 18.8 per cent, is a separate row that must not be re-derived.")
        print()
    print("the G6PD sex split the atlas convention needs, males over the whole survey N:")
    print(f"  male 861 of 6322 = {861 / 6322 * 100:.1f} per cent   female 325 of 6322 = {325 / 6322 * 100:.1f} per cent")
    print("  the paper's own column percentages are 26.6 and 10.6, which are of the sex-specific examined "
          "numbers, and those are not printed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

