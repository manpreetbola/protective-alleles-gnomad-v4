#!/usr/bin/env python3
"""Extract the newborn screening result from Mottu-Pittori 1977 (Oran, Algeria).

Source: Mottu-Pittori D. Etude de la frequence de la drepanocytose dans une population de
nouveaux-nes a Oran, Algerie. These no 3569, Faculte de medecine, Universite de Geneve,
Editions Medecine et Hygiene, 1977. 48 pages. archive.org item IA41545915_0020.

Cord-blood haemoglobin electrophoresis on 310 newborns at a maternity hospital in Oran.
Eight samples were dropped (lost between haemolysate preparation and electrophoresis, or
failure to migrate), leaving 302. Two carried HbS.

Printed at printed page 31 (PDF index 36): "un taux de 6,6 enfants atteints de
drepanocytose sur 1'000 naissances". Printed at printed page 33 (PDF index 38), the
conclusion: "deux cas de drepanocytose, ce qui represente un taux de 0,6%".

What this row is NOT. The author classifies both newborns as homozygous for HbS from the
electrophoresis percentages, because HbA was far below the 15 to 40 per cent expected at
birth. Family studies that would have confirmed zygosity could not be done: the parents did
not answer the summons. So zygosity is inferred, not tested.

The inference is also in tension with the thesis's own literature review. Two homozygotes
in 302 births under Hardy-Weinberg implies a carrier frequency near 16 per cent, while
Cabannes, cited by this thesis, found 1 per cent in 23,453 non-hospitalised subjects in
central and eastern Algeria. The row is therefore recorded as HbS detected in a newborn
sample, with the zygosity carried as the author's inference and flagged.
"""
import csv
import os
import sys

N_COLLECTED = 310
N_DROPPED = 8
N_ANALYSED = 302
N_HBS = 2

CASES = [
    # id, birth date, sickling test, HbS %, HbF %, HbA %
    ("B.A.", "1975-11-06", "positive", 26.0, 71.0, 3.0),
    ("B.P.", "1975-11-30", "negative", 24.0, 62.0, 14.0),
]

PCT_PRINTED_CONCLUSION = 0.6
PER_1000_PRINTED = 6.6
CABANNES_N = 23453
CABANNES_PCT = 1.0

SOURCE = ("Mottu-Pittori D. Etude de la frequence de la drepanocytose dans une population de "
          "nouveaux-nes a Oran, Algerie. These no 3569, Universite de Geneve, Editions Medecine "
          "et Hygiene, 1977. 48 pp.")
LINK = "https://archive.org/details/IA41545915_0020"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "data", "mottu_pittori_1977_oran.csv"))

    failures = []

    if N_COLLECTED - N_DROPPED != N_ANALYSED:
        failures.append(f"{N_COLLECTED} minus {N_DROPPED} is not {N_ANALYSED}")

    pct = N_HBS / N_ANALYSED * 100.0
    per_1000 = N_HBS / N_ANALYSED * 1000.0
    # The conclusion prints 0.6 per cent where the counts give 0.662. That is truncation to
    # one decimal, not rounding, so both are checked and the difference is recorded.
    truncated = int(pct * 10) / 10.0
    rounded = round(pct, 1)
    if PCT_PRINTED_CONCLUSION == truncated and PCT_PRINTED_CONCLUSION != rounded:
        pct_method = f"printed value is the counts truncated to one decimal; counts give {pct:.3f} and rounding would give {rounded}"
    elif PCT_PRINTED_CONCLUSION == rounded:
        pct_method = "printed value recomputes by rounding"
    else:
        pct_method = None
        failures.append(f"derived {pct:.3f} per cent matches neither the truncated nor the rounded printed {PCT_PRINTED_CONCLUSION}")
    if round(per_1000, 1) != PER_1000_PRINTED:
        failures.append(f"derived {per_1000:.2f} per 1000 does not round to the printed {PER_1000_PRINTED}")

    for cid, dob, test, hbs, hbf, hba in CASES:
        total = hbs + hbf + hba
        if abs(total - 100.0) > 0.51:
            failures.append(f"{cid}: haemoglobin fractions sum to {total}, not 100")
        if hba >= 15.0:
            failures.append(f"{cid}: HbA {hba} is inside the normal birth range, so the homozygous call would not follow")

    # what the two homozygotes would imply, for the note
    q_sq = N_HBS / N_ANALYSED
    q = q_sq ** 0.5
    carrier_implied = 2 * q * (1 - q) * 100.0

    print(f"  {N_COLLECTED} collected, {N_DROPPED} dropped, {N_ANALYSED} analysed")
    print(f"  {N_HBS} with HbS = {pct:.3f} per cent, printed {PCT_PRINTED_CONCLUSION} per cent and {PER_1000_PRINTED} per 1000")
    print(f"  percentage check: {pct_method}")
    print(f"  if both are homozygotes, Hardy-Weinberg implies a carrier rate of {carrier_implied:.1f} per cent")
    print(f"  the cited Cabannes survey found {CABANNES_PCT} per cent in {CABANNES_N} subjects")

    case_text = "; ".join(
        f"{cid} born {dob}, sickling test {test}, HbS {hbs:g} per cent, HbF {hbf:g} per cent, HbA {hba:g} per cent"
        for cid, dob, test, hbs, hbf, hba in CASES)

    rows = [dict(
            row_id="DZ-1977-ORAN-NEWBORN-HBS",
            country="Algeria", place="Oran, maternity hospital",
            population="Consecutive newborns, cord blood",
            year=1977, phenotype="HbS detected at birth (zygosity inferred, unconfirmed)",
            n_examined=N_ANALYSED, n_affected=N_HBS,
            pct_printed=f"{PCT_PRINTED_CONCLUSION}", pct_derived=f"{pct:.3f}",
            per_1000_printed=f"{PER_1000_PRINTED}",
            cases=case_text,
            test_method="cord-blood haemoglobin electrophoresis on cellulose acetate, pH 8.7, with agarose pH 6.2 to separate HbS from HbD, and a reduced-Hb solubility test",
            source=SOURCE, page="31 and 33 (PDF index 36 and 38)",
            quote=("Sur 302 nouveaux-nes restant dans l'etude, deux ont ete trouves porteurs d'HbS, ce qui "
                   "represente un taux de 6,6 enfants atteints de drepanocytose sur 1'000 naissances. ... "
                   "Les etudes familiales de ces deux cas n'ont pas pu etre realisees."),
            link=LINK, language="French",
            verification=(
                "VERIFIED for the counts: 310 collected, 8 dropped, 302 analysed and 2 with HbS are stated "
                "twice, on printed pages 31 and 33, and both printed rates recompute from them (2/302 = 0.662 "
                "per cent and 6.6 per 1000). PARTIAL for the phenotype: the homozygous classification is the "
                "author's inference from the electrophoresis percentages, and the family studies that would "
                "have confirmed it failed."),
            sampling_frame="cord blood from newborns at one Oran maternity hospital; no selection stated",
            overlap_with_atlas_hbs_layer="feeds hbs-rs334 for a country and decade the ledger did not carry",
            notes=(
                f"The conclusion prints 0.6 per cent where the counts give 0.662; that is truncation to one "
                f"decimal and the per-1000 figure of {PER_1000_PRINTED} is the correctly rounded one. "
                f"Two homozygotes in {N_ANALYSED} births would imply a carrier rate near {carrier_implied:.0f} per "
                f"cent under Hardy-Weinberg, against the {CABANNES_PCT} per cent Cabannes found in {CABANNES_N} "
                f"subjects in central and eastern Algeria, a survey this thesis itself cites on printed page 9. "
                f"Either the zygosity call is wrong or the sample is a cluster; the thesis cannot settle it. "
                f"Case B.A. had 3 per cent HbA and case B.P. 14 per cent HbA, both far below the 15 to 40 per "
                f"cent expected at birth, which is the author's whole reason for calling them homozygotes."),
    )]

    fields = ["row_id", "country", "place", "population", "year", "phenotype", "n_examined",
              "n_affected", "pct_printed", "pct_derived", "per_1000_printed", "cases",
              "test_method", "source", "page", "quote", "link", "language", "verification",
              "sampling_frame", "overlap_with_atlas_hbs_layer", "notes"]

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"\nwrote {out} with {len(rows)} rows")

    if failures:
        print("\nFAILURES:")
        for f in failures:
            print("  ", f)
        return 1
    print("all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
