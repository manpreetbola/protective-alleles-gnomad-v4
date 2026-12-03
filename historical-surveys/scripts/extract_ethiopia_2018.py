#!/usr/bin/env python3
"""extract_ethiopia_2018: phenotypic G6PD deficiency by woreda and sex in Ethiopia.

Source: "Low and heterogeneous prevalence of glucose-6-phosphate dehydrogenase deficiency in different
settings in Ethiopia using phenotyping and genotyping approaches", Malaria Journal 2018;17:281,
PMC6071387. Nine woredas in four regional states, 1,609 participants, surveys October to December 2016.

Table 1 prints the phenotypic G6PD deficiency as a proportion deficient (n/N), in a male column and a
female column for each woreda. The same table prints each woreda's female-sex share as n/N, which fixes
that woreda's denominator, so each male cell can be checked against it: male N plus female N equals the
printed denominator in all nine rows. That is what makes the woreda cells hold one by one.

**What reconciles.** The deficient counts. The nine male cells sum to 13 and the nine female cells to 9;
13 plus 9 is 22, the abstract's overall 22/1609 at 1.4 per cent, and the Results text says 9 of the 22
were female. The female denominators sum to 745, the printed total exactly, and the two Gambela woredas
give 13 plus 3 is 16, the Results text's "of the 22 G6PDd individuals 16 were from Gambela".

**What does not reconcile.** The male denominators and the grand total. The nine male cells sum to 858
against the printed 13/864, and the two sexes sum to 1,603 against the printed 1,609. Because every woreda
row is internally consistent with its own female-sex share, the printed Total row is the cell that will
not add up, not the woreda rows. The reconciliation prints MISMATCH for it, and nothing is adjusted: the
CSV carries the printed values as printed.

**Two caveats the rows have to carry.** The deficiency is a CareStart phenotypic screen result, not an
enzyme assay or a genotype. And the three Amhara woredas were school-based surveys drawn as an
age-balanced school sample (median age 13), while the other six were community surveys. The paper prints
no region totals, so no region row is written here. Every row below is a cell of Table 1, its Total row,
or the abstract's overall 22/1609, and nothing is derived.

**Year.** The year field and the row_id carry 2018, the year the paper was published, which is the
convention `ET-2018-AMHARA-G6PD` follows. The participants were sampled in October to December 2016, and
that window is written into the population field of every row rather than into the year.

Usage:
    python scripts/extract_ethiopia_2018.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "ethiopia_2018_woredas.csv"

SOURCE = (
    "Shitaye G, Gadisa E, Grignard L, et al. Low and heterogeneous prevalence of glucose-6-phosphate "
    "dehydrogenase deficiency in different settings in Ethiopia using phenotyping and genotyping "
    "approaches. Malaria Journal. 2018;17:281. doi:10.1186/s12936-018-2437-8. PMC6071387."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6071387/"
TABLE = "Table 1"
YEAR = "2018"
PHENOTYPE = "G6PD deficiency"
VERIFICATION = (
    "VERIFIED: read from Table 1 of PMC6071387 on 2026-12-02 through the PMC article page and the Europe PMC "
    "JATS XML, which agree cell for cell; every printed percentage recomputes from its own counts; the printed "
    "Total row does not reconcile with the woreda rows, which the notes and the script's reconciliation record"
)

COMMUNITY = (
    "Community survey participants tested for G6PD deficiency with the CareStart phenotypic screen, "
    "October to December 2016"
)
SCHOOL = (
    "School survey participants tested for G6PD deficiency with the CareStart phenotypic screen, "
    "October to December 2016 (age-balanced school sample)"
)

# Table 1 cell for cell. Per woreda: region, woreda, survey type,
# male (deficient, examined, printed per cent), female (deficient, examined, printed per cent),
# and the woreda denominator printed in the row's own female-sex share cell.
WORDAS = [
    ("Gambela", "Abobo", "community", (8, 106, 7.5), (5, 92, 5.4), 198),
    ("Gambela", "Lare", "community", (2, 107, 1.9), (1, 91, 1.1), 198),
    ("Benishangul Gumuz", "Meng", "community", (2, 108, 1.9), (0, 93, 0.0), 201),
    ("Benishangul Gumuz", "Mao-Komo", "community", (0, 114, 0.0), (0, 84, 0.0), 198),
    ("Amhara", "Bahir Dar Zuria", "school", (0, 59, 0.0), (0, 52, 0.0), 111),
    ("Amhara", "Achefer", "school", (0, 49, 0.0), (0, 55, 0.0), 104),
    ("Amhara", "Jawi", "school", (0, 54, 0.0), (0, 55, 0.0), 109),
    ("Oromia", "Adama", "community", (0, 64, 0.0), (0, 20, 0.0), 84),
    ("Oromia", "Goma", "community", (1, 197, 0.5), (3, 203, 1.5), 400),
]

# The printed Total row of Table 1, plus the both-sex figure printed in the abstract as 22/1609.
# Last field: where the row is printed. Table 1 prints no both-sex total, so that one is the abstract.
TOTALS = [
    ("Male", 13, 864, 1.5, "Table 1"),
    ("Female", 9, 745, 1.2, "Table 1"),
    ("Both", 22, 1609, 1.4, "Abstract"),
]

TOTAL_POPULATION = "All participants in the nine-woreda survey, four regional states, October to December 2016"

# Row-specific notes. Each woreda cell already carries the denominator check, so these add source detail.
EXTRA = {
    "Abobo": "the Results text prints 6.6 per cent (95% CI 3.5-11.0) for Abobo with both sexes combined",
    "Lare": "the Results text prints 1.5 per cent (95% CI 0.3-4.4) for Lare with both sexes combined",
    "Mao-Komo": "the Methods spells the woreda Mao-komo; Table 1 prints Mao-Komo",
    "Achefer": "the Methods names the woreda North Achefer and the Fig. 1 caption South Achefer; Table 1 prints Achefer",
    "Goma": "the Methods spells the woreda Gomma; Table 1 prints Goma",
}

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:14]


def pct_recomputes(affected: int, examined: int, printed: float) -> tuple[float, bool]:
    """The printed figures carry one decimal, so a rounding difference up to 0.05 is expected."""
    calculated = affected / examined * 100
    return calculated, abs(calculated - printed) <= 0.05 + 1e-9


def main() -> int:
    rows = []
    for region, woreda, kind, male, female, printed_n in WORDAS:
        population = COMMUNITY if kind == "community" else SCHOOL
        for sex, (affected, examined, printed_pct) in (("Male", male), ("Female", female)):
            notes = (
                f"the male and female cells sum to the woreda's printed denominator of {printed_n}, "
                "from its own female-sex share"
            )
            if woreda in EXTRA:
                notes = f"{notes}; {EXTRA[woreda]}"
            rows.append({
                "row_id": f"ET-{YEAR}-{slug(woreda)}-{sex.upper()}-G6PD",
                "country": "Ethiopia",
                "place": f"{woreda} woreda, {region} Region",
                "population": population,
                "sex": sex,
                "year": YEAR,
                "phenotype": PHENOTYPE,
                "n_examined": examined,
                "n_affected": affected,
                "pct_printed": printed_pct,
                "table": TABLE,
                "source": SOURCE,
                "link": LINK,
                "verification": VERIFICATION,
                "notes": notes,
            })

    total_notes = {
        "Male": ("printed total row, do not add it to the woreda rows; the nine male cells sum to 858, so this "
                 "printed 864 does not reconcile with its own column"),
        "Female": ("printed total row, do not add it to the woreda rows; the nine female cells sum to the printed "
                   "745 exactly"),
        "Both": ("printed in the abstract as 22/1609; the 13 male and 9 female deficient sum to it, while the "
                 "woreda denominators sum to 1,603 against this printed 1,609"),
    }
    for sex, affected, examined, printed_pct, table in TOTALS:
        rows.append({
            "row_id": f"ET-{YEAR}-TOTAL-{sex.upper()}-G6PD",
            "country": "Ethiopia",
            "place": "Ethiopia, the nine survey woredas",
            "population": TOTAL_POPULATION,
            "sex": sex,
            "year": YEAR,
            "phenotype": PHENOTYPE,
            "n_examined": examined,
            "n_affected": affected,
            "pct_printed": printed_pct,
            "table": table,
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": total_notes[sex],
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    printed = {sex: (affected, examined, pct) for sex, affected, examined, pct, _table in TOTALS}
    male_def = sum(w[3][0] for w in WORDAS)
    male_n = sum(w[3][1] for w in WORDAS)
    female_def = sum(w[4][0] for w in WORDAS)
    female_n = sum(w[4][1] for w in WORDAS)
    both_def = male_def + female_def
    both_n = male_n + female_n

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("row count:")
    print(f"  {len(WORDAS)} woredas x 2 sex cells = {len(WORDAS) * 2} rows from Table 1")
    print(f"  plus {len(TOTALS)} printed total rows = {len(rows)} rows")
    print()
    print("reconciliation against the source's printed Total row:")
    shortfalls = 0
    checks = [
        ("male", "deficient", male_def, printed["Male"][0]),
        ("female", "deficient", female_def, printed["Female"][0]),
        ("both", "deficient", both_def, printed["Both"][0]),
        ("male", "examined", male_n, printed["Male"][1]),
        ("female", "examined", female_n, printed["Female"][1]),
        ("both", "examined", both_n, printed["Both"][1]),
    ]
    for who, what, measured, expected in checks:
        if measured == expected:
            verdict = "ok"
        else:
            verdict = f"MISMATCH ({measured - expected:+d})"
            shortfalls += 1
        print(f"  {who:<6} {what:<10} {measured:>5}  printed {expected:>5}   {verdict}")
    print()

    print("percentage check, every printed percentage recomputed from its own counts:")
    failures = 0
    for region, woreda, kind, male, female, printed_n in WORDAS:
        for sex, (affected, examined, printed_pct) in (("male", male), ("female", female)):
            calculated, ok = pct_recomputes(affected, examined, printed_pct)
            failures += 0 if ok else 1
            flag = "ok" if ok else "MISMATCH"
            print(f"  {woreda:<16} {sex:<7} {affected:>3}/{examined:<4} = {calculated:>5.2f}  "
                  f"printed {printed_pct:<4} {flag}")
    for sex, affected, examined, printed_pct, _table in TOTALS:
        calculated, ok = pct_recomputes(affected, examined, printed_pct)
        failures += 0 if ok else 1
        flag = "ok" if ok else "MISMATCH"
        print(f"  {'Total':<16} {sex.lower():<7} {affected:>3}/{examined:<4} = {calculated:>5.2f}  "
              f"printed {printed_pct:<4} {flag}")
    print(f"  {len(WORDAS) * 2 + len(TOTALS)} printed percentages checked, {failures} failed")
    print()

    print("woreda denominators, each checked against its own female-sex share:")
    for region, woreda, kind, male, female, printed_n in WORDAS:
        summed = male[1] + female[1]
        flag = "ok" if summed == printed_n else "MISMATCH"
        print(f"  {woreda:<16} {male[1]:>4} male + {female[1]:>4} female = {summed:>4}  "
              f"printed {printed_n:>4}   {flag}")
    print()

    print("cross-check outside Table 1:")
    gambela = sum(w[3][0] + w[4][0] for w in WORDAS if w[0] == "Gambela")
    print(f"  the two Gambela woredas hold {gambela} of the {both_def} deficient; the Results text says "
          f"16 of the 22 were from Gambela   {'ok' if gambela == 16 and both_def == 22 else 'MISMATCH'}")
    print()

    if shortfalls or failures:
        print("MISMATCH: the printed Total row does not equal the sum of the woreda rows.")
        print(f"  Table 1 prints {printed['Both'][1]:,} examined and {printed['Male'][1]:,} males; "
              f"its woreda rows sum to {both_n:,} and {male_n:,}.")
        print(f"  The female column is exact at {female_n:,}, so the six participants are in the male column.")
        print(f"  The deficient counts are exact: {male_def} + {female_def} = {both_def}.")
        print("  Every woreda row reconciles with its own female-sex share, so the Total row is the cell")
        print("  that does not add up. The CSV keeps the printed values and changes nothing.")
    else:
        print("OK: every printed total equals the sum of its rows and every percentage recomputes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
