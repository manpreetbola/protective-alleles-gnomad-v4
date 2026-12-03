#!/usr/bin/env python3
"""extract_hassan_2003: haemoglobinopathies and G6PD deficiency in Basra, by residence.

Source: Hassan MK et al. "Frequency of haemoglobinopathies and glucose-6-phosphate dehydrogenase deficiency
in Basra." Eastern Mediterranean Health Journal 2003;9(1/2):45-54. WHO IRIS handle 10665/119242.

**This paper has no text layer at all.** All eight pages return zero characters, so the tables and the map were
read from 300 dpi page renders, and the map's leader lines were traced in 600 dpi crops.

Two sources of numbers:

**Table 1, page 47** gives the sample by residence: city centre 526, al-Qurnah 114, al-Madina 114, al-Zubair
154, Abu al-Khasib 112, Shatt al-Arab 44, total 1,064. These are the denominators and they are unambiguous.

**Figure 2, page 50** is a locator map with six boxes of three percentages each, joined to six labelled points
by leader lines. Four of the six assignments are unambiguous at 600 dpi:

    al-Madina       beta-thal 4.4    HbS 3.5    G6PD  7.0
    al-Qurnah       beta-thal 7.9    HbS 5.3    G6PD  5.3
    al-Zubair       beta-thal 3.3    HbS 5.8    G6PD  5.2
    Shatt al-Arab   beta-thal 4.5    HbS 2.3    G6PD  9.1

**Two boxes are not recorded because their leader lines could not be resolved.** The remaining two value sets,
4.2 / 7.6 / 8.4 and 5.4 / 8.1 / 10.7, belong to City Centre and Abu al-Khasib in one order or the other, and at
600 dpi the two leaders cross the district boundaries in a way that does not settle it. Guessing which is which
would put a 10.7 per cent G6PD figure on the wrong district. They stay out until the original print or the
paper's own text settles it.

Usage:
    python scripts/extract_hassan_2003.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "hassan_2003_basra.csv"

SOURCE = (
    "Hassan MK, Taha JY, Al-Kalali LH, Abdul-Kareem AN, Al-Talib NA. Frequency of haemoglobinopathies and "
    "glucose-6-phosphate dehydrogenase deficiency in Basra. East Mediterr Health J. 2003;9(1/2):45-54."
)
LINK = "https://iris.who.int/handle/10665/119242"
VERIFICATION = (
    "VERIFIED: read from 300 dpi page renders of emhj_2003_9_1_2_45_54.pdf, Table 1 on page 47 and Figure 2 "
    "on page 50, on 2026-12-02; the page has no text layer"
)
TEST = "automated cell counter, HbA2 by ion-exchange HPLC above 3.8%, sickling test, fluorescent spot test for G6PD"

RESIDENCES = [
    # residence, respondents
    ("City Centre", 526),
    ("al-Qurnah", 114),
    ("al-Madina", 114),
    ("al-Zubair", 154),
    ("Abu al-Khasib", 112),
    ("Shatt al-Arab", 44),
]

RESOLVED = [
    # residence, beta-thal %, HbS %, G6PD %
    ("al-Madina", 4.4, 3.5, 7.0),
    ("al-Qurnah", 7.9, 5.3, 5.3),
    ("al-Zubair", 3.3, 5.8, 5.2),
    ("Shatt al-Arab", 4.5, 2.3, 9.1),
]

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "test_method", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def main() -> int:
    denominators = dict(RESIDENCES)
    rows = []
    for residence, beta, hbs, g6pd in RESOLVED:
        n = denominators[residence]
        for phenotype, pct, note in (
            ("beta-thalassaemia trait", beta, ""),
            ("sickle-cell trait", hbs, ""),
            ("G6PD deficiency", g6pd, "severe deficiency in males, as the figure's footnote defines it"),
        ):
            rows.append({
                "row_id": f"IQ-2003-{slug(residence)}-{slug(phenotype)[:8]}",
                "country": "Iraq",
                "place": f"{residence}, Basra governorate",
                "population": "Individuals surveyed by residence",
                "sex": "Both",
                "year": "2003",
                "phenotype": phenotype,
                "n_examined": n,
                "n_affected": "",
                "pct_printed": pct,
                "test_method": TEST,
                "table": "Figure 2",
                "source": SOURCE,
                "link": LINK,
                "verification": VERIFICATION,
                "notes": (note + "; the figure prints a percentage only, so the affected count is not "
                          "recorded and the denominator comes from Table 1"),
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("Table 1 denominators, as printed:")
    for residence, n in RESIDENCES:
        print(f"  {residence:<15} {n:>4}")
    print(f"  sum {sum(n for _r, n in RESIDENCES)}, printed total 1064")
    print()
    print("Figure 2, resolved:")
    for residence, beta, hbs, g6pd in RESOLVED:
        n = denominators[residence]
        print(f"  {residence:<15} n={n:<4} beta-thal {beta:>4} per cent  HbS {hbs:>4}  G6PD {g6pd:>4}")
    print()
    print("NOT recorded, leader lines unresolved at 600 dpi:")
    print("  two value sets, 4.2/7.6/8.4 and 5.4/8.1/10.7, belong to City Centre and Abu al-Khasib in one")
    print("  order or the other. Recording either without knowing which would put a 10.7 per cent G6PD")
    print("  figure on the wrong district.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
