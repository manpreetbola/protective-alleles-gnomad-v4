#!/usr/bin/env python3
"""Extract Tabelle XXXV from Mustakallio 1937 (blood groups in Finland).

Source: Mustakallio E. Untersuchungen ueber die M-N-, A1-A2- und O-A-B-Blutgruppen in
Finnland. Druckerei-A.G. der Finnischen Literaturgesellschaft, 1937. 186 pp.
archive.org item IA40154814_0017. Tabelle XXXV, printed page 104, PDF page index 106.

The table is printed sideways on the page. It was rendered at 320 dpi, cropped to the
left column and rotated upright before reading. Reading it from the unrotated scan mixes
the count columns with the percentage columns, which is how the first attempt went wrong.

Seven thousand two hundred and ninety-eight people, split by mother tongue:
4,632 Finnish-speaking, 1,471 Swedish-speaking, 1,026 of unknown mother tongue and
169 foreigners. Counts are given for O, A1, A (not subdivided), A2, B, A1B, AB and A2B,
with percentage columns for O, A, B and AB and two sets of allele frequencies p, q, r.

The column identity was fixed by arithmetic and not by eye. In every row the eight group
counts sum to the row total, and the four printed percentages are each reproduced from
their own counts: A per cent is A1 + A (not subdivided) + A2, AB per cent is A1B + AB +
A2B, and B per cent is B alone. The A2 share of the subtyped A is 25 per cent, which is
the range ABO serology expects.

A final column printed x, with values 39.7 to 46.0, is not interpreted here and is not
recorded. Its meaning is not stated on the page.
"""
import csv
import os
import sys

# label, n, O, A1, A_unsubdivided, A2, B, A1B, AB, A2B, pct_O, pct_A, pct_B, pct_AB, p, q, r
ROWS = [
    ("Finnish-speaking", 4632, 1516, 1221, 334, 431, 770, 172, 68, 120, 32.7, 42.9, 16.6, 7.8, 29.8, 13.1, 57.2),
    ("Swedish-speaking", 1471,  534,  447,  72, 133, 210,  51,  6,  18, 36.3, 44.3, 14.3, 5.1, 28.9, 10.2, 60.2),
    ("Mother tongue unknown", 1026, 351, 186, 209, 49, 157, 17, 39, 18, 34.2, 43.3, 15.3, 7.2, 29.6, 12.0, 58.5),
    ("Foreigners", 169,  60,  53,   7,  12,  26,   6,  2,   3, 35.5, 42.6, 15.4, 6.5, 28.7, 11.6, 59.5),
]

# the printed Summe row, checked against the strata rather than trusted
PRINTED_SUM = dict(n=7298, O=2461, A1=1907, A_unsub=622, A2=625, B=1163, A1B=246, AB=115, A2B=159,
                   pct_O=33.7, pct_A=43.2, pct_B=15.9, pct_AB=7.1, p=29.6, q=12.3, r=58.1)

SOURCE = ("Mustakallio E. Untersuchungen ueber die M-N-, A1-A2- und O-A-B-Blutgruppen in "
          "Finnland. Druckerei-A.G. der Finnischen Literaturgesellschaft, 1937. 186 pp.")
LINK = "https://archive.org/details/IA40154814_0017"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "data", "mustakallio_1937_finland_abo.csv"))

    failures = []
    recs = []

    for (label, n, o, a1, au, a2, b, ab1, ab, ab2, po, pa, pb, pab, p, q, r) in ROWS:
        total = o + a1 + au + a2 + b + ab1 + ab + ab2
        if total != n:
            failures.append(f"{label}: group counts sum to {total}, table states {n}")

        a_total = a1 + au + a2
        ab_total = ab1 + ab + ab2
        for name, calc, printed in (
            ("O per cent", o / n * 100, po),
            ("A per cent", a_total / n * 100, pa),
            ("B per cent", b / n * 100, pb),
            ("AB per cent", ab_total / n * 100, pab),
        ):
            if abs(calc - printed) > 0.051:
                failures.append(f"{label}: {name} printed {printed}, counts give {calc:.2f}")
        if abs(po + pa + pb + pab - 100.0) > 0.15:
            failures.append(f"{label}: the four percentages sum to {po + pa + pb + pab:.1f}")

        recs.append(dict(label=label, n=n, o=o, a1=a1, au=au, a2=a2, b=b, ab1=ab1, ab=ab, ab2=ab2,
                         a_total=a_total, ab_total=ab_total, po=po, pa=pa, pb=pb, pab=pab,
                         p=p, q=q, r=r))

    # the printed Summe row must equal the column sums of the four strata
    SUM_KEY = {"O": "o", "A1": "a1", "A_unsub": "au", "A2": "a2", "B": "b",
               "A1B": "ab1", "AB": "ab", "A2B": "ab2"}
    for key, printed in PRINTED_SUM.items():
        if key == "n":
            calc = sum(x["n"] for x in recs)
        elif key in SUM_KEY:
            calc = sum(x[SUM_KEY[key]] for x in recs)
        else:
            continue
        if calc != printed:
            failures.append(f"Summe {key}: printed {printed}, column sums give {calc}")
    total_n = sum(x["n"] for x in recs)
    for key, ck in (("pct_O", "po"), ("pct_A", "pa"), ("pct_B", "pb"), ("pct_AB", "pab")):
        calc = sum(x[ck] * x["n"] for x in recs) / total_n
        if abs(calc - PRINTED_SUM[key]) > 0.3:
            failures.append(f"Summe {key}: weighted mean {calc:.2f} against printed {PRINTED_SUM[key]}")

    print(f"  n total {total_n}, printed Summe {PRINTED_SUM['n']}")
    for x in recs:
        print("  %-22s n=%-5d O=%-3d%% A=%-4.1f%% B=%-4.1f%% AB=%-3.1f%% A2 share of subtyped A %.1f%%" % (
            x["label"], x["n"], x["po"], x["pa"], x["pb"], x["pab"],
            x["a2"] / (x["a1"] + x["a2"]) * 100))

    fields = ["row_id", "country", "place", "population", "language_group", "year",
              "n_examined", "n_O", "n_A1", "n_A_unsubdivided", "n_A2", "n_B", "n_A1B",
              "n_AB", "n_A2B", "n_A_total", "n_AB_total", "pct_O_printed", "pct_A_printed",
              "pct_B_printed", "pct_AB_printed", "p_O", "q_B", "r_O", "source", "page",
              "link", "language", "verification", "sampling_frame", "notes"]

    for x in recs:
        x["row_id"] = "FI-1937-ABO-" + x["label"].upper().replace(" ", "-")
        x["country"] = "Finland"
        x["place"] = "Finland"
        x["population"] = "Blood donors and hospital patients typed by Mustakallio"
        x["language_group"] = x["label"]
        x["year"] = 1937
        x["source"] = SOURCE
        x["page"] = "104 (Tabelle XXXV, Karte I); PDF page index 106"
        x["link"] = LINK
        x["language"] = "German"
        x["verification"] = (
            "VERIFIED: read from the page image rendered at 320 dpi, cropped and rotated upright. "
            "The eight group counts in every row sum to that row's stated total, each of the four "
            "printed percentages recomputes from its own counts, the four percentages sum to 100, "
            "and the printed Summe row equals the column sums of the four strata.")
        x["sampling_frame"] = "volunteers and patients, not a random sample; the thesis states the material is unselected"
        x["notes"] = (
            "Column order O, A1, A (not subdivided), A2, B, A1B, AB, A2B. The middle A column is A "
            "typed without subtyping, so A total is A1 + A not subdivided + A2. This was fixed by "
            "arithmetic, since the header alone does not distinguish it. A final column printed x, "
            "values 39.7 to 46.0, is not recorded because the page does not state what it is.")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for x in recs:
            out_row = {
                "row_id": x["row_id"], "country": x["country"], "place": x["place"],
                "population": x["population"], "language_group": x["language_group"],
                "year": x["year"],
                "n_examined": x["n"], "n_O": x["o"], "n_A1": x["a1"],
                "n_A_unsubdivided": x["au"], "n_A2": x["a2"], "n_B": x["b"],
                "n_A1B": x["ab1"], "n_AB": x["ab"], "n_A2B": x["ab2"],
                "n_A_total": x["a_total"], "n_AB_total": x["ab_total"],
                "pct_O_printed": x["po"], "pct_A_printed": x["pa"],
                "pct_B_printed": x["pb"], "pct_AB_printed": x["pab"],
                "p_O": x["p"], "q_B": x["q"], "r_O": x["r"],
                "source": x["source"], "page": x["page"], "link": x["link"],
                "language": x["language"], "verification": x["verification"],
                "sampling_frame": x["sampling_frame"], "notes": x["notes"],
            }
            w.writerow(out_row)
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
