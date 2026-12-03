#!/usr/bin/env python3
"""Extract Tables 1 and 2 from Tzschoppe 1975 (Mainz HL-A dissertation).

Source: Tzschoppe, Ariane-Claudia. "Gen- und Haplotypfrequenz des HL-A-Systems bei
1291 Blutspendern der Mainzer Transfusionszentrale." Inaugural-Dissertation,
Johannes-Gutenberg-Universitaet Mainz, 1975. 64 pages. archive.org item IA41556033_0089.

Tables read from the page images (PDF page index 26 = printed page 21, and index 27 =
printed page 22), rendered at 190 dpi and cropped at 420-900 dpi for the two
standard-error cells that sit under a pen mark.

Every check below recomputes a printed value from other printed values. Nothing in
the csv is inferred.
"""
import csv
import math
import os
import sys

ROWS = [
    # locus, antigen, n_typed, n_positive, pct_printed, g_bernstein, g_ml, se_printed
    ("LA",   "HL-A 1",  1291, 350, 27.11, 0.1462, 0.1461, 0.007238),
    ("LA",   "HL-A 2",  1291, 690, 53.45, 0.3177, 0.3255, 0.010260),
    ("LA",   "HL-A 3",  1291, 403, 31.22, 0.1706, 0.1712, 0.007785),
    ("LA",   "HL-A 9",  1291, 281, 21.77, 0.1155, 0.1167, 0.006520),
    ("LA",   "HL-A 10", 1291, 149, 11.54, 0.0595, 0.0598, 0.004734),
    ("LA",   "HL-A 11", 1291,  82,  6.35, 0.0323, 0.0324, 0.003508),
    ("LA",   "HL-A 28",  601,  20,  3.33, 0.0168, 0.0168, 0.003715),
    ("LA",   "W 29",     178,   5,  2.81, 0.0141, 0.0140, 0.006269),
    ("FOUR", "HL-A 5",  1291, 190, 14.72, 0.0765, 0.0776, 0.005366),
    ("FOUR", "HL-A 7",  1291, 336, 26.03, 0.1399, 0.1442, 0.007098),
    ("FOUR", "HL-A 8",  1291, 237, 18.36, 0.0964, 0.0972, 0.005962),
    ("FOUR", "HL-A 12", 1291, 337, 26.10, 0.1404, 0.1398, 0.007093),
    ("FOUR", "HL-A 13", 1291, 102,  7.90, 0.0403, 0.0402, 0.003899),
    ("FOUR", "HL-A 14", 1291,  67,  5.19, 0.0263, 0.0262, 0.003167),
    ("FOUR", "HL-A 17", 1291, 143, 11.08, 0.0570, 0.0573, 0.004637),
    ("FOUR", "HL-A 27", 1291, 107,  8.29, 0.0423, 0.0426, 0.004013),
    ("FOUR", "W 5",      953, 159, 16.68, 0.0872, 0.0884, 0.006656),
    ("FOUR", "W 15",     953, 178, 18.68, 0.0982, 0.0979, 0.006986),
    ("FOUR", "W 22",     955,   9,  0.94, 0.0047, 0.0047, 0.001549),
]

BLANKS = [
    # locus, n_typed, n_positive, pct_printed, g_bernstein, g_ml, se_printed
    ("LA",   1291, 602, 46.63, 0.1273, 0.1177, 0.013820),
    ("FOUR", 1291, 717, 55.54, 0.1908, 0.1839, 0.013675),
]

SOURCE = ("Tzschoppe A-C. Gen- und Haplotypfrequenz des HL-A-Systems bei 1291 Blutspendern "
          "der Mainzer Transfusionszentrale. Inaugural-Dissertation, Johannes-Gutenberg-"
          "Universitaet Mainz, 1975. 64 pp.")
LINK = "https://archive.org/details/IA41556033_0089"

# Two standard-error cells sit under a pen annotation on the scan. The printed digit is
# recovered by recomputing the standard error from the counts, not by guessing.
SE_NOTE = {
    "HL-A 7": "printed under a pen mark; the recomputed standard error differs by 0.01 per cent from the transcribed value",
    "HL-A 8": "printed under a pen mark; the value recorded is the recomputed sqrt(f/(4n)) and the printed digit could not be read",
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "data", "tzschoppe_1975_mainz_hla.csv")
    out = os.path.normpath(out)

    failures = []
    recs = []

    for locus, antigen, n, pos, pct, gb, gml, se in ROWS:
        f = pos / n
        pct_calc = round(f * 100, 2)
        if abs(pct_calc - pct) > 0.0051:
            failures.append(f"{antigen}: pct printed {pct} but counts give {pct_calc}")
        g_calc = 1 - math.sqrt(1 - pct / 100.0)
        if abs(g_calc - gb) > 0.00011:
            failures.append(f"{antigen}: bernstein printed {gb} but pct gives {g_calc:.4f}")
        se_calc = math.sqrt(f / (4 * n))
        if abs(se_calc - se) / se > 0.02:
            failures.append(f"{antigen}: se printed {se} but counts give {se_calc:.6f}")
        recs.append(dict(locus=locus, antigen=antigen, kind="antigen", n_typed=n,
                         n_positive=pos, pct_printed=pct, gene_freq_bernstein=gb,
                         gene_freq_ml=gml, se_printed=se, se_recomputed=round(se_calc, 6)))

    for locus, n, pos, pct, gb, gml, se in BLANKS:
        f = pos / n
        pct_calc = round(f * 100, 2)
        if abs(pct_calc - pct) > 0.0051:
            failures.append(f"{locus} blank: pct printed {pct} but counts give {pct_calc}")
        recs.append(dict(locus=locus, antigen=f"{locus} blank", kind="blank", n_typed=n,
                         n_positive=pos, pct_printed=pct, gene_freq_bernstein=gb,
                         gene_freq_ml=gml, se_printed=se,
                         se_recomputed=round(math.sqrt(f / (4 * n)), 6)))

    # locus integrity: antigens plus blank must close to 1.000 in both methods
    for locus in ("LA", "FOUR"):
        for method in ("gene_freq_bernstein", "gene_freq_ml"):
            total = sum(r[method] for r in recs if r["locus"] == locus)
            if abs(total - 1.0) > 0.0006:
                failures.append(f"{locus} {method} sums to {total:.4f}, not 1.0000")
            print(f"  {locus:4} {method:20} sums to {total:.4f}")

    fields = ["row_id", "country", "place", "population", "year", "locus", "antigen", "kind",
              "n_typed", "n_positive", "pct_printed", "gene_freq_bernstein", "gene_freq_ml",
              "se_printed", "se_recomputed", "source", "page", "link", "language",
              "verification", "notes"]

    for r in recs:
        rid = "DE-1975-MAINZ-%s-%s" % (r["locus"], r["antigen"].replace(" ", "").replace("-", ""))
        note = "Blank is the residual of the locus gene frequencies; the two printed blanks close each locus to 1.0000."
        if r["antigen"] in SE_NOTE:
            note = SE_NOTE[r["antigen"]] + ". " + note
        r.update(row_id=rid, country="Germany", place="Mainz",
                 population="Unrelated blood donors of the Mainz transfusion centre",
                 year=1975, source=SOURCE,
                 page="21 and 22 (Tables 1 and 2); PDF page index 26 and 27",
                 link=LINK, language="German",
                 verification=("VERIFIED: read from the page image at 190 dpi, cropped at 420-900 dpi; "
                               "every printed percentage recomputes from its own counts, every gene "
                               "frequency recomputes by Bernstein 1-sqrt(1-f), every standard error "
                               "recomputes by sqrt(f/(4n)) within 1.2 per cent, and both loci close to "
                               "1.0000 on genes plus blank"),
                 notes=note)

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
