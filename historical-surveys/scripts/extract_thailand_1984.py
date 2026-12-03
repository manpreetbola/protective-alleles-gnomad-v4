#!/usr/bin/env python3
"""extract_thailand_1984: Table 1 of Prasongwatana et al. 1984, read from the page image.

Source: V. Prasongwatana, P. Sriboonlue, N. Mularlee, J. Prasongwatana, P. Sanchaisuriya,
S. Moonamard and S. Saowakontha, "G-6-PD deficiency in the Pootai and the So communities in
northeast Thailand", *The Southeast Asian Journal of Tropical Medicine and Public Health*
1984;15(1):112-114. Khon Kaen University.

Full text, free, from the journal's own archive:
    https://www.tm.mahidol.ac.th/seameo/1984-15-1/1984-15-1-112.pdf
(HTTP 200, 113,907 bytes, 3 pages, checked 2026-12-02.)

WHY THIS PAPER
--------------
The 1970-1999 band of the ledger was nearly empty. This is a measured carrier/deficiency survey
from northeast Thailand published inside the window, with printed denominators for six named
villages and both sexes, and the whole article is readable at the source. It gives 12 printed
observations of G-6-PD deficiency; 10 of them survive the arithmetic check below and are written
to the ledger, 2 are withheld with the reason printed on every run.

WHAT THE PAPER MEASURED
-----------------------
656 healthy schoolchildren aged 6-13, six rural villages in Pannanikom district, Sakon Nakhon
province, northeast Thailand, surveyed in June 1983. Four villages were over 80 per cent Pootai
(a Thai-family speaking group), two over 80 per cent So (an Austroasiatic group). Deficiency was
detected by the methemoglobin reduction test of Knutsen and Brewer (1966).

**Female rows are not carrier frequencies.** The paper states in its own discussion that the
methemoglobin reduction test "could diagnose approximately 50% of all heterozygous females"
(41.4 heterozygotes expected by Hardy-Weinberg among Pootai females, 20 detected). A female row
here is therefore a *detected deficiency* prevalence and understates the carrier rate. Male rows
are hemizygous and are read directly. This is recorded in every female row's notes.

TWO PRINTED PERCENTAGES DO NOT RECOMPUTE, AND ARE WITHHELD
----------------------------------------------------------
Kha Mint males: printed 8 deficient of 44 examined, printed 18.8 per cent. 8/44 = 18.18.
Na Ta Kang males: printed 6 deficient of 90 examined, printed 8.1 per cent. 6/90 = 6.67.

Both are read unambiguously from the 600 dpi page image, and the paper's own Results text repeats
the range "6.0 to 18.8 in males", so the percentages are the authors' figures and not a scanning
artefact: the counts and the percentages in those two cells cannot both be right, and this file
will not guess which one is. The other ten cells agree to within 0.06 of a percentage point
(largest: Na Ta Kang females 8/78 = 10.26 against a printed 10.2).

THE PAPER'S OWN TOTALS DO NOT RECONCILE
---------------------------------------
Methods: 656 children, 358 boys and 298 girls.
Table 1 columns sum: 349 boys and 331 girls, 680 children.
Table 2 totals: 251 males and 272 females, 523 people.

Three different totals for one sample. Table 2 is not extracted here for that reason: its
denominators cannot be another view of the same 656 children, and its ethnic-group percentages,
although they do recompute (20/207, 19/237, 1/44), would double-count the populations already
counted by village. The village rows are the primary observations and are internally consistent,
so they are the ones carried. Any use of these rows should treat the sample size as approximate.

ROUTES TRIED AND REJECTED, in the order the campaign specifies
--------------------------------------------------------------
1. PMC. No pre-2000 Thai carrier survey is in PMC with usable tables. Five candidate PMIDs
   checked against the Europe PMC record (8629121, 8629122, 3209407, 2449818, 3154122) carry no
   PMCID at all. The one Thai haemoglobinopathy paper that is in PMC, Na-Nakorn and Wasi, Am J Hum
   Genet 1970;22:645 (PMC1706656), is the wrong phenotype (alpha-thalassaemia), and its PMC page
   serves page images only: the HTML carries no article text, and the Europe PMC full-text XML
   endpoint for that record returns HTTP 500.
2. archive.org serial scans. No Thai journal run is in the sim_ collection. The DTIC technical
   report DTIC_AD0884868 (1970) was downloaded and its 1.57 MB OCR text searched: zero occurrences
   of "hemoglobin E", so the Thai population-genetics work unit it advertises is not tabulated
   there.
3. EMHJ. No Thai coverage for this period.
4. WHO IRIS. Already resolved for this band by the campaign's own backlog: reviews and programme
   reports, no surveys.
5. Journal's own site. thaiscience.info, which held the Journal of the Medical Association of
   Thailand back run, is dead: every PDF path now returns a 114-byte redirect stub to a parked
   lander. The SEA Journal of Tropical Medicine and Public Health archive is alive and is what
   produced this paper.

Also checked and empty: the SEA journal's 1995 supplement (vol 26 Suppl 1), which carries the two
most on-target Thai surveys of the decade, "Phitsanulok population: the highest incidence of
hemoglobin E in the northern provinces of Thailand" (pp. 266-270) and "Prevalence of hemoglobin E,
alpha-thalassemia and glucose-6-phosphate dehydrogenase deficiency in 1,000 cord bloods studied in
Bangkok" (pp. 271-274). Issues 1 and 2 of that volume are digitised and their contents pages were
downloaded and read; the supplement is not digitised under any folder name tried, and the Wayback
CDX index for the archive holds no 1995 supplement URL at all.

Usage:
    python scripts/extract_thailand_1984.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "thailand_1970_1999.csv"

SOURCE = (
    "Prasongwatana V, Sriboonlue P, Mularlee N, Prasongwatana J, Sanchaisuriya P, Moonamard S, "
    "Saowakontha S. G-6-PD deficiency in the Pootai and the So communities in northeast Thailand. "
    "Southeast Asian J Trop Med Public Health. 1984;15(1):112-114."
)
LINK = "https://www.tm.mahidol.ac.th/seameo/1984-15-1/1984-15-1-112.pdf"
YEAR = 1984
TABLE = "Table 1"
PAGE = "112"
COUNTRY = "Thailand"
PHENOTYPE = "G6PD deficiency"

VERIFICATION = (
    "VERIFIED: read from the 600 dpi page image of page 112 (PDF page 1) on 2026-12-02; the OCR "
    "text layer of the same scan agrees cell for cell on all ten rows carried; the printed "
    "percentage recomputes from the printed counts within 0.06 points"
)
VERIFICATION_WITHHELD = (
    "READ FROM THE PAGE IMAGE, NOT CARRIED: counts and printed percentage in this cell cannot both "
    "be right, and the file will not choose between them"
)

# The paper's own totals, for the integrity note printed on every run.
METHODS_TOTAL = (656, 358, 298)  # children, boys, girls
TABLE_TWO_TOTAL = (523, 251, 272)  # people, males, females

# Words for the population column, keyed by the ethnic majority printed in the table.
ETHNIC_POPULATION = {
    "Pootai": (
        "Healthy schoolchildren aged 6-13 years in a village with a Pootai majority (over 80 per "
        "cent); Pootai speak a Thai-family dialect"
    ),
    "So": (
        "Healthy schoolchildren aged 6-13 years in a village with a So majority (over 80 per "
        "cent); So speak an Austroasiatic language close to Khmer"
    ),
}

SEX_NOTE = {
    "male": (
        "Hemizygous males, so this is a direct deficiency prevalence. "
    ),
    "female": (
        "Females tested by methemoglobin reduction, which the paper states detects only about half "
        "of heterozygotes (41.4 expected among Pootai females, 20 found), so this is a detected "
        "deficiency prevalence and understates the carrier rate. "
    ),
}

TOTALS_NOTE = (
    "Source totals do not reconcile: Methods give 656 children (358 boys, 298 girls), the Table 1 "
    "columns sum to 680 (349 boys, 331 girls), and Table 2 totals 523 (251 males, 272 females); "
    "treat the sample size as approximate. "
)

# One tuple per printed cell of Table 1, exactly as printed:
# (village, ethnic majority, sex, n_examined, n_affected, pct_printed)
OBSERVATIONS = [
    ("Kha Mint", "Pootai", "male", 44, 8, 18.8),
    ("Kha Mint", "Pootai", "female", 54, 8, 14.8),
    ("Tha Song Korn", "Pootai", "male", 50, 4, 8.0),
    ("Tha Song Korn", "Pootai", "female", 69, 8, 11.6),
    ("Na Ta Kang", "Pootai", "male", 90, 6, 8.1),
    ("Na Ta Kang", "Pootai", "female", 78, 8, 10.2),
    ("Bha Thong", "Pootai", "male", 83, 5, 6.0),
    ("Bha Thong", "Pootai", "female", 59, 2, 3.4),
    ("Hin Tag", "So", "male", 28, 2, 7.1),
    ("Hin Tag", "So", "female", 32, 2, 6.2),
    ("Come Whae", "So", "male", 54, 4, 7.4),
    ("Come Whae", "So", "female", 39, 1, 2.6),
]

TOLERANCE = 0.10  # percentage points; covers truncation such as 8/78 = 10.26 against a printed 10.2

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined",
    "n_affected", "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())


def recompute(n_affected: int, n_examined: int) -> float:
    return n_affected / n_examined * 100.0


def agrees(n_affected: int, n_examined: int, pct_printed: float) -> bool:
    return abs(recompute(n_affected, n_examined) - pct_printed) <= TOLERANCE


def build_rows() -> list[dict]:
    rows = []
    for village, ethnic, sex, examined, affected, pct in OBSERVATIONS:
        if not agrees(affected, examined, pct):
            continue  # withheld: see the printed report
        rows.append({
            "row_id": f"TH-{YEAR}-{slug(village)}-G6PD-{sex[0].upper()}",
            "country": COUNTRY,
            "place": (
                f"{village} village, Pannanikom district, Sakon Nakhon province, northeast Thailand"
            ),
            "population": ETHNIC_POPULATION[ethnic],
            "sex": sex,
            "year": YEAR,
            "phenotype": PHENOTYPE,
            "n_examined": examined,
            "n_affected": affected,
            "pct_printed": f"{pct:.1f}",
            "table": TABLE,
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": (
                f"{ethnic} village. Surveyed June 1983, published 1984. "
                + SEX_NOTE[sex]
                + TOTALS_NOTE
                + "Methemoglobin reduction test (Knutsen and Brewer 1966)."
            ),
        })
    return rows


def write_csv(rows: list[dict]) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def check_csv() -> int:
    """Re-read the written file and recompute every percentage from its own counts."""
    print("PERCENTAGE CHECK, recomputed from the counts in the written CSV")
    failures = 0
    with OUT.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            examined = int(row["n_examined"])
            affected = int(row["n_affected"])
            printed = float(row["pct_printed"])
            computed = recompute(affected, examined)
            delta = abs(computed - printed)
            verdict = "ok" if delta <= TOLERANCE else "MISMATCH"
            if verdict == "MISMATCH":
                failures += 1
            print(
                f"  {verdict:<8} {row['row_id']:<30} "
                f"{affected:>3}/{examined:<4} = {computed:>6.2f}   printed {printed:>5.1f}   "
                f"delta {delta:.3f}"
            )
    print()
    if failures:
        print(f"MISMATCH: {failures} row(s) do not recompute from their own counts")
    else:
        print(f"All rows recompute from their own counts (tolerance {TOLERANCE} points).")
    return failures


def report_observations() -> None:
    """Show all twelve printed cells and say which were carried and which were withheld."""
    print("TABLE 1 AS PRINTED, page 112, every printed cell")
    withheld = 0
    for village, ethnic, sex, examined, affected, pct in OBSERVATIONS:
        computed = recompute(affected, examined)
        delta = abs(computed - pct)
        if delta <= TOLERANCE:
            state = "carried"
        else:
            state = "WITHHELD"
            withheld += 1
        print(
            f"  {state:<9} {village:<14} {ethnic:<7} {sex:<6} "
            f"{affected:>3}/{examined:<4} = {computed:>6.2f}   printed {pct:>5.1f}   delta {delta:.3f}"
        )
    print()
    if withheld:
        print(f"{withheld} printed cell(s) withheld: {VERIFICATION_WITHHELD}.")
    else:
        print("No printed cell was withheld.")


def report_integrity() -> None:
    print()
    print("SOURCE INTEGRITY, checked every run")
    boys = sum(e for _, _, s, e, _, _ in OBSERVATIONS if s == "male")
    girls = sum(e for _, _, s, e, _, _ in OBSERVATIONS if s == "female")
    boys_def = sum(a for _, _, s, _, a, _ in OBSERVATIONS if s == "male")
    girls_def = sum(a for _, _, s, _, a, _ in OBSERVATIONS if s == "female")
    print(f"  Table 1 columns sum to {boys} boys and {girls} girls, {boys + girls} children")
    print(f"  Table 1 deficiencies sum to {boys_def} males and {girls_def} females")
    print(f"  Methods state {METHODS_TOTAL[1]} boys, {METHODS_TOTAL[2]} girls, {METHODS_TOTAL[0]} children")
    print(f"  Table 2 totals {TABLE_TWO_TOTAL[1]} males, {TABLE_TWO_TOTAL[2]} females, {TABLE_TWO_TOTAL[0]} people")
    print("  Three different totals for one sample: recorded in the notes, not corrected here.")


def main() -> int:
    rows = build_rows()
    write_csv(rows)
    print(f"{len(rows)} rows written to {OUT}")
    print(f"source: {SOURCE}")
    print(f"link:   {LINK}")
    print()
    report_observations()
    report_integrity()
    print()
    failures = check_csv()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
