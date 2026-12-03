#!/usr/bin/env python3
"""Extract Table 6 from Bienzle et al. 1985 (Liberia beta-thalassaemia dissertation).

Source: Beta-Thalassaemie und Sichelzell/Beta-Thalassaemie in Liberia (Westafrika).
Inaugural-Dissertation, 1985. archive.org item IA41547201_0072, 92 pages.
Table 6 is on printed page 27, PDF page index 30. The surrounding text is printed page
26, PDF index 29.

Read from the page image at 200 dpi, not from the OCR text, whose columns are scattered.

What the table is: haemoglobin genotype frequencies in per cent for twelve Liberian tribes,
from 1,578 blood samples taken from schoolchildren and teachers in a population-genetic
study. Column AS is footnoted as coming from Bienzle et al. 1983b, a separate publication,
so the five columns are not a partition of 100 and the residual is other genotypes.

The thesis also reports a significant negative Spearman rank correlation between the
A/beta-thal frequency and the Hb AS frequency across tribes (p<0.05), which is the reason
this table is worth having: two malaria-protective alleles trading off against each other
inside one country.
"""
import csv
import os
import sys

# tribe, n examined, AA %, A/beta-thal %, beta-thal/beta-thal %, S/beta-thal %, AS %
ROWS = [
    ("Bassa",   184, 81.0, 12.0, None, None, 7.1),
    ("Grebo",   125, 84.8, 12.0, None, None, 3.2),
    ("Kran",    120, 90.8,  8.3, None, None, 0.8),
    ("Kru",     127, 80.3,  8.7, None, None, 8.7),
    ("Sapo",    132, 84.8, 12.9, 0.8,  None, 0.8),
    ("Gio",     119, 84.9, 10.9, 0.8,  None, 2.5),
    ("Kepelle", 159, 76.1,  7.5, None, None, 14.5),
    ("Loma",    121, 75.2,  2.5, None, None, 19.8),
    ("Mano",    121, 85.1,  9.1, 0.8,  0.8,  2.5),
    ("Vai",     109, 68.8,  9.2, None, 1.8,  18.3),
    ("Gola",    137, 75.2, 10.2, None, None, 10.9),
    ("Kissi",   124, 66.1,  1.6, None, 0.8,  29.0),
]

STATED_TOTAL = 1578
STATED_HET_PCT = 8.9
STATED_HOMOZYGOUS_COUNT = 3
STATED_S_BETA_COUNT = 4

SOURCE = ("Bienzle U et al. Beta-Thalassaemie und Sichelzell/Beta-Thalassaemie in Liberia "
          "(Westafrika). Inaugural-Dissertation, 1985. 92 pp. Table 6, printed page 27.")
LINK = "https://archive.org/details/IA41547201_0072"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "data", "liberia_1985_tribes.csv"))

    failures = []
    recs = []

    total_n = sum(r[1] for r in ROWS)
    if total_n != STATED_TOTAL:
        failures.append(f"tribe sizes sum to {total_n}, the thesis states {STATED_TOTAL}")

    het_counts = 0
    hom_counts = 0
    sbeta_counts = 0
    for tribe, n, aa, het, hom, sbeta, asf in ROWS:
        c_het = round(n * het / 100.0)
        het_counts += c_het
        c_hom = round(n * hom / 100.0) if hom is not None else 0
        hom_counts += c_hom
        c_sbeta = round(n * sbeta / 100.0) if sbeta is not None else 0
        sbeta_counts += c_sbeta

        # a printed percentage must be reproducible from an integer count at that n
        back = c_het / n * 100.0
        if abs(back - het) > 0.45:
            failures.append(f"{tribe}: {het} per cent of {n} does not round-trip ({back:.2f})")

        residual = 100.0 - (aa + het + (hom or 0) + (sbeta or 0) + asf)
        recs.append(dict(tribe=tribe, n_examined=n, pct_AA=aa, pct_A_beta_thal=het,
                         n_A_beta_thal=c_het, pct_beta_thal_homozygous=hom if hom is not None else "",
                         n_beta_thal_homozygous=c_hom, pct_S_beta_thal=sbeta if sbeta is not None else "",
                         n_S_beta_thal=c_sbeta, pct_AS=asf,
                         pct_unaccounted_genotypes=round(residual, 1)))

    pooled = het_counts / total_n * 100.0
    if round(pooled, 1) != STATED_HET_PCT:
        failures.append(f"pooled heterozygote rate {pooled:.2f} does not round to the printed {STATED_HET_PCT}")
    if hom_counts != STATED_HOMOZYGOUS_COUNT:
        failures.append(f"homozygous beta-thal counts sum to {hom_counts}, the text says dreimal")
    if sbeta_counts != STATED_S_BETA_COUNT:
        failures.append(f"S/beta-thal counts sum to {sbeta_counts}, the text says viermal")

    print(f"  tribe sizes sum to {total_n}, thesis states {STATED_TOTAL}")
    print(f"  derived heterozygote counts sum to {het_counts}, pooled {pooled:.2f} per cent, thesis states {STATED_HET_PCT}")
    print(f"  homozygous beta-thal counts {hom_counts}, thesis states {STATED_HOMOZYGOUS_COUNT}")
    print(f"  S/beta-thal counts {sbeta_counts}, thesis states {STATED_S_BETA_COUNT}")

    fields = ["row_id", "country", "place", "population", "year", "tribe", "n_examined",
              "pct_AA", "pct_A_beta_thal", "n_A_beta_thal", "pct_beta_thal_homozygous",
              "n_beta_thal_homozygous", "pct_S_beta_thal", "n_S_beta_thal", "pct_AS",
              "pct_unaccounted_genotypes", "source", "page", "link", "language",
              "verification", "sampling_frame", "notes"]

    for r in recs:
        r.update(row_id="LR-1985-%s-BETATHAL" % r["tribe"].upper(), country="Liberia",
                 place=r["tribe"] + " tribe", year=1985,
                 population=f"Schoolchildren and teachers of the {r['tribe']} tribe",
                 source=SOURCE, page="27 (Table 6); PDF page index 30",
                 link=LINK, language="German",
                 verification=("VERIFIED: read from the page image at 200 dpi; the twelve tribe sizes "
                               "sum to the 1,578 stated in the text, the derived heterozygote counts "
                               "sum to a pooled 8.87 per cent against the stated 8.9, and the "
                               "homozygous and S/beta-thal counts reproduce the text's dreimal and "
                               "viermal. Row percentages are as printed and are counts over n, not "
                               "estimates."),
                 sampling_frame="random selection of school classes; 1,578 blood samples, ages 6 to 67, median 14.3",
                 notes=("AS column footnoted as coming from Bienzle et al. 1983b, so the five columns do "
                        "not partition 100 and the residual is other genotypes; "
                        "pct_unaccounted_genotypes records that residual as printed. The thesis reports "
                        "a significant negative Spearman rank correlation between A/beta-thal and Hb AS "
                        "across tribes, p<0.05."))

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in recs:
            w.writerow({k: r.get(k, "") for k in fields})
    print(f"\nwrote {out} with {len(recs)} rows")

    if failures:
        print("\nFAILURES:")
        for f in failures:
            print("  ", f)
        return 1
    print("all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
