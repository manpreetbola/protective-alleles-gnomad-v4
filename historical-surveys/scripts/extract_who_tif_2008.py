#!/usr/bin/env python3
"""extract_who_tif_2008: the South-East Asia carrier pages of the WHO-TIF meeting report.

Source: Management of haemoglobin disorders: report of a joint WHO-TIF meeting, Nicosia, 16-18 November 2007.
World Health Organization, 2008. WHO IRIS handle 10665/43969. Printed pages 75 and 76, PDF pages 82 and 83.

Both pages are image slides with no text layer, so both were read from 250 dpi page renders. Page 75 carries a
Vietnamese survey by ethnic group and a Hong Kong incidence box. Page 76 carries the Singapore screening
figures and the report's own South-East Asia country table.

**What is recorded, and what is not.** The Vietnamese survey is a 12,928-person study and its per-ethnic-group
carrier rates are measurements, so they are recorded. The Singapore figures are of 1,635 unrelated individuals
and are recorded. The country table on page 76 is the presenter's compilation of ranges from other people's
papers, with no denominators and no sources, so **it is not recorded as data**; it is an index of what to chase
and it is written into the band map instead.

**Two slides in this report disagree about Hong Kong.** Page 75 gives beta-thalassaemia 3.5 per cent; the
country table on page 76 gives 3.6. Both are recorded where they appear and neither is preferred, because the
report does not say which is later or which study each comes from.

Usage:
    python scripts/extract_who_tif_2008.py
"""
from __future__ import annotations

import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "who_tif_2008_se_asia.csv"

SOURCE = (
    "Management of haemoglobin disorders: report of a joint WHO-TIF meeting, Nicosia, 16-18 November 2007. "
    "Geneva: World Health Organization; 2008."
)
LINK = "https://iris.who.int/handle/10665/43969"
VERIFICATION = (
    "VERIFIED: read from 250 dpi page renders of PDF pages 82 and 83 (printed 75 and 76) on 2026-12-02; the "
    "pages are image slides with no text layer"
)

VIETNAM = [
    # ethnic group, HbE %, beta-thal %
    ("Kinh", 4.0, 1.1),
    ("Dao", 0.0, 9.3),
    ("Tay", 3.5, 6.9),
    ("Nung", 1.7, 8.2),
    ("S'Tieng", 44.7, 0.9),
    ("M'Nong", 35.7, 0.2),
    ("Rac Lay", 25.9, 0.0),
    ("E De", 40.2, 1.5),
]

COLUMNS = [
    "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def slug(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())[:12]


def main() -> int:
    rows = []

    def add(row_id, country, place, population, phenotype, n, pct, page, notes=""):
        rows.append({
            "row_id": row_id,
            "country": country,
            "place": place,
            "population": population,
            "year": "2008",
            "phenotype": phenotype,
            "n_examined": n,
            "n_affected": "",
            "pct_printed": pct,
            "table": f"printed page {page}",
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": notes,
        })

    for group, hbe, beta in VIETNAM:
        note = ("the survey is 12,928 people in total; the per-group denominators are not printed, and the "
                "slide also carries alpha-thalassaemia columns that are not recorded here")
        add(f"VN-2008-{slug(group)}-BTHAL", "Viet Nam", f"{group} ethnic group",
            "Ethnic group survey", "beta-thalassaemia trait", "", beta, "75", note)
        if hbe > 0:
            add(f"VN-2008-{slug(group)}-HBE", "Viet Nam", f"{group} ethnic group",
                "Ethnic group survey", "HbE trait", "", hbe, "75", note)

    add("HK-2008-BTHAL", "China", "Hong Kong SAR", "Population incidence", "beta-thalassaemia trait", "",
        3.5, "75", "printed on the page 75 incidence box; page 76 of the same report gives 3.6")
    add("HK-2008-A0", "China", "Hong Kong SAR", "Population incidence", "alpha-thalassaemia (alpha-zero)",
        "", 2.2, "75", "page 75 incidence box")
    add("HK-2008-APLUS", "China", "Hong Kong SAR", "Population incidence", "alpha-thalassaemia (alpha-plus)",
        "", 2.3, "75", "page 75 incidence box")

    add("SG-2008-ALPHA", "Singapore", "Singapore", "1,635 unrelated individuals",
        "alpha-thalassaemia", 1635, 2.92, "76", "")
    add("SG-2008-BTHAL", "Singapore", "Singapore", "1,635 unrelated individuals",
        "beta-thalassaemia trait", 1635, 0.93, "76", "")
    add("SG-2008-HBE", "Singapore", "Singapore", "1,635 unrelated individuals",
        "HbE trait", 1635, 0.64, "76", "")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()
    print("what the Vietnamese survey shows, and why it matters:")
    ranked = sorted(VIETNAM, key=lambda item: -item[1])
    print(f"  HbE ranges from {ranked[0][1]} per cent in the {ranked[0][0]} to "
          f"{min(v[1] for v in VIETNAM)} per cent in the {min(VIETNAM, key=lambda v: v[1])[0]}")
    beta_ranked = sorted(VIETNAM, key=lambda item: -item[2])
    print(f"  beta-thalassaemia ranges from {beta_ranked[0][2]} per cent in the {beta_ranked[0][0]} to "
          f"{min(v[2] for v in VIETNAM)} per cent in the {min(VIETNAM, key=lambda v: v[2])[0]}")
    print("  the lowland Kinh carry HbE at 4.0 per cent while highland groups carry it at 25 to 45,")
    print("  which is the place-level contrast a national average destroys")
    print()
    print("the South-East Asia country table on page 76 is NOT recorded: it is the presenter's compilation of")
    print("ranges from other papers with no denominators and no sources. It belongs in the band map as an")
    print("index, not in the dataset as rows.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
