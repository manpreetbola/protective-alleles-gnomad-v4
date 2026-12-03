#!/usr/bin/env python3
"""extract_cyprus_198x: the Cyprus carrier counts that exist in print, 1973-1999.

Two papers, both read from their page images on 2026-12-02, carry a printed count of people examined
beside a printed count of carriers for this island in this window. Every other Cyprus paper reachable
in the window is a molecular or clinical series, an alpha-thalassaemia study, or a programme narrative
with no denominator, and those are recorded below as doors rather than harvested as rows.

SOURCE 1. Ashiotis TH, Zachariadis Z, Sofroniadou K, Loukopoulos D, Stamatoyannopoulos G.
"Thalassaemia in Cyprus." British Medical Journal, 1973, 2(5857): 38-42.
PMID 4695698, PMCID PMC1588975, DOI 10.1136/bmj.2.5857.38.

This is the frequency survey the programme was built on, and the earliest paper this lane could reach
inside the window that prints both a denominator and a carrier count for the island. Read from the
300 dpi page image of journal page 39, the block headed "Results - Adult Greeks", where the numbers
sit in the running text and not in a table. The PMC text layer of the same page agreed with the image
word for word; the image remains the authority.

    "Of the 326 recruits 49 were considered to be carriers of beta-thalassaemia ... Thus in this
     population sample the frequency of the high A2 type of beta-thalassaemia was 15.0%."
    "Finally, in this population sample there was one subject to sickle-cell trait and a second who
     had small quantities of a haemoglobin with slow electrophoretic migration."

The HbS row carries the paper's printed counts (326 examined, 1 carrier) but no printed percentage:
the source prints a count, so pct_printed in that row is recomputed from the counts and flagged.

What the paper also prints, and why it is not in this file: 176 Greek newborn infants, 21 with raised
Hb Bart's, split 10 (about 1%) and 11 (4-6%) between alpha-thalassaemia-2 and alpha-thalassaemia-1
trait, printed as 5.7% and 6.3%. Those are alpha-thalassaemia carriers. The ledger's row definition
covers beta-thalassaemia trait, HbE trait, HbS trait and G6PD deficiency, so the alpha counts stay out
of the CSV and are recorded here instead. Table I's footnote figures (11.4% and 10.8% heterozygote
frequency) are back-calculated from hospital births, not counts of people examined, so they are not
rows either.

SOURCE 2. Cin S, Akar N, Arcasoy A, Dedeoglu S, Cavdar AO. "Prevalence of Thalassemia and G6PD
Deficiency in North Cyprus." Acta Haematologica, 1984, 71(1): 69-70. PMID 6419531,
DOI 10.1159/000206518.

A two-page correspondence from the Ankara Medical School paediatric haematology unit, accepted
28 July 1983, screening Turkish Cypriots in the north of the island. Read from the 300 dpi page
image of page 69. The PDF was reached through the Wayback Machine's 2018 capture of Karger's
PDF endpoint, because karger.com answers 403 to scripted requests.

    "We screened 1,365 apparently healthy subjects among Turkish Cypriots in North Cyprus with
     cellulose acetate electrophoresis. 197 (14.4%) were found to carry beta-thalassemia, the high
     HbA2 type being the most common type."
    "In our study, we screened 250 healthy Turkish Cypriots of whom 31 (12.4%) were G6PD-deficient."

The paper does not say whether the 250 G6PD-screened people are drawn from the 1,365, so the two
rows are kept separate rather than summed. It also prints 4 cases of Hb H disease among 1,365
(0.28%) and 15 Hb Lepore traits in five families: neither is a carrier frequency for the four
phenotypes this ledger counts.

THE DOORS THAT DID NOT OPEN, recorded so the next session does not re-walk them:

1. Angastiniotis MA, Hadjiminas MG. "Prevention of thalassaemia in Cyprus." Lancet 1981;1:369-371.
   PMID 6109998. This is the programme's own first report and the paper the lane was aimed at.
   Tried, in order: PMC (the Europe PMC record carries no PMCID), Europe PMC /fullTextXML (not
   applicable without a PMCID), archive.org (advanced search for title:(Lancet) AND year:1981
   returns one item, the volume index "The Lancet January-December 1981: Vol 1-2 Index", and the
   metadata for sim_lancet_1981-02-14_1_8216 is empty), thelancet.com (HTTP 403 on the fulltext,
   abstract and showPdf URLs alike), Semantic Scholar (reports the paper CLOSED with no open-access
   PDF), Wayback CDX (only a 2012 capture of the abstract page, no PDF).
   Its abstract in Europe PMC prints homozygote births against expected births, not carrier counts.
   It is not a row source until someone opens the print.
2. Angastiniotis M, Kyriakidou S, Hadjiminas M. "The Cyprus Thalassemia Control Program." Birth
   Defects Orig Artic Ser. 1988;23(5B):417-432. PMID 3390571. No PMC record, no open copy found;
   Birth Defects Original Article Series is a book series with no digital back file located.
3. Angastiniotis M, Kyriakidou S, Hadjiminas M. "How thalassaemia was controlled in Cyprus."
   World Health Forum 1986;7(3):291-297. WHO IRIS handle 10665/47620 (metadata only, no bundles);
   the French edition of the same article is handle 10665/48031 and its OCR was read in full.
   It is a programme narrative: its four tables are the phases of the programme, homozygote births
   1974-1984, the reasons for affected births 1978-1980, and the 1984 cost comparison. The only
   denominator it prints is 14,430 people examined in 1984, in a cost table, with no carrier count
   beside it, and the carrier frequency appears as "one Cypriot in 7" with no denominator. No row.
4. Hadjiminas M, Zachariadis Z, Stamatoyannopoulos G. "Alpha-thalassaemia in Cyprus." J Med Genet.
   1979;16:363-365. PMID 513081, PMCID PMC1012610. 1200 Greek and 132 Turkish Cypriot newborns,
   12.4% and 6.8% with raised Hb Bart's. Alpha-thalassaemia, so outside the row definition.
5. Kattamis C, Haidas S, Metaxotou-Mavromati A, Matsaniotis N. "Beta-thalassaemia, G-6-PD
   deficiency, and atypical cholinesterase in Cyprus." Br Med J. 1972;3:470-471. PMID 5069231,
   PMCID PMC1786016. Free and readable, and its subject is exactly this lane's two traits, but it
   was published in 1972, before the window this file covers. Left as a lead, not a row.
6. "The molecular spectrum and distribution of haemoglobinopathies in Cyprus" (Sci Rep 2016) is
   already logged elsewhere in the campaign as a no-extract: its carriers were referred for
   genotyping on abnormal indices, so it has no population denominator.

Usage:
    python scripts/extract_cyprus_198x.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "cyprus_1973_1999.csv"

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined",
    "n_affected", "pct_printed", "table", "source", "link", "verification", "notes",
]

ASHIOTIS_SOURCE = (
    "Ashiotis TH, Zachariadis Z, Sofroniadou K, Loukopoulos D, Stamatoyannopoulos G. Thalassaemia "
    "in Cyprus. Br Med J. 1973;2(5857):38-42. PMID 4695698."
)
ASHIOTIS_LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC1588975/"
ASHIOTIS_VERIFICATION = (
    "VERIFIED: read from the 300 dpi page image of British Medical Journal page 39 (the Results "
    "section headed 'Adult Greeks') on 2026-12-02; the PMC text layer of the same page agreed word "
    "for word, and the image was the authority"
)
ASHIOTIS_PLACE = "Cyprus, island-wide (National Guard recruits of Greek origin)"
ASHIOTIS_POPULATION = (
    "326 recruits of the National Guard, persons of Greek origin, examined as an unselected "
    "population sample for thalassaemia trait"
)

CIN_SOURCE = (
    "Cin S, Akar N, Arcasoy A, Dedeoglu S, Cavdar AO. Prevalence of Thalassemia and G6PD Deficiency "
    "in North Cyprus. Acta Haematol. 1984;71(1):69-70. PMID 6419531. doi:10.1159/000206518."
)
CIN_LINK = "https://doi.org/10.1159/000206518"
CIN_VERIFICATION = (
    "VERIFIED: read from the 300 dpi page image of Acta Haematologica page 69 on 2026-12-02; the "
    "PDF was retrieved from the Wayback Machine capture of 2018-07-24 of "
    "https://www.karger.com/Article/Pdf/206518 because karger.com answers 403 to scripted requests, "
    "and its text layer agreed with the image"
)
CIN_PLACE = "North Cyprus (Turkish Cypriot community)"
CIN_POPULATION = (
    "1,365 apparently healthy Turkish Cypriots in North Cyprus, screened by cellulose acetate "
    "electrophoresis"
)

ROWS = [
    {
        "row_id": "CY-1973-RECRUITS-BTT",
        "country": "Cyprus",
        "place": ASHIOTIS_PLACE,
        "population": ASHIOTIS_POPULATION,
        "sex": "not stated in the source",
        "year": 1973,
        "phenotype": "beta-thalassaemia trait",
        "n_examined": 326,
        "n_affected": 49,
        "pct_printed": 15.0,
        "table": "no table; running text, Results, 'Adult Greeks', p. 39",
        "source": ASHIOTIS_SOURCE,
        "link": ASHIOTIS_LINK,
        "verification": ASHIOTIS_VERIFICATION,
        "notes": (
            "the paper's printed figure is 15.0%, for carriers of the high A2 type of "
            "beta-thalassaemia; it does not print the year the recruits were sampled, so the year "
            "here is the publication year (7 April 1973)"
        ),
    },
    {
        "row_id": "CY-1973-RECRUITS-HBS",
        "country": "Cyprus",
        "place": ASHIOTIS_PLACE,
        "population": ASHIOTIS_POPULATION,
        "sex": "not stated in the source",
        "year": 1973,
        "phenotype": "HbS trait",
        "n_examined": 326,
        "n_affected": 1,
        "pct_printed": 0.31,
        "table": "no table; running text, Results, 'Adult Greeks', p. 39",
        "source": ASHIOTIS_SOURCE,
        "link": ASHIOTIS_LINK,
        "verification": ASHIOTIS_VERIFICATION,
        "notes": (
            "the source prints the counts only ('one subject to sickle-cell trait' among the 326 "
            "recruits) and prints no percentage; the 0.31% in pct_printed is recomputed from 1/326, "
            "not a printed figure, and the script says so on every run"
        ),
    },
    {
        "row_id": "CY-1984-NORTHCYPRUS-BTT",
        "country": "Cyprus",
        "place": CIN_PLACE,
        "population": CIN_POPULATION,
        "sex": "not stated in the source",
        "year": 1984,
        "phenotype": "beta-thalassaemia trait",
        "n_examined": 1365,
        "n_affected": 197,
        "pct_printed": 14.4,
        "table": "no table; running text, p. 69",
        "source": CIN_SOURCE,
        "link": CIN_LINK,
        "verification": CIN_VERIFICATION,
        "notes": (
            "the paper's printed figure is 14.4%; accepted 28 July 1983, published 1984. It contrasts "
            "its own 1,365 healthy subjects with the 13 to 21% figures then in the literature for "
            "Turkish Cypriots, which it says rested on hospital data or crude estimations"
        ),
    },
    {
        "row_id": "CY-1984-NORTHCYPRUS-G6PD",
        "country": "Cyprus",
        "place": CIN_PLACE,
        "population": (
            "250 healthy Turkish Cypriots in North Cyprus, screened for G6PD deficiency"
        ),
        "sex": "not stated in the source",
        "year": 1984,
        "phenotype": "G6PD deficiency",
        "n_examined": 250,
        "n_affected": 31,
        "pct_printed": 12.4,
        "table": "no table; running text, p. 69",
        "source": CIN_SOURCE,
        "link": CIN_LINK,
        "verification": CIN_VERIFICATION,
        "notes": (
            "the paper's printed figure is 12.4%; it does not say whether these 250 people are part "
            "of the 1,365 screened for thalassaemia, so the two rows are separate and must not be added"
        ),
    },
]


def decimals(value: float) -> int:
    text = repr(float(value))
    return len(text.split(".")[1]) if "." in text else 0


def check_rows(rows: list[dict]) -> int:
    """Print the recompute check for every row and return the number that fail."""
    print("percentage check: every pct_printed recomputed from its own counts")
    failures = 0
    for row in rows:
        examined = int(row["n_examined"])
        affected = int(row["n_affected"])
        printed = row["pct_printed"]
        computed = affected / examined * 100
        places = decimals(printed)
        same = abs(round(computed, places) - float(printed)) < 1e-9
        mark = "ok" if same else "MISMATCH"
        print(
            f"  {row['row_id']:<28} {affected:>4}/{examined:<5} = {computed:>8.4f}%  "
            f"printed {printed:>6}  {mark}"
        )
        if not same:
            failures += 1
        if row["row_id"] == "CY-1973-RECRUITS-HBS":
            print(
                "      note: the source prints no percentage for this row; 0.31 is recomputed "
                "from the counts, so this check confirms arithmetic and not a printed figure"
            )
    return failures


def main() -> int:
    rows = ROWS
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    failures = check_rows(rows)
    print()
    years = sorted({int(row["year"]) for row in rows})
    print(f"years covered by this file: {years[0]}-{years[-1]}")
    print("papers extracted: 2 (Ashiotis 1973; Cin 1984)")
    if failures:
        print("MISMATCH")
        return 1
    print("all rows recompute: no MISMATCH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
