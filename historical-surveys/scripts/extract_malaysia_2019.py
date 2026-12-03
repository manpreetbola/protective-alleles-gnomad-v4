#!/usr/bin/env python3
"""extract_malaysia_2019: Form 4 thalassaemia screening carrier counts by state, Malaysia 2019.

Source: *Laporan Tahunan 2019*, Bahagian Pembangunan Kesihatan Keluarga (BPKK), Kementerian Kesihatan
Malaysia, 222 pages. Section 10.6 is the national Form 4 (Tingkatan 4) thalassaemia screening programme.

Two tables are joined, and the join is the whole problem.

**Jadual 61, p. 150** prints the confirmed Hb-analysis result by state: how many students were not a
beta-thalassaemia carrier, how many were beta-thalassaemia carriers, how many were HbE carriers, and how many
had iron-deficiency anaemia. It prints no denominator and no percentage.

**Jadual 59, p. 143** prints, by state, the Form 4 enrolment, the students with parental consent, and the
students who actually underwent screening (281,125 nationally).

So each state's carrier count is paired with that state's screened population. That denominator is printed,
for the same state and the same year, but it is not the base of the carrier count: only students whose full
blood count suggested a beta-thalassaemia carrier were sent for Hb analysis (79,535 samples nationally,
28.3 per cent of the screened, p. 149), and the report never breaks that figure down by state. A state row's
affected/examined ratio is therefore a detection yield over all Form 4 students, not carrier prevalence among
those tested. pct_printed is empty on every state row because the report prints no state carrier rate.

The two national rows use the base the report itself uses for its printed rates: 3,897/79,535 = 4.9 per cent
and 8,671/79,535 = 10.9 per cent on p. 149. They must not be added to the state rows. The report is
inconsistent about this base: its 2018 section prints the carrier rate over the screened population instead,
15,532/279,588 = 5.6 per cent on p. 152. That is why both bases are labelled rather than reconciled away.

Reconciliation, printed on every run:

  Jadual 61's four columns sum to its printed MALAYSIA row: 41,550 / 3,897 / 8,671 / 1,731.
  Jadual 59's fifteen areas sum to its printed MALAYSIA row: 321,961 enrolled, 291,912 consented,
  281,125 screened, and every printed percentage in that table recomputes from its own counts.

What is not here:

  Alpha-thalassaemia and haemoglobinopathy are confirmed only by DNA analysis, and Jadual 62 (p. 152) counts
  the students *who need* molecular testing by state, not carriers found. There is no confirmed alpha carrier
  count by state for 2019, so there are no alpha rows.
  Jadual 63 (p. 154) gives confirmed carrier counts by state and type for 2018, but the report prints no
  per-state denominator for 2018 at all, so those rows are not extracted here.

Source text errors worth knowing, none of which changes a CSV value:

  p. 149 says the highest HbE count is Selangor (1,627) "followed by Selangor (1,219)"; the table gives
  Kelantan 1,627 and Selangor 1,219.
  p. 149 prints the 22,493 DNA referrals as 28.7 per cent of 79,535; they are 28.28 per cent.

Route: the ministry host does not answer scripted requests from this machine (TLS connection timeout, no
HTTP status). The r.jina.ai mirror returned the full 222-page text layer and was the first read. The Internet
Archive held no snapshot of the file, but an Archive save request fetched it server-side and produced
https://web.archive.org/web/20261203042727/https://hq.moh.gov.my/bpkk/images/Penerbitan/Laporan_Tahunan_2019_BPKK.pdf
which was downloaded (5,477,767 bytes) and read with pypdf for the exact digits and the printed page numbers
in `table`. The two reads agree on every value.

Usage:
    python scripts/extract_malaysia_2019.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "malaysia_2019_states.csv"

SOURCE = (
    "Laporan Tahunan 2019, Bahagian Pembangunan Kesihatan Keluarga (BPKK), Kementerian Kesihatan Malaysia. "
    "Form 4 (Tingkatan 4) thalassaemia screening programme, section 10.6."
)
LINK = "https://hq.moh.gov.my/bpkk/images/Penerbitan/Laporan_Tahunan_2019_BPKK.pdf"
VERIFICATION = (
    "VERIFIED: read on 2026-12-02 from the PDF's embedded text layer (Internet Archive capture 20261203042727 "
    "of the ministry file; the ministry host does not answer this machine); Jadual 61's four columns sum to "
    "its printed MALAYSIA row (41,550 not carrier, 3,897 beta carrier, 8,671 HbE carrier, 1,731 IDA), "
    "Jadual 59's fifteen areas sum to its printed MALAYSIA row (321,961 enrolled, 291,912 consented, 281,125 "
    "screened, every printed percentage recomputing), and the printed rates 4.9 and 10.9 recompute as "
    "3,897/79,535 and 8,671/79,535. Jadual 61 prints no denominator and no state rate, so state rows pair its "
    "counts with Jadual 59's screened population; the report's own carrier rates use the national Hb-analysis "
    "base instead"
)

# Jadual 59, p. 143. name, enrolled, parental consent, screened, consent per cent, screened per cent.
SCREENING = [
    ("Perlis", 3948, 3684, 3503, 93.31, 95.09),
    ("Kedah", 24715, 23284, 22184, 94.21, 95.28),
    ("Pulau Pinang", 19121, 16955, 15907, 88.67, 93.82),
    ("Perak", 26051, 24208, 23182, 92.93, 95.76),
    ("Selangor", 65450, 57215, 55445, 87.42, 96.91),
    ("WP Kuala Lumpur and Putrajaya", 16034, 14161, 13118, 88.32, 92.63),
    ("Negeri Sembilan", 14152, 13518, 13256, 95.52, 98.06),
    ("Melaka", 12988, 10918, 10283, 84.06, 94.18),
    ("Johor", 20430, 18229, 17780, 89.23, 97.54),
    ("Pahang", 16466, 15298, 14904, 92.91, 97.42),
    ("Terengganu", 16169, 14055, 13450, 86.93, 95.70),
    ("Kelantan", 19991, 18328, 17639, 91.68, 96.24),
    ("Sabah", 32164, 29281, 28828, 91.04, 98.45),
    ("Sarawak", 33211, 31790, 30663, 95.72, 96.45),
    ("WP Labuan", 1071, 988, 983, 92.25, 99.49),
]

# Jadual 61, p. 150. name, place code, not a beta carrier, beta carrier, HbE carrier, IDA, denominator parts.
# Sabah and WP Labuan are one printed row, so its denominator is the sum of the two Jadual 59 rows.
CARRIERS = [
    ("Perlis", "PERLIS", 17, 2, 3, 1, ["Perlis"]),
    ("Kedah", "KEDAH", 4064, 330, 863, 39, ["Kedah"]),
    ("Pulau Pinang", "PULAUPPINANG", 2548, 139, 454, 67, ["Pulau Pinang"]),
    ("Perak", "PERAK", 3399, 303, 660, 91, ["Perak"]),
    ("Selangor", "SELANGOR", 7408, 447, 1219, 169, ["Selangor"]),
    ("WP Kuala Lumpur and Putrajaya", "WPKLPUTRAJAYA", 909, 91, 173, 16,
     ["WP Kuala Lumpur and Putrajaya"]),
    ("Negeri Sembilan", "NEGERISEMBILAN", 1539, 155, 434, 412, ["Negeri Sembilan"]),
    ("Melaka", "MELAKA", 1753, 104, 307, 55, ["Melaka"]),
    ("Johor", "JOHOR", 2289, 201, 514, 650, ["Johor"]),
    ("Pahang", "PAHANG", 2129, 228, 886, 33, ["Pahang"]),
    ("Terengganu", "TERENGGANU", 2120, 136, 852, 16, ["Terengganu"]),
    ("Kelantan", "KELANTAN", 4506, 247, 1627, 73, ["Kelantan"]),
    ("Sabah and WP Labuan", "SABAHWPLABUAN", 5118, 1266, 534, 54, ["Sabah", "WP Labuan"]),
    ("Sarawak", "SARAWAK", 3751, 248, 145, 55, ["Sarawak"]),
]

PRINTED_TOTAL = {"not_carrier": 41550, "beta": 3897, "hbe": 8671, "ida": 1731}
PRINTED_SCREENED_TOTAL = 281125
PRINTED_ENROLLED_TOTAL = 321961
PRINTED_CONSENT_TOTAL = 291912
PRINTED_HB_BASE = 79535
PRINTED_BETA_RATE = 4.9
PRINTED_HBE_RATE = 10.9
PRINTED_NOT_CARRIER_RATE = 52.24
PRINTED_HB_BASE_SHARE = 28.3

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]

CAVEAT = (
    "The denominator is the state's Form 4 students screened (Jadual 59), not the Hb-analysis subset, so "
    "affected/examined is a screening detection yield and not carrier prevalence among those tested"
)


def main() -> int:
    screening = {name: (enrolled, consent, screened, cpct, spct)
                 for name, enrolled, consent, screened, cpct, spct in SCREENING}

    rows = []
    for name, code, not_carrier, beta, hbe, ida, parts in CARRIERS:
        denominator = sum(screening[part][2] for part in parts)
        results = not_carrier + beta + hbe + ida
        common_note = (
            f"{name}: printed Hb-analysis mix {not_carrier:,} not a beta carrier, {beta:,} beta carrier, "
            f"{hbe:,} HbE carrier, {ida:,} IDA ({results:,} results). {CAVEAT}; the report prints no state "
            "carrier rate."
        )
        extra = ""
        if len(parts) > 1:
            extra = (
                " Jadual 61 combines Sabah and WP Labuan; the denominator 29,811 is the sum of Jadual 59's "
                "Sabah 28,828 and WP Labuan 983."
            )
        if name == "Perlis":
            extra = (
                " Perlis prints 23 Hb-analysis results in total against 3,503 screened and 1,130 "
                "FBC-suspected beta carriers (Jadual 60, p. 145); the row is recorded as printed and is "
                "consistent with the MALAYSIA total."
            )
        for phenotype, affected, phenotype_code in (
            ("beta-thalassaemia carrier", beta, "THALB"),
            ("HbE carrier", hbe, "HBE"),
        ):
            rows.append({
                "row_id": f"MY-2019-{code}-{phenotype_code}",
                "country": "Malaysia",
                "place": name,
                "population": ("Form 4 (Tingkatan 4) students screened in the state or federal territory, "
                               "national school thalassaemia screening programme"),
                "sex": "Both",
                "year": 2019,
                "phenotype": phenotype,
                "n_examined": denominator,
                "n_affected": affected,
                "pct_printed": "",
                "table": "Jadual 61, p. 150 (denominator: Jadual 59, p. 143)",
                "source": SOURCE,
                "link": LINK,
                "verification": VERIFICATION,
                "notes": common_note + extra,
            })

    national = [
        ("beta-thalassaemia carrier", "THALB", 3897, PRINTED_BETA_RATE),
        ("HbE carrier", "HBE", 8671, PRINTED_HBE_RATE),
    ]
    for phenotype, phenotype_code, affected, printed in national:
        rows.append({
            "row_id": f"MY-2019-MALAYSIA-{phenotype_code}",
            "country": "Malaysia",
            "place": "Malaysia",
            "population": ("Form 4 samples sent for confirmatory Hb analysis nationally, national school "
                           "thalassaemia screening programme"),
            "sex": "Both",
            "year": 2019,
            "phenotype": phenotype,
            "n_examined": PRINTED_HB_BASE,
            "n_affected": affected,
            "pct_printed": printed,
            "table": "Jadual 61, p. 150 (base: p. 149)",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": (
                f"National row on the report's own printed base: {affected:,} carriers among 79,535 samples "
                "sent for confirmatory Hb analysis (28.3 per cent of the 281,125 screened), printed as "
                f"{printed} per cent on p. 149. Not additive to the state rows, which use the screened base."
            ),
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    state_rows = [row for row in rows if row["place"] != "Malaysia"]
    national_rows = [row for row in rows if row["place"] == "Malaysia"]

    beta_sum = sum(c[3] for c in CARRIERS)
    hbe_sum = sum(c[4] for c in CARRIERS)
    not_carrier_sum = sum(c[2] for c in CARRIERS)
    ida_sum = sum(c[5] for c in CARRIERS)
    screened_sum = sum(s[3] for s in SCREENING)
    enrolled_sum = sum(s[1] for s in SCREENING)
    consent_sum = sum(s[2] for s in SCREENING)

    failures = []
    if beta_sum != PRINTED_TOTAL["beta"]:
        failures.append(f"state beta carriers sum to {beta_sum}, printed {PRINTED_TOTAL['beta']}")
    if hbe_sum != PRINTED_TOTAL["hbe"]:
        failures.append(f"state HbE carriers sum to {hbe_sum}, printed {PRINTED_TOTAL['hbe']}")
    if not_carrier_sum != PRINTED_TOTAL["not_carrier"]:
        failures.append(f"state not-carrier counts sum to {not_carrier_sum}, printed "
                        f"{PRINTED_TOTAL['not_carrier']}")
    if ida_sum != PRINTED_TOTAL["ida"]:
        failures.append(f"state IDA counts sum to {ida_sum}, printed {PRINTED_TOTAL['ida']}")
    if screened_sum != PRINTED_SCREENED_TOTAL:
        failures.append(f"state screened denominators sum to {screened_sum}, printed {PRINTED_SCREENED_TOTAL}")
    if enrolled_sum != PRINTED_ENROLLED_TOTAL:
        failures.append(f"state enrolment sums to {enrolled_sum}, printed {PRINTED_ENROLLED_TOTAL}")
    if consent_sum != PRINTED_CONSENT_TOTAL:
        failures.append(f"state consent sums to {consent_sum}, printed {PRINTED_CONSENT_TOTAL}")

    rate_checks = [
        ("beta carrier rate", 3897 / PRINTED_HB_BASE * 100, PRINTED_BETA_RATE),
        ("HbE carrier rate", 8671 / PRINTED_HB_BASE * 100, PRINTED_HBE_RATE),
        ("not-carrier rate", 41550 / PRINTED_HB_BASE * 100, PRINTED_NOT_CARRIER_RATE),
        ("Hb-analysis share of screened", PRINTED_HB_BASE / PRINTED_SCREENED_TOTAL * 100,
         PRINTED_HB_BASE_SHARE),
    ]
    for label, computed, printed in rate_checks:
        if abs(computed - printed) > 0.05:
            failures.append(f"{label}: {computed:.2f} recomputed, {printed} printed")

    denominator_gaps = []
    for name, enrolled, consent, screened, cpct, spct in SCREENING:
        denominator_gaps.append((abs(consent / enrolled * 100 - cpct), name, "consent"))
        denominator_gaps.append((abs(screened / consent * 100 - spct), name, "screened"))
    worst_gap = max(denominator_gaps)
    if worst_gap[0] > 0.0051:
        failures.append(f"Jadual 59 percentage for {worst_gap[1]} ({worst_gap[2]}) is off by "
                        f"{worst_gap[0]:.3f} points")

    ids = [row["row_id"] for row in rows]
    if len(ids) != len(set(ids)):
        failures.append("row_id values are not unique")

    print(f"{len(rows)} rows written to {OUT}")
    print(f"  {len(state_rows)} state rows, {len(national_rows)} national rows")
    print()
    print("reconciliation against the printed MALAYSIA rows:")
    print(f"  beta carriers      {beta_sum:>7,}  printed {PRINTED_TOTAL['beta']:>7,}"
          f"  {'OK' if beta_sum == PRINTED_TOTAL['beta'] else 'MISMATCH'}")
    print(f"  HbE carriers       {hbe_sum:>7,}  printed {PRINTED_TOTAL['hbe']:>7,}"
          f"  {'OK' if hbe_sum == PRINTED_TOTAL['hbe'] else 'MISMATCH'}")
    print(f"  not beta carrier   {not_carrier_sum:>7,}  printed {PRINTED_TOTAL['not_carrier']:>7,}"
          f"  {'OK' if not_carrier_sum == PRINTED_TOTAL['not_carrier'] else 'MISMATCH'}")
    print(f"  IDA                {ida_sum:>7,}  printed {PRINTED_TOTAL['ida']:>7,}"
          f"  {'OK' if ida_sum == PRINTED_TOTAL['ida'] else 'MISMATCH'}")
    print(f"  screened (15 areas) {screened_sum:>7,}  printed {PRINTED_SCREENED_TOTAL:>7,}"
          f"  {'OK' if screened_sum == PRINTED_SCREENED_TOTAL else 'MISMATCH'}")
    print()
    print("printed percentages, recomputed from their own counts:")
    for label, computed, printed in rate_checks:
        flag = "OK" if abs(computed - printed) <= 0.05 else "MISMATCH"
        print(f"  {label:<30} {computed:>6.2f}  printed {printed:>5}  {flag}")
    print(f"  Jadual 59 denominator percentages, worst gap {worst_gap[0]:.3f} points "
          f"({worst_gap[1]}, {worst_gap[2]})  {'OK' if worst_gap[0] <= 0.0051 else 'MISMATCH'}")
    print()
    print("bases, deliberately not merged:")
    print(f"  state rows           n_examined = screened Form 4 students, {screened_sum:,} in total")
    print("                       (each state's screened population appears on its beta row and its")
    print("                       HbE row, so a sum over the CSV's n_examined column counts it twice)")
    print(f"  national rows        n_examined = {PRINTED_HB_BASE:,} Hb-analysis samples, so they are")
    print("                       excluded from the state sums above")
    print()
    print("source text check (prose, not a row):")
    dna = 22493 / PRINTED_HB_BASE * 100
    print(f"  22,493 DNA referrals printed as 28.7 per cent of 79,535, recomputes {dna:.2f} "
          f"({'agrees' if abs(dna - 28.7) <= 0.05 else 'SOURCE-TEXT MISMATCH'})")
    if failures:
        print()
        for failure in failures:
            print(f"  MISMATCH: {failure}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
