#!/usr/bin/env python3
"""extract_emro_india_19xx: beta-thalassaemia trait carrier rows from EMHJ, 1996 and 1999.

Two Eastern Mediterranean Health Journal papers carry a printed denominator and a printed carrier
count for beta-thalassaemia trait inside the 1970-1999 hole:

1. Babiker, Bashir and Sarsour, "Prevalence of thalassaemia in schoolchildren in north-eastern
   Badia, Jordan", East Mediterr Health J. 1999;5(6):1165-1170.
   PDF: https://applications.emro.who.int/emhj/0506/EMHJ_1999_5_6_1165_1170.pdf
   The PDF has no text layer, so every number below was read from 300 dpi page renders.
   Page 1165 (summary) and page 1166 (Subjects and methods) print 1020 schoolchildren aged 6-15
   years from 29 schools serving 32 villages between Al-Mafraq and Al-Safawi, surveyed in 1997.
   Page 1167 (Results) states beta-thalassaemia minor was diagnosed in 3.04%. Table 2 on the same
   page heads the beta-thalassaemia columns with n = 16 males and n = 15 females, so the carrier
   count is 31. 31/1020 = 3.039%, which rounds to the printed 3.04%.

2. Yahya, Khalel, Al-Allawi and Helmi, "Thalassaemia genes in Baghdad, Iraq", East Mediterr
   Health J. 1996;2(2):315-319.
   PDF: https://applications.emro.who.int/emhj/0202/emhj_1996_2_2_315_319.pdf
   Also no text layer. The abstract on page 315 prints the 502 pregnant women, 22 beta-thalassaemia
   trait cases and the 4.4% estimate in one place. Page 316 prints the 502 women aged 15-45 years,
   randomly selected between 1 May and 31 July 1990 at the Sheikh Omar Maternity Care Centre in
   central Baghdad; microcytosis was found in 98 of the 502 (19.5%) and beta-thalassaemia trait in
   22 (22.4%) of those 98 microcytic women. Page 317 prints the projected prevalence of
   beta-thalassaemia trait in Baghdad as 4.4%, which is 22/502 = 4.382% rounded to one decimal.

The 4.4% is a projection from a microcytosis-first screen, so it assumes the MCV screen missed no
carrier; the 22 identified carriers and the 502 examined are printed counts. Both caveats are in
the notes column rather than left implicit.

The columns are the campaign's 15-column schema, with pct_printed exactly as the paper prints it.

Usage:
    python scripts/extract_emro_india_19xx.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "emro_india_1970_1999.csv"

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype",
    "n_examined", "n_affected", "pct_printed", "table", "source", "link",
    "verification", "notes",
]

ROWS = [
    {
        "row_id": "JO-1999-BADIA-BETATHAL",
        "country": "Jordan",
        "place": "North-eastern Badia (29 schools serving 32 villages between Al-Mafraq and Al-Safawi)",
        "population": "Schoolchildren aged 6-15 years, grades 1-9; 5-10 unrelated pupils per class; surveyed in 1997",
        "sex": "Both",
        "year": 1999,
        "phenotype": "beta-thalassaemia trait",
        "n_examined": 1020,
        "n_affected": 31,
        "pct_printed": "3.04",
        "table": "Table 2 (p. 1167) and Results text (p. 1167)",
        "source": (
            "Babiker MM, Bashir N, Sarsour N. Prevalence of thalassaemia in schoolchildren in "
            "north-eastern Badia, Jordan. East Mediterr Health J. 1999;5(6):1165-1170."
        ),
        "link": "https://applications.emro.who.int/emhj/0506/EMHJ_1999_5_6_1165_1170.pdf",
        "verification": (
            "VERIFIED: read from 300 dpi page renders of EMHJ_1999_5_6_1165_1170.pdf pages 1165-1168 "
            "on 2026-12-02; the PDF has no text layer. The summary (p. 1165) and methods (p. 1166) "
            "print 1020 schoolchildren. The Results text (p. 1167) prints beta-thalassaemia minor at "
            "3.04%, and Table 2 (p. 1167) heads the beta-thalassaemia columns with n = 16 males and "
            "n = 15 females: 16 + 15 = 31, and 31/1020 = 3.039%, which rounds to the printed 3.04%."
        ),
        "notes": (
            "beta-thalassaemia minor is the heterozygous trait state, diagnosed by the paper as "
            "MCV < 80.4 fL with Hb A2 > 3.5% and a negative England-Fraser discriminant. The 31 "
            "carriers are printed only as the sex split in Table 2, not as a single total. One child "
            "with beta-thalassaemia major is not counted here. The paper also reports alpha-thalassaemia "
            "(2.06% alpha-2 and three alpha-1 cases), which is outside this ledger's phenotypes."
        ),
    },
    {
        "row_id": "IQ-1996-BAGHDAD-BETATHAL",
        "country": "Iraq",
        "place": "Baghdad (Sheikh Omar Maternity Care Centre, central Baghdad)",
        "population": (
            "Pregnant women aged 15-45 years, second (306) and third (196) trimester, randomly selected "
            "1 May-31 July 1990 at a major maternity care clinic"
        ),
        "sex": "Female",
        "year": 1996,
        "phenotype": "beta-thalassaemia trait",
        "n_examined": 502,
        "n_affected": 22,
        "pct_printed": "4.4",
        "table": "Abstract (p. 315) and Results text (pp. 316-317)",
        "source": (
            "Yahya HI, Khalel KJ, Al-Allawi NAS, Helmi F. Thalassaemia genes in Baghdad, Iraq. "
            "East Mediterr Health J. 1996;2(2):315-319."
        ),
        "link": "https://applications.emro.who.int/emhj/0202/emhj_1996_2_2_315_319.pdf",
        "verification": (
            "VERIFIED: read from 300 dpi page renders of EMHJ_1996_2_2_315_319.pdf pages 315-317 on "
            "2026-12-02; the PDF has no text layer. The abstract (p. 315) prints 502 pregnant women, "
            "22 cases of beta-thalassaemia trait and an estimated prevalence of 4.4%. Page 316 prints "
            "microcytosis in 98 of 502 (19.5%) and the 22 carriers as 22.4% of those 98; page 317 "
            "prints the 4.4% projection. 22/502 = 4.382%, which rounds to the printed 4.4%."
        ),
        "notes": (
            "The 4.4% is the paper's projection to all 502 women from the 22 carriers found among the "
            "98 microcytic women, so it assumes the MCV screen missed no carrier; the 22 identified "
            "carriers and the 502 examined are printed counts. The same screen found alpha-thalassaemia "
            "trait in 5 women and delta-beta thalassaemia trait in 1, both outside this ledger's "
            "phenotypes; 70 of the 98 microcytic women had iron deficiency."
        ),
    },
]


def decimals(text: str) -> int:
    """Number of decimal places in the printed percentage."""
    return len(text.split(".")[1]) if "." in text else 0


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(ROWS)

    print(f"{len(ROWS)} rows written to {OUT}")
    print()
    print("percentage check, every printed percentage recomputed from its own counts:")

    failures = 0
    for row in ROWS:
        n_examined = row["n_examined"]
        n_affected = row["n_affected"]
        printed = float(row["pct_printed"])
        computed = n_affected / n_examined * 100
        places = decimals(row["pct_printed"])
        tolerance = 0.5 * 10 ** (-places) + 1e-9
        gap = abs(computed - printed)
        ok = gap <= tolerance
        if not ok:
            failures += 1
        print(
            f"  {row['row_id']:<28} {n_affected}/{n_examined} = {computed:8.4f}%  "
            f"printed {row['pct_printed']:>4}%  gap {gap:.4f}  "
            f"{'OK' if ok else 'MISMATCH'}"
        )

    if failures:
        print(f"\nMISMATCH: {failures} row(s) do not recompute from their own counts")
        return 1

    print(f"\nOK: all {len(ROWS)} rows recompute within the printed precision")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
