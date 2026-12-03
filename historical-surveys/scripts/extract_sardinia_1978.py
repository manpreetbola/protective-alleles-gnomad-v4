#!/usr/bin/env python3
"""extract_sardinia_1978: the province table of Cao et al. 1978 into ledger rows.

Source: A. Cao, R. Galanello, M. Furbetta, P. P. Muroni, L. Garbato, C. Rosatelli, M. T. Scalas,
M. Addis, R. Ruggeri, L. Maccioni and M. A. Melis, "Thalassaemia types and their incidence in
Sardinia", Journal of Medical Genetics 1978;15(6):443-447, table on page 445. PMID 745215,
PMCID PMC1013759, doi:10.1136/jmg.15.6.443.

Why this paper: the 1970-1999 band of the ledger held 12 rows, all Bulgarian, before this file.
This is a Sardinian population survey that prints, for three province groups, the number of
subjects examined and the number of carriers of each thalassaemia phenotype. It is the per-province
carrier table the band was missing.

READING ROUTE, and why the table needed care
--------------------------------------------
The PMC article page carries the abstract only; the article body is a page scan. The PMC PDF
endpoint (and the legacy ncbi.nlm.nih.gov path) serves a proof-of-work challenge page, and
europepmc.org/backend/ptpmcrender.fcgi returns HTTP 403 for this id, so the PDF was not used.
Europe PMC `/fullTextXML` returns HTTP 500 for this id, which the campaign already records as the
behaviour for older PMC ids. The page images the article page itself displays are served from
cdn.ncbi.nlm.nih.gov with no gate, and those are what was read: five JPEGs of pages 443-447 at
816x1142, page 445 pinned below by sha256.

The table is printed with its numbers on a line ABOVE their row labels, so a naive reading assigns
every count to the wrong phenotype. Three independent checks fix the alignment, and the script runs
all three on every run:

  1. Each printed percentage recomputes from the counts on its own line and that province's
     denominator (12.9 from 310/2400, and so on down the column).
  2. The first line of numbers has no row label and is the total of abnormal subjects: in every
     province the phenotype counts below it sum to it exactly (482 = 310+160+3+6+2+1; 94 = 54+39+1;
     54 = 34+19+1).
  3. The pooled rates over the three provinces reproduce the abstract's own sentence: 398/3153 =
     12.62% for beta ("about 12.6%") and 218/3153 = 6.91% for alpha ("6.9%").

The Results paragraph on p. 445 also states 12.9% beta and 6.6% alpha for Cagliari and Oristano. The
12.9% agrees with the table (310/2400). The 6.6% does not: the table prints 6.7 for 160/2400 =
6.67%. The table value is what is recorded and the disagreement is written into the row's notes, per
the campaign rule that a paper's internal disagreements are recorded and not silently corrected.

WHAT IS AND IS NOT IN THE CSV
-----------------------------
The ledger's four phenotypes are beta-thalassaemia trait, HbE trait, HbS trait and G6PD deficiency.
This table also prints alpha-thalassaemia, delta-beta-zero-thalassaemia, HPFH and Hb J Sardegna
counts; those are transcribed into FULL_TABLE below and used by the checks, but they are outside the
ledger's phenotype list and are not written as rows.

Usage:
    python scripts/extract_sardinia_1978.py
    python scripts/extract_sardinia_1978.py --out <csv> --pages <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "sardinia_1970_1999.csv"
PAGES = pathlib.Path(r"C:\Users\Bola\vault\research\corpus\pdf\cao1978_pages")
PAGE_445 = "jmedgene00301-0037.png"
PAGE_445_SHA256 = "df13e39dbe155054aa896b63fb55987dee655b685fb658b556442615c77c30fe"

SOURCE = (
    "Cao A, Galanello R, Furbetta M, Muroni PP, Garbato L, Rosatelli C, Scalas MT, Addis M, "
    "Ruggeri R, Maccioni L, Melis MA. Thalassaemia types and their incidence in Sardinia. "
    "J Med Genet. 1978;15(6):443-447. doi:10.1136/jmg.15.6.443."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC1013759/"
TABLE = (
    "Table, p. 445: Incidence of thalassaemia syndromes and hereditary haemoglobinopathies in "
    "Sardinia (the table carries the word 'Table' and no number)"
)
POPULATION = (
    "Volunteers aged 14 to 45 of Sardinian extraction, in a thalassaemia screening programme "
    "sponsored by the trade unions; parents and other relatives of people with beta-thalassaemia "
    "major were excluded from the frequency calculation (p. 443)"
)

# The table as printed, transcribed row by row, with the label-to-number alignment argued above.
# Each phenotype entry is (abnormal subjects, percentage as printed with a leading one-decimal digit).
# 'total' is the unlabelled first line, which is what the phenotype rows below it sum to.
FULL_TABLE = {
    "Cagliari and Oristano provinces": {
        "examined": 2400,
        "total": (482, 20.1),
        "beta-thalassaemia heterozygotes": (310, 12.9),
        "alpha-thalassaemia heterozygotes": (160, 6.7),   # Results text prints 6.6; see notes
        "delta-beta-zero-thalassaemia heterozygotes": (3, 0.12),
        "heterocellular HPFH heterozygotes": (6, 0.25),
        "Hb J Sardegna carriers": (2, 0.08),
        "sickle-cell trait": (1, 0.04),
        "Hb H disease": None,
    },
    "Nuoro province": {
        "examined": 459,
        "total": (94, 20.5),
        "beta-thalassaemia heterozygotes": (54, 11.8),
        "alpha-thalassaemia heterozygotes": (39, 8.5),
        "delta-beta-zero-thalassaemia heterozygotes": None,
        "heterocellular HPFH heterozygotes": None,
        "Hb J Sardegna carriers": None,
        "sickle-cell trait": None,
        "Hb H disease": (1, 0.2),
    },
    "Sassari province": {
        "examined": 294,
        "total": (54, 18.4),
        "beta-thalassaemia heterozygotes": (34, 11.6),
        "alpha-thalassaemia heterozygotes": (19, 6.5),
        "delta-beta-zero-thalassaemia heterozygotes": None,
        "heterocellular HPFH heterozygotes": None,
        "Hb J Sardegna carriers": (1, 0.3),
        "sickle-cell trait": None,
        "Hb H disease": None,
    },
}

PHENOTYPES = [
    "beta-thalassaemia heterozygotes",
    "alpha-thalassaemia heterozygotes",
    "delta-beta-zero-thalassaemia heterozygotes",
    "heterocellular HPFH heterozygotes",
    "Hb J Sardegna carriers",
    "sickle-cell trait",
    "Hb H disease",
]

# The pooled sentence in the abstract, which the table has to reproduce.
ABSTRACT_POOLED = {"beta": ("about 12.6%", 12.6), "alpha": ("6.9%", 6.9)}

PROVINCE_SLUG = {
    "Cagliari and Oristano provinces": "CAGLIARI-ORISTANO",
    "Nuoro province": "NUORO",
    "Sassari province": "SASSARI",
}
PROVINCE_PLACE = {
    "Cagliari and Oristano provinces": "Cagliari and Oristano provinces, southern Sardinia",
    "Nuoro province": "Nuoro province, central Sardinia",
    "Sassari province": "Sassari province, northern Sardinia",
}

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined",
    "n_affected", "pct_printed", "table", "source", "link", "verification", "notes",
]

VERIFICATION = (
    "VERIFIED: read on 2026-12-02 from the scanned page image of p. 445 of PMC1013759, served "
    "ungated from cdn.ncbi.nlm.nih.gov; the page file is pinned at sha256 " + PAGE_445_SHA256 +
    ". The PMC PDF endpoint serves a SHA-256 proof-of-work challenge and "
    "europepmc.org/backend/ptpmcrender.fcgi returns 403, so no PDF text layer was used; Europe PMC "
    "fullTextXML returns HTTP 500 for this id. The printed percentage recomputes from this row's own "
    "counts; the phenotype rows of each province sum exactly to that province's unlabelled total "
    "line (482, 94, 54); and the pooled beta and alpha rates reproduce the abstract's 12.6% and "
    "6.9%. Deliberately NOT corrected: the Results paragraph prints 6.6% where the table prints 6.7%."
)

COMMON_NOTES = (
    "Percentage printed with a middle dot; stored here as a decimal point. The survey period is not "
    "printed, so 1978 is the publication year (received 4 January 1978), not the collection year. "
    "The table prints the numbers one line above their row labels; the alignment is fixed by the "
    "column arithmetic, by the phenotype rows summing to the unlabelled total line, and by the "
    "pooled rates matching the abstract. The sampling was voluntary and the paper itself states it "
    "was not strictly random, so this is a screened-volunteer prevalence, not a random-population one."
)


def build_rows() -> list[dict]:
    rows = []
    for province, cells in FULL_TABLE.items():
        if province == "Cagliari and Oristano provinces":
            extra = (
                " The same table prints alpha-thalassaemia (160, 6.7), delta-beta-zero (3, 0.12), "
                "HPFH (6, 0.25) and Hb J Sardegna (2, 0.08) for this group; none of those is one of "
                "the ledger's four phenotypes. The Results paragraph also prints 6.6% for the alpha "
                "trait where the table prints 6.7% (160/2400 = 6.67%); the table value is recorded "
                "and the disagreement is left standing."
            )
        elif province == "Nuoro province":
            extra = (
                " The same table prints alpha-thalassaemia (39, 8.5) and one Hb H disease case for "
                "this province; neither is one of the ledger's four phenotypes. The paper notes the "
                "higher alpha-thalassaemia rate here than in the south."
            )
        else:
            extra = (
                " The same table prints alpha-thalassaemia (19, 6.5) and one Hb J Sardegna carrier "
                "for this province; neither is one of the ledger's four phenotypes."
            )

        examined = cells["examined"]
        rows.append({
            "row_id": f"IT-1978-{PROVINCE_SLUG[province]}-BTT",
            "country": "Italy",
            "place": PROVINCE_PLACE[province],
            "population": POPULATION,
            "sex": "not stated",
            "year": "1978",
            "phenotype": "beta-thalassaemia trait",
            "n_examined": str(examined),
            "n_affected": str(cells["beta-thalassaemia heterozygotes"][0]),
            "pct_printed": str(cells["beta-thalassaemia heterozygotes"][1]),
            "table": TABLE,
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": COMMON_NOTES + extra,
        })

    sickle = FULL_TABLE["Cagliari and Oristano provinces"]["sickle-cell trait"]
    rows.append({
        "row_id": "IT-1978-CAGLIARI-ORISTANO-HBS",
        "country": "Italy",
        "place": PROVINCE_PLACE["Cagliari and Oristano provinces"],
        "population": POPULATION,
        "sex": "not stated",
        "year": "1978",
        "phenotype": "sickle-cell trait",
        "n_examined": "2400",
        "n_affected": str(sickle[0]),
        "pct_printed": str(sickle[1]),
        "table": TABLE,
        "source": SOURCE,
        "link": LINK,
        "verification": VERIFICATION,
        "notes": (
            COMMON_NOTES + " A printed count of one sickle-cell trait in 2400, not evidence of an "
            "autochthonous Sardinian HbS frequency: the discussion on p. 446 states that one of the "
            "carrier's grandparents was of Turkish extraction, and the paper reads the finding as "
            "confirming the absence of the sickle-cell trait in the Sardinian population. The other "
            "two provinces print no sickle-cell trait."
        ),
    })
    return rows


def pct(affected: int, examined: int) -> float:
    return affected / examined * 100


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--pages", default=str(PAGES))
    args = parser.parse_args()

    print("source  " + SOURCE)
    print("link    " + LINK)
    print()

    # 0. the page the table was read from, if it is still on disk and unchanged
    page = pathlib.Path(args.pages) / PAGE_445
    if page.is_file():
        digest = hashlib.sha256(page.read_bytes()).hexdigest()
        if digest == PAGE_445_SHA256:
            print(f"page image      {PAGE_445} sha256 matches the pinned value")
        else:
            print(f"page image      {PAGE_445} sha256 DOES NOT MATCH the pinned value")
            print(f"                pinned  {PAGE_445_SHA256}")
            print(f"                on disk {digest}")
    else:
        print(f"page image      {PAGE_445} not on disk at {page}; checks below still run")
    print()

    # 1. the transcription, and every printed percentage against its own counts
    print("table as transcribed (examined / abnormal / printed %)")
    failures = 0
    for province, cells in FULL_TABLE.items():
        examined = cells["examined"]
        total_n, total_p = cells["total"]
        print(f"  {province} (examined {examined})")
        print(f"    {'total of abnormal subjects':<44} {total_n:>5} {total_p:>6}")
        for phenotype in PHENOTYPES:
            cell = cells[phenotype]
            if cell is None:
                print(f"    {phenotype:<44} {'-':>5} {'-':>6}")
                continue
            affected, printed = cell
            calc = pct(affected, examined)
            ok = abs(calc - printed) <= 0.05
            mark = "PASS" if ok else "MISMATCH"
            print(f"    {phenotype:<44} {affected:>5} {printed:>6}   {calc:6.2f}  {mark}")
            if not ok:
                failures += 1
    print()

    # 2. the phenotype rows sum to the unlabelled total line, in every province
    print("row sums against the unlabelled total line")
    for province, cells in FULL_TABLE.items():
        subtotal = sum(cells[p][0] for p in PHENOTYPES if cells[p] is not None)
        total_n, total_p = cells["total"]
        ok = subtotal == total_n
        print(f"  {province:<32} sum {subtotal:>5}  printed total {total_n:>5}  "
              f"{'PASS' if ok else 'MISMATCH'}")
        if not ok:
            failures += 1
        calc = pct(total_n, cells["examined"])
        ok = abs(calc - total_p) <= 0.05
        print(f"  {'':<32} {total_n}/{cells['examined']} = {calc:.2f}  printed {total_p:g}  "
              f"{'PASS' if ok else 'MISMATCH'}")
        if not ok:
            failures += 1
    print()

    # 3. the pooled rates against the abstract's own sentence
    print("pooled rates against the abstract")
    pooled_examined = sum(c["examined"] for c in FULL_TABLE.values())
    for key, phenotype in (("beta", "beta-thalassaemia heterozygotes"),
                           ("alpha", "alpha-thalassaemia heterozygotes")):
        pooled = sum(c[phenotype][0] for c in FULL_TABLE.values())
        calc = pct(pooled, pooled_examined)
        word, printed = ABSTRACT_POOLED[key]
        ok = abs(calc - printed) <= 0.05
        print(f"  {key:<6} {pooled}/{pooled_examined} = {calc:5.2f}  abstract '{word}'  "
              f"{'PASS' if ok else 'MISMATCH'}")
        if not ok:
            failures += 1
    print()

    # 4. the alpha discrepancy, which is recorded rather than corrected
    alpha_n, alpha_p = FULL_TABLE["Cagliari and Oristano provinces"]["alpha-thalassaemia heterozygotes"]
    print("recorded disagreement, not corrected")
    print(f"  Results text, p. 445   alpha-thalassaemia in Cagliari and Oristano printed as 6.6%")
    print(f"  table, p. 445          {alpha_n}/2400 = {pct(alpha_n, 2400):.2f}% printed as {alpha_p:g}%")
    print()

    if failures:
        print(f"MISMATCH: {failures} check(s) failed; no CSV written")
        return 1

    rows = build_rows()
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    import csv

    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"rows written    {len(rows)}  ->  {out}")
    for row in rows:
        print(f"  {row['row_id']:<34} {row['phenotype']:<22} "
              f"{row['n_affected']}/{row['n_examined']} = {row['pct_printed']}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
