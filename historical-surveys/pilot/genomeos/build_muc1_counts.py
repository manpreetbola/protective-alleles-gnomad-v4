"""Every number the MUC1 preprint prints, with where it is printed.

Read from `research/corpus/papers/pajic_2026_muc1.txt` (27 pages, 79,586 characters, extracted with pymupdf
from the medRxiv PDF) and `pajic_2026_muc1_supplement.txt` (28 pages, 27,294 characters).

This file exists because the paper's own data statement says the figure data and analysis code are withheld
until peer review, and the posted supplement contains figures and nothing tabulated. So the only extractable
numbers are the ones in the running text, and there are 21 of them.

Nothing here is derived. `value` is what the text says; `derived_from` records the arithmetic when the text
gave a percentage over a stated count, and that arithmetic is done here so the count can be checked.
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent / "muc1_printed_counts.csv"

COLUMNS = ["id", "quantity", "value", "unit", "population", "printed_where", "derived_from", "notes"]

ROWS = [
    ("MUC1-01", "haplotype-resolved long-read assemblies analysed", 822, "assemblies", "all",
     "Results, first paragraph", "", "the pangenome-wide VNTR call set"),
    ("MUC1-02", "distinct repeat copy-number alleles", 66, "alleles", "all",
     "Results, first paragraph", "", "range 21 to 116 repeats; 11 repeat motifs"),
    ("MUC1-03", "MUC1-short length group", "21-55", "repeats", "definition",
     "Results, first paragraph", "", "short"),
    ("MUC1-04", "MUC1-medium length group", "56-67", "repeats", "definition",
     "Results, first paragraph", "", "medium"),
    ("MUC1-05", "MUC1-long length group", "68-89", "repeats", "definition",
     "Results, first paragraph", "", "long"),
    ("MUC1-06", "MUC1-extreme length group", ">100", "repeats", "definition",
     "Results, first paragraph", "", "extreme"),
    ("MUC1-07", "repeat domain length range", "420-2320", "amino acids", "all",
     "Results, first paragraph", "", "60 nt repeat = 20 aa; 5.5-fold difference"),
    ("MUC1-08", "coding variation outside exon 2", 0, "variants", "all",
     "Results, first paragraph", "", "all coding variation is in the VNTR exon"),
    ("MUC1-09", "amino-acid identity across 44 mammals", 84.2, "per cent", "44 mammals",
     "Results, first paragraph", "", "conservation of the rest of the gene"),
    ("MUC1-10", "1kGP individuals genotyped for VNTR copy number", 2489, "people", "1kGP",
     "Results, Fig. 1d", "", "26 populations"),
    ("MUC1-11", "1kGP haplotypes after genotyping", 4978, "haplotypes", "1kGP",
     "Results, Fig. 1d", "", "two per individual"),
    ("MUC1-12", "MUC1-short frequency, East Asian populations", 76, "per cent of haplotypes", "East Asian",
     "Results, paragraph on 1kGP", "", "regional aggregate, not per population"),
    ("MUC1-13", "MUC1-short frequency, admixed American populations", 67, "per cent of haplotypes",
     "Admixed American", "Results, paragraph on 1kGP", "", "regional aggregate"),
    ("MUC1-14", "MUC1-long frequency, European populations", 41, "per cent of haplotypes", "European",
     "Results, paragraph on 1kGP", "", "regional aggregate"),
    ("MUC1-15", "MUC1-long frequency, African populations", 38, "per cent of haplotypes", "African",
     "Results, paragraph on 1kGP", "", "regional aggregate"),
    ("MUC1-16", "MUC1-extreme frequency, worldwide", 1, "per cent upper bound", "all",
     "Results, paragraph on 1kGP", "", "stated as less than 1 per cent"),
    ("MUC1-17", "linkage r2, rs760077 tagging length group", 0.89, "r2", "all",
     "Results, paragraph on LD", "", "0.93 excluding South Asians"),
    ("MUC1-18", "linkage r2, rs4072037 tagging long and extreme", 0.84, "r2", "all",
     "Results, paragraph on LD", "", ""),
    ("MUC1-19", "gnomAD individuals behind the rs4072037 check", 806593, "people", "gnomAD",
     "Results, paragraph on LD", "", "reported to reproduce the geographic pattern"),
    ("MUC1-20", "HPRC haplotypes in the length-group split", 452, "haplotypes", "HPRC",
     "Fig. 2 legend", "262 + 51 + 134 + 5 = 452", "short 262, medium 51, long 134, extreme 5"),
    ("MUC1-21", "non-human primate VNTR range", "5-33", "repeats", "19 primate species",
     "Results, second section", "", "32 assemblies; humans span 21 to 116"),
    ("MUC1-22", "Tibetans with rs760077-T", 991, "people", "Tibetan",
     "Results, highlander paragraph", "", "frequency 94 per cent"),
    ("MUC1-23", "Andeans with rs760077-T", 426, "people", "Andean",
     "Results, highlander paragraph", "", "frequency 94 per cent"),
    ("MUC1-24", "MUC1-short share of Aymara-Andean haplotypes", 94.4, "per cent of 124 haplotypes",
     "Aymara Andean", "Results, highlander paragraph", "117 / 124 = 94.35",
     "the paper prints the percentage and the haplotype count"),
    ("MUC1-25", "MUC1-short share of Tibetan haplotypes", 97, "per cent of 66 haplotypes", "Tibetan",
     "Results, highlander paragraph", "64 / 66 = 96.97",
     "the paper prints the percentage and the haplotype count"),
    ("MUC1-26", "MUC1-long age in humans, minimum", 45000, "years before present", "humans",
     "Abstract", "", ""),
    ("MUC1-27", "Colla selection coefficient over 5,000 years", 0.048, "s", "Colla Andean",
     "Results, highlander selection", "", "median"),
    ("MUC1-28", "Tibetan selection coefficient over 5,000 years", 0.036, "s", "Tibetan",
     "Results, highlander selection", "", "median"),
    ("MUC1-29", "Maya selection coefficient over 5,000 years", -0.028, "s", "Maya",
     "Results, highlander selection", "", "median, against the short haplotype"),
    ("MUC1-30", "Han Chinese selection coefficient over 5,000 years", -0.027, "s", "CHB",
     "Results, highlander selection", "", "median, against the short haplotype"),
    ("MUC1-31", "SNPs near MUC1 above the genome-wide 99th percentile of PBS", 21, "SNPs", "both highlander groups",
     "Results, highlander selection", "", ""),
]


def main() -> int:
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        writer.writerows(ROWS)
    print(f"{len(ROWS)} printed numbers -> {OUT.name}")

    checked = [r for r in ROWS if r[6]]
    print(f"  {len(checked)} carry an arithmetic check:")
    for row in checked:
        print(f"    {row[0]}  {row[1][:44]:<46}{row[6]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
