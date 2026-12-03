#!/usr/bin/env python3
"""extract_lao_2019: G6PD Viangchan by village and sex in three provinces of Lao PDR.

Source: Ong KIC, Iwagami M, Araki H, et al. "Prevalence of G6PD Viangchan variant in malaria
endemic areas in Lao PDR: an implication for malaria elimination by 2030." Malaria Journal
2019;18:75. doi:10.1186/s12936-019-2715-0. PMC6416863. Table 1 on the article page.

Table 1 is village level: 18 villages in eight districts, across Phongsaly in the north and
Savannakhet and Champasak in the south. Each village prints participants split male and female,
G6PD Viangchan positives split male and female, one percentage for the whole village, the
genotype counts (hemizygous male, heterozygous female, homozygous female) and one allelic
frequency.

**The printed rate is a both-sex rate, so it is not put on a sex row.** Kaenglataeng prints
9.8 per cent, which is 11 positives of 112 examined, while the male row alone is 10 of 61,
16.4 per cent. A 9.8 in that row's pct_printed would make the row fail its own recomputation,
which is the failure this ledger's reconciliation rule exists to catch. The rows are therefore
one per village per sex with their own printed counts, pct_printed is empty on every one,
and the printed village rate is kept in the row note and recomputed against the pair of sex
rows in the check below.

Phongsaly prints no positives, and the Results says the mutation was not detected among the
426 Phongsaly samples, so its eight rows carry 0 and no rate. The village cells are blank,
which each row's note says.

36 rows. No network is read: the printed cells are embedded with the table name. The check
runs every time and prints MISMATCH if a total or a printed percentage fails:

    examined     964 male + 1,079 female = 2,043, the printed total row is 2,043
    provincial   426 + 924 + 693 = 2,043
    positives    63 male + 27 female = 90, and the genotype columns 62 + 17 + 11 = 90
    14 printed village rates, 14 printed allelic frequencies, 7 rates in the Results text

Usage:
    python scripts/extract_lao_2019.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "lao_2019_villages.csv"

COUNTRY = "Lao PDR"
YEAR = "2019"
PHENOTYPE = "G6PD deficiency"
POPULATION = "Villagers present on the day of the survey"
TABLE = "Table 1"
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6416863/"

SOURCE = (
    "Ong KIC, Iwagami M, Araki H, et al. Prevalence of G6PD Viangchan variant in malaria endemic "
    "areas in Lao PDR: an implication for malaria elimination by 2030. Malaria Journal. "
    "2019;18:75. doi:10.1186/s12936-019-2715-0."
)

VERIFICATION = (
    "VERIFIED: read from Table 1 of PMC6416863 on 2026-12-02; the 36 sex rows sum to the printed "
    "2,043 examined (964 male, 1,079 female) and to the 90 G6PD Viangchan positives (63 male, 27 "
    "female), and the 14 printed village rates, the 14 printed allelic frequencies and the 7 rates "
    "in the Results text all recompute. Fieldwork was February 2016 in Champasak, November 2016 "
    "and October 2017 in Savannakhet, and February 2017 in Phongsaly; G6PD activity by DOJINDO WST "
    "kit, with samples below 60 per cent of the positive control sequenced for Viangchan 871G>A."
)

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]

# Every cell below is as printed in Table 1. None means the cell is blank.
# pct is the village rate for both sexes together, hemi / het / homo are the genotype columns,
# allelic is the printed allelic frequency.
VILLAGES = [
    {"village": "Namkhang", "ethnic": "Akha", "district": "Bounneua", "province": "Phongsaly",
     "sampled": "February 2017", "male": 34, "female": 81, "male_pos": 0, "female_pos": 0,
     "pct": None, "hemi": None, "het": None, "homo": None, "allelic": None},
    {"village": "Bounsang", "ethnic": "Akha", "district": "Bounneua", "province": "Phongsaly",
     "sampled": "February 2017", "male": 51, "female": 52, "male_pos": 0, "female_pos": 0,
     "pct": None, "hemi": None, "het": None, "homo": None, "allelic": None},
    {"village": "Senkhamtai", "ethnic": "Pala Akha", "district": "Khoua", "province": "Phongsaly",
     "sampled": "February 2017", "male": 55, "female": 48, "male_pos": 0, "female_pos": 0,
     "pct": None, "hemi": None, "het": None, "homo": None, "allelic": None},
    {"village": "Dongkham", "ethnic": "Ko Akha, Tai Yang, Khmu", "district": "Khoua",
     "province": "Phongsaly", "sampled": "February 2017", "male": 39, "female": 66,
     "male_pos": 0, "female_pos": 0, "pct": None, "hemi": None, "het": None, "homo": None,
     "allelic": None},
    {"village": "Kaenglataeng", "ethnic": "Mangkong", "district": "Phin", "province": "Savannakhet",
     "sampled": "November 2016 and October 2017", "male": 61, "female": 51, "male_pos": 10,
     "female_pos": 1, "pct": 9.8, "hemi": 10, "het": 0, "homo": 1, "allelic": 7.36},
    {"village": "Kanin", "ethnic": "Mangkong", "district": "Phin", "province": "Savannakhet",
     "sampled": "November 2016 and October 2017", "male": 45, "female": 51, "male_pos": 3,
     "female_pos": 0, "pct": 3.1, "hemi": 3, "het": 0, "homo": 0, "allelic": 2.04},
    {"village": "Pachatean", "ethnic": "Mangkong", "district": "Nong", "province": "Savannakhet",
     "sampled": "November 2016 and October 2017", "male": 85, "female": 95, "male_pos": 3,
     "female_pos": 0, "pct": 1.7, "hemi": 3, "het": 0, "homo": 0, "allelic": 1.09},
    {"village": "Buttaphan", "ethnic": "Lao", "district": "Thapangthong", "province": "Savannakhet",
     "sampled": "November 2016 and October 2017", "male": 34, "female": 66, "male_pos": 3,
     "female_pos": 0, "pct": 3.0, "hemi": 3, "het": 0, "homo": 0, "allelic": 1.81},
    {"village": "Phufai", "ethnic": "Lao", "district": "Thapangthong", "province": "Savannakhet",
     "sampled": "November 2016 and October 2017", "male": 44, "female": 56, "male_pos": 2,
     "female_pos": 0, "pct": 2.0, "hemi": 2, "het": 0, "homo": 0, "allelic": 1.28},
    {"village": "Phuphanang", "ethnic": "Katang", "district": "Thapangthong",
     "province": "Savannakhet", "sampled": "November 2016 and October 2017", "male": 54,
     "female": 48, "male_pos": 12, "female_pos": 1, "pct": 12.7, "hemi": 12, "het": 0,
     "homo": 1, "allelic": 9.33},
    {"village": "Nalao", "ethnic": "Katang", "district": "Thapangthong", "province": "Savannakhet",
     "sampled": "November 2016 and October 2017", "male": 60, "female": 44, "male_pos": 5,
     "female_pos": 1, "pct": 5.8, "hemi": 5, "het": 0, "homo": 1, "allelic": 4.73},
    {"village": "Napasad", "ethnic": "Katang", "district": "Thapangthong",
     "province": "Savannakhet", "sampled": "November 2016 and October 2017", "male": 68,
     "female": 62, "male_pos": 7, "female_pos": 0, "pct": 5.4, "hemi": 7, "het": 0, "homo": 0,
     "allelic": 3.65},
    {"village": "Phonsaad", "ethnic": "Lao/Pa Lao", "district": "Khong", "province": "Champasak",
     "sampled": "February 2016", "male": 71, "female": 53, "male_pos": 4, "female_pos": 4,
     "pct": 6.5, "hemi": 4, "het": 4, "homo": 0, "allelic": 4.52},
    {"village": "Bountainoi", "ethnic": "Lao", "district": "Khong", "province": "Champasak",
     "sampled": "February 2016", "male": 59, "female": 59, "male_pos": 3, "female_pos": 0,
     "pct": 2.5, "hemi": 3, "het": 0, "homo": 0, "allelic": 1.69},
    {"village": "Pail", "ethnic": "Khmer", "district": "Mounlapamok", "province": "Champasak",
     "sampled": "February 2016", "male": 44, "female": 59, "male_pos": 1, "female_pos": 5,
     "pct": 5.8, "hemi": 1, "het": 3, "homo": 2, "allelic": 4.94},
    {"village": "Kadan", "ethnic": "Lao", "district": "Mounlapamok", "province": "Champasak",
     "sampled": "February 2016", "male": 50, "female": 56, "male_pos": 2, "female_pos": 4,
     "pct": 5.7, "hemi": 2, "het": 4, "homo": 0, "allelic": 3.70},
    {"village": "Palai", "ethnic": "Lao", "district": "Pathoumpone", "province": "Champasak",
     "sampled": "February 2016", "male": 41, "female": 62, "male_pos": 2, "female_pos": 4,
     "pct": 5.8, "hemi": 2, "het": 2, "homo": 2, "allelic": 4.85},
    {"village": "Kiatngong", "ethnic": "Lao", "district": "Pathoumpone", "province": "Champasak",
     "sampled": "February 2016", "male": 69, "female": 70, "male_pos": 6, "female_pos": 7,
     "pct": 9.4, "hemi": 5, "het": 4, "homo": 4, "allelic": 8.13},
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())


def note_for(village: dict, sex: str) -> str:
    """The row note: what the village row printed, and why pct_printed is empty here."""
    parts = [f"{sex.lower()} row"]
    if village["pct"] is not None:
        both_pos = village["male_pos"] + village["female_pos"]
        both_n = village["male"] + village["female"]
        female_text = (
            f"{village['female_pos']} of {village['female']} females positive"
            if village["female_pos"]
            else f"leaves the female cell blank (0 of {village['female']} females)"
        )
        parts.append(
            f"Table 1 prints {village['male_pos']} of {village['male']} males positive and "
            f"{female_text}, with one village rate of {village['pct']} per cent for {both_pos} of "
            f"{both_n} examined; that rate is both sexes together, not this row's, so pct_printed "
            f"stays empty"
        )
        parts.append(
            "village genotype counts, blank cells taken as zero because the printed allelic "
            f"frequency requires it: hemizygous male {village['hemi'] or 0}, heterozygous female "
            f"{village['het'] or 0}, homozygous female {village['homo'] or 0}; printed allelic "
            f"frequency {village['allelic']:.2f} per cent"
        )
    else:
        parts.append(
            "Table 1 leaves the village cell blank, and the paper states the mutation was not "
            "detected among the 426 Phongsaly samples, so the count is 0 and no village rate is "
            "printed"
        )
    if village["village"] == "Kiatngong":
        parts.append(
            "the asterisk on the printed male count of 6 marks one male who was heterozygous and "
            "was counted under heterozygous female for the allelic frequency"
        )
    parts.append(f"sampled {village['sampled']}")
    return "; ".join(parts) + "."


def build_rows() -> list[dict]:
    rows = []
    for village in VILLAGES:
        for sex, examined, affected in (
            ("Male", village["male"], village["male_pos"]),
            ("Female", village["female"], village["female_pos"]),
        ):
            rows.append({
                "row_id": f"LA-{YEAR}-{slug(village['village'])}-{sex.upper()}-G6PD",
                "country": COUNTRY,
                "place": (
                    f"{village['village']} village ({village['ethnic']}), "
                    f"{village['district']} district, {village['province']} province"
                ),
                "population": POPULATION,
                "sex": sex,
                "year": YEAR,
                "phenotype": PHENOTYPE,
                "n_examined": examined,
                "n_affected": affected,
                "pct_printed": "",
                "table": TABLE,
                "source": SOURCE,
                "link": LINK,
                "verification": VERIFICATION,
                "notes": note_for(village, sex),
            })
    return rows


def check_equal(label: str, calculated: int, printed: int, failures: list[str]) -> None:
    state = "OK" if calculated == printed else "MISMATCH"
    print(f"  {label:<28} {calculated:>6}   printed {printed:>6}   {state}")
    if state == "MISMATCH":
        failures.append(label)


def check_pct(label: str, calculated: float, printed: float, tolerance: float,
              failures: list[str], decimals: int = 1) -> None:
    state = "OK" if abs(calculated - printed) <= tolerance else "MISMATCH"
    printed_text = f"{printed:.{decimals}f}"
    print(f"  {label:<13} {calculated:>6.{decimals}f}   printed {printed_text:>5}   {state}")
    if state == "MISMATCH":
        failures.append(label)


def main() -> int:
    rows = build_rows()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")

    with OUT.open(encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle))

    failures: list[str] = []
    by_slug = {slug(village["village"]): village for village in VILLAGES}

    # 1. The file itself: ids, fields, and every count against the embedded printed cell.
    ids = [row["row_id"] for row in written]
    unique = len(ids) == len(set(ids)) == 36
    print()
    print("row and cell check:")
    print(f"  {'36 rows, 36 unique row_ids':<44} {'OK' if unique else 'MISMATCH'}")
    if not unique:
        failures.append("row ids")
    cells = 0
    complete = 0
    for row in written:
        parts = row["row_id"].split("-")
        village = by_slug[parts[2]]
        sex = parts[3]
        expected_n = village["male"] if sex == "MALE" else village["female"]
        expected_pos = village["male_pos"] if sex == "MALE" else village["female_pos"]
        if int(row["n_examined"]) == expected_n and int(row["n_affected"]) == expected_pos:
            cells += 1
        if all(row.get(column, "").strip() for column in
               ("country", "place", "population", "sex", "year", "phenotype", "table", "source",
                "link", "verification", "notes")):
            complete += 1
    cells_ok = cells == 36
    fields_ok = complete == 36
    print(f"  {'36 rows, 72 printed counts match the cells':<44} {cells}/36   "
          f"{'OK' if cells_ok else 'MISMATCH'}")
    print(f"  {'36 rows carry every descriptive field':<44} {complete}/36   "
          f"{'OK' if fields_ok else 'MISMATCH'}")
    if not cells_ok:
        failures.append("cell counts")
    if not fields_ok:
        failures.append("descriptive fields")

    # 2. Totals against the printed total and province rows.
    male_n = sum(int(row["n_examined"]) for row in written if row["sex"] == "Male")
    female_n = sum(int(row["n_examined"]) for row in written if row["sex"] == "Female")
    male_pos = sum(int(row["n_affected"]) for row in written if row["sex"] == "Male")
    female_pos = sum(int(row["n_affected"]) for row in written if row["sex"] == "Female")

    province: dict[str, list[int]] = {}
    for row in written:
        village = by_slug[row["row_id"].split("-")[2]]
        totals = province.setdefault(village["province"], [0, 0, 0, 0])
        column = 0 if row["sex"] == "Male" else 1
        totals[column] += int(row["n_examined"])
        totals[column + 2] += int(row["n_affected"])

    print()
    print("reconciliation against the printed totals:")
    check_equal("examined male", male_n, 964, failures)
    check_equal("examined female", female_n, 1079, failures)
    check_equal("examined total", male_n + female_n, 2043, failures)
    check_equal("Phongsaly examined", sum(province["Phongsaly"][:2]), 426, failures)
    check_equal("Savannakhet examined", sum(province["Savannakhet"][:2]), 924, failures)
    check_equal("Champasak examined", sum(province["Champasak"][:2]), 693, failures)
    check_equal("positives male", male_pos, 63, failures)
    check_equal("positives female", female_pos, 27, failures)
    check_equal("positives total (63 + 27)", male_pos + female_pos, 90, failures)
    check_equal("Savannakhet positives", sum(province["Savannakhet"][2:]), 48, failures)
    check_equal("Champasak positives", sum(province["Champasak"][2:]), 42, failures)
    check_equal("Phongsaly positives", sum(province["Phongsaly"][2:]), 0, failures)

    genotype = [sum((village[key] or 0) for village in VILLAGES)
                for key in ("hemi", "het", "homo")]
    genotype_ok = sum(genotype) == 90 == male_pos + female_pos
    print(f"  {'genotype ' + ' + '.join(str(n) for n in genotype):<28} {sum(genotype):>6}   "
          f"equals positives 90   {'OK' if genotype_ok else 'MISMATCH'}")
    if not genotype_ok:
        failures.append("genotype sum")
    # The table's asterisk: one Kiatngong male is heterozygous and is counted with the females in
    # the heterozygous column. That is why 62 hemizygous males against 63 male positives, and
    # 17 heterozygous plus 11 homozygous females against 27 female positives, both balance.
    check_equal("male 62 hemi + 1 het male", genotype[0] + 1, 63, failures)
    check_equal("female 17 het + 11 homo - 1", genotype[1] + genotype[2] - 1, 27, failures)

    # 3. Every printed village percentage, recomputed from the pair of sex rows.
    print()
    print("printed village rates, each recomputed from the pair of sex rows:")
    for village in VILLAGES:
        if village["pct"] is None:
            continue
        calculated = ((village["male_pos"] + village["female_pos"])
                      / (village["male"] + village["female"]) * 100)
        check_pct(village["village"], calculated, village["pct"], 0.06, failures)

    # 4. Every printed allelic frequency, recomputed from the genotype columns.
    print()
    print("printed allelic frequencies, each recomputed from the genotype columns:")
    for village in VILLAGES:
        if village["allelic"] is None:
            continue
        hemi, het, homo = village["hemi"] or 0, village["het"] or 0, village["homo"] or 0
        calculated = ((hemi + het + 2 * homo)
                      / (village["male"] + 2 * village["female"]) * 100)
        check_pct(village["village"], calculated, village["allelic"], 0.0055, failures,
                  decimals=2)

    # 5. The rates printed in the Results text.
    print()
    print("rates printed in the Results text, each recomputed:")
    text_rates = [
        ("Phongsaly share", 426 / 2043 * 100, 20.9),
        ("Savannakhet share", 924 / 2043 * 100, 45.2),
        ("Champasak share", 693 / 2043 * 100, 33.9),
        ("male share", male_n / 2043 * 100, 47.2),
        ("female share", female_n / 2043 * 100, 52.8),
        ("Savannakhet positives", 48 / 924 * 100, 5.2),
        ("Champasak positives", 42 / 693 * 100, 6.1),
    ]
    for label, calculated, printed in text_rates:
        check_pct(label, calculated, printed, 0.06, failures)

    print()
    print("pct_printed carries no value on any of the 36 rows: the source prints one both-sex rate "
          "per village,")
    print("and a both-sex rate over a sex row's own counts is the mismatch this check is built to "
          "refuse.")

    print()
    if failures:
        print(f"MISMATCH: {len(failures)} check(s) failed: {', '.join(failures)}")
        return 1
    print("PASS: 36 rows, every printed total and every printed percentage recompute.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
