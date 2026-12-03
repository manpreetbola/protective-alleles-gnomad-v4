#!/usr/bin/env python3
"""extract_greece_19xx: Greek carrier-frequency rows for the 1970-1999 band.

Two sources, both read on 2026-12-02.

1. Primary: M. Aksoy, A. Kutlar, F. Kutlar, G. Dinçol, S. Erdem and S. Baştesbihçi,
   "Survey on haemoglobin variants, beta thalassaemia, glucose-6-phosphate dehydrogenase
   deficiency, and haptoglobin types in Turks from western Thrace", Journal of Medical
   Genetics 1985;22(4):288-290. PMC1049450, PMID 4045955. Read from the PMC page images
   of pages 288-290, which carry Table 1 (haemoglobin phenotypes, 102 subjects) and the
   G6PD paragraph on page 289.

   Table 1 on page 288 prints: normal 82 (80.4%), sickle cell trait 3 (2.9%),
   heterozygous Hb O Arab 4 (3.9%), heterozygous high A2 beta thalassaemia 11 (10.8%),
   heterozygous normal A2 beta thalassaemia or alpha thalassaemia 2 (2.0%). The counts
   sum to 102 and the printed percentages sum to 100.0.

   Page 289 prints: "The incidence of G6PD deficiency among 60 males was 5%." The
   paper gives the rate and the denominator, not the numerator; 5% of 60 is exactly 3.

2. Supplementary: C. N. Tegos, A. J. Voutsadakis and P. A. Karmas, "Diagnostic strategy
   for thalassemias and other hemoglobinopathies: a program applied to the Hellenic Army
   recruits", Military Medicine 1992;157(4):183-185, PMID 1620378,
   doi:10.1093/milmed/157.4.183. Read from the PubMed abstract only: the full text is
   paywalled and was not opened. The abstract prints 64,814 recruits tested, beta
   thalassaemia at an average incidence of 5.476%, and haemoglobinopathy-S in 352 samples
   (0.543%). The beta-thalassaemia numerator is not printed; 3,549 is the unique integer
   consistent with the printed rate (5.476% of 64,814 = 3,549.1), and the row says so.

Rows whose printed percentage does not recompute from their own counts are reported as
MISMATCH and the script exits non-zero. The Aksoy rows all recompute; the Tegos rows
recompute from the printed denominator and rate.

Usage:
    python scripts/extract_greece_19xx.py
"""
from __future__ import annotations

import csv
import pathlib
from decimal import Decimal

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "greece_1970_1999.csv"

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype",
    "n_examined", "n_affected", "pct_printed", "table", "source", "link",
    "verification", "notes",
]

AKSOY_SOURCE = (
    "Aksoy M, Kutlar A, Kutlar F, Dinçol G, Erdem S, Baştesbihçi S. Survey on "
    "haemoglobin variants, beta thalassaemia, glucose-6-phosphate dehydrogenase "
    "deficiency, and haptoglobin types in Turks from western Thrace. J Med Genet. "
    "1985;22(4):288-290. doi:10.1136/jmg.22.4.288."
)
AKSOY_LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC1049450/"
AKSOY_VERIFICATION = (
    "VERIFIED: read from the PMC page images of J Med Genet 1985;22(4):288-290 "
    "(PMC1049450) on 2026-12-02; Table 1 on page 288 and the G6PD paragraph on page 289 "
    "agree with the values recorded here"
)
AKSOY_POPULATION = (
    "Turks from Western Thrace, Greece: 102 apparently healthy, randomly selected "
    "subjects (60 males, 42 females) aged 13-68 years, mostly from Komotini, Xanthi and "
    "Thessaloniki, including immigrants to Turkey and students in Istanbul"
)
AKSOY_PLACE = "Western Thrace, Greece"

TEGOS_SOURCE = (
    "Tegos CN, Voutsadakis AJ, Karmas PA. Diagnostic strategy for thalassemias and other "
    "hemoglobinopathies: a program applied to the Hellenic Army recruits. Mil Med. "
    "1992;157(4):183-185. doi:10.1093/milmed/157.4.183."
)
TEGOS_LINK = "https://pubmed.ncbi.nlm.nih.gov/1620378/"
TEGOS_VERIFICATION = (
    "PARTIAL: numbers read from the PubMed abstract (PMID 1620378) on 2026-12-02; the "
    "full text was not opened (OUP returned 403; no open copy found through Unpaywall, "
    "OpenAlex, Semantic Scholar, CORE or archive.org)"
)
TEGOS_POPULATION = (
    "Hellenic Army recruits, 20-year-old Greek males: 64,814 recruits, representing "
    "0.651% of the total Greek population and 9.917% of the 20-year-old Greek male "
    "population"
)
TEGOS_PLACE = "Greece (nationwide recruit sample)"

ROWS = [
    {
        "row_id": "GR-1985-WTHRACE-BTHAL",
        "country": "Greece",
        "place": AKSOY_PLACE,
        "population": AKSOY_POPULATION,
        "sex": "both",
        "year": 1985,
        "phenotype": "beta-thalassaemia trait",
        "n_examined": 102,
        "n_affected": 11,
        "pct_printed": "10.8",
        "table": "Table 1",
        "source": AKSOY_SOURCE,
        "link": AKSOY_LINK,
        "verification": AKSOY_VERIFICATION,
        "notes": (
            "Table 1 row 'heterozygous high A2 beta thalassaemia'; 11/102 = 10.78%, "
            "printed 10.8%. Two further subjects with normal-A2 beta thalassaemia or "
            "alpha thalassaemia (2.0%) are not counted because the phenotype is "
            "unresolved. The sample is the Turkish minority of Western Thrace, not the "
            "general Greek population; the survey date is not stated, so the publication "
            "year is used"
        ),
    },
    {
        "row_id": "GR-1985-WTHRACE-HBS",
        "country": "Greece",
        "place": AKSOY_PLACE,
        "population": AKSOY_POPULATION,
        "sex": "both",
        "year": 1985,
        "phenotype": "HbS trait",
        "n_examined": 102,
        "n_affected": 3,
        "pct_printed": "2.9",
        "table": "Table 1",
        "source": AKSOY_SOURCE,
        "link": AKSOY_LINK,
        "verification": AKSOY_VERIFICATION,
        "notes": (
            "Table 1 row 'sickle cell trait'; 3/102 = 2.94%, printed 2.9%. Same sample "
            "and caveats as the beta-thalassaemia row"
        ),
    },
    {
        "row_id": "GR-1985-WTHRACE-G6PD",
        "country": "Greece",
        "place": AKSOY_PLACE,
        "population": (
            "Turks from Western Thrace, Greece: the 60 males of the 102-person sample, "
            "aged 13-68 years"
        ),
        "sex": "male",
        "year": 1985,
        "phenotype": "G6PD deficiency",
        "n_examined": 60,
        "n_affected": 3,
        "pct_printed": "5.0",
        "table": "Text, page 289",
        "source": AKSOY_SOURCE,
        "link": AKSOY_LINK,
        "verification": (
            "VERIFIED: page 289 of PMC1049450 prints 'The incidence of G6PD deficiency "
            "among 60 males was 5%'; the numerator 3 is the exact product of the printed "
            "rate and denominator, not a separately printed count"
        ),
        "notes": (
            "Only the 60 males were tested for G6PD, so the denominator is 60, not 102. "
            "The paper prints the rate and denominator but not the count; 5% of 60 = 3 "
            "exactly. The authors compare this with 0-6% among Turks generally"
        ),
    },
    {
        "row_id": "GR-1992-GREECE-BTHAL",
        "country": "Greece",
        "place": TEGOS_PLACE,
        "population": TEGOS_POPULATION,
        "sex": "male",
        "year": 1992,
        "phenotype": "beta-thalassaemia trait",
        "n_examined": 64814,
        "n_affected": 3549,
        "pct_printed": "5.476",
        "table": "Abstract",
        "source": TEGOS_SOURCE,
        "link": TEGOS_LINK,
        "verification": TEGOS_VERIFICATION,
        "notes": (
            "The abstract prints 'average incidence of 5.476%' and the 64,814 "
            "denominator, but not the carrier count; 3,549 is the unique integer "
            "consistent with the printed rate (5.476% of 64,814 = 3,549.1). Full text "
            "not opened, so no table or regional breakdown was read; the survey dates are "
            "not stated in the abstract, so the publication year is used"
        ),
    },
    {
        "row_id": "GR-1992-GREECE-HBS",
        "country": "Greece",
        "place": TEGOS_PLACE,
        "population": TEGOS_POPULATION,
        "sex": "male",
        "year": 1992,
        "phenotype": "HbS trait",
        "n_examined": 64814,
        "n_affected": 352,
        "pct_printed": "0.543",
        "table": "Abstract",
        "source": TEGOS_SOURCE,
        "link": TEGOS_LINK,
        "verification": TEGOS_VERIFICATION,
        "notes": (
            "The abstract prints 'hemoglobinopathy-S in 352 samples (0.543%)' among "
            "64,814 recruits; count and denominator are printed and the percentage "
            "recomputes. Full text not opened"
        ),
    },
]


def decimals(value: str) -> int:
    exponent = Decimal(value).as_tuple().exponent
    return -exponent if exponent < 0 else 0


def main() -> int:
    print("Greece, 1970-1999 carrier rows: recomputation check")
    print("=" * 78)
    mismatches = 0
    for row in ROWS:
        recomputed = 100.0 * row["n_affected"] / row["n_examined"]
        printed = float(row["pct_printed"])
        tolerance = 0.5 * 10 ** (-decimals(row["pct_printed"])) + 1e-9
        delta = abs(recomputed - printed)
        status = "OK" if delta <= tolerance else "MISMATCH"
        if status == "MISMATCH":
            mismatches += 1
        print(
            f"{row['row_id']:<26} {row['n_affected']:>5} / {row['n_examined']:<6} = "
            f"{recomputed:8.4f}%   printed {row['pct_printed']:<7} "
            f"tol +/-{tolerance:.4f}   {status}"
        )

    # Extra closure check on the Aksoy Table 1 counts, which is the paper's own table.
    aksoy_counts = [82, 3, 4, 11, 2]
    aksoy_pcts = [80.4, 2.9, 3.9, 10.8, 2.0]
    print()
    print("Aksoy 1985 Table 1 closure: counts sum to", sum(aksoy_counts),
          "(printed total 102); printed percentages sum to", round(sum(aksoy_pcts), 1))
    if sum(aksoy_counts) != 102:
        print("MISMATCH: Table 1 counts do not sum to the printed total of 102")
        mismatches += 1
    if abs(sum(aksoy_pcts) - 100.0) > 0.05:
        print("MISMATCH: Table 1 printed percentages do not sum to 100.0")
        mismatches += 1

    # Show the Tegos derivation explicitly so nobody has to trust a silent number.
    print()
    print("Tegos 1992 beta-thalassaemia derivation: 5.476% x 64,814 = "
          f"{0.05476 * 64814:.1f} -> 3,549 carriers; 3,549 / 64,814 = "
          f"{100 * 3549 / 64814:.4f}%")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(ROWS)

    print()
    print(f"{len(ROWS)} rows written to {OUT}")
    print("years covered: 1985 (Aksoy, Western Thrace); 1992 (Tegos, nationwide recruits)")
    if mismatches:
        print(f"MISMATCH: {mismatches} row(s) failed the recomputation check")
        return 1
    print("All rows recompute from their own counts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
