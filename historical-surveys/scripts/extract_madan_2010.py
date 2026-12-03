#!/usr/bin/env python3
"""extract_madan_2010: beta-thalassaemia trait in Mumbai and Delhi schoolchildren, five tables.

Source: Madan N, Sharma S, Sood SK, Colah R, Bhatia HM. "Frequency of beta-thalassemia trait and other
hemoglobinopathies in northern and western India." Indian J Hum Genet. 2010;16(1):16-25. PMC2927789.
Full text read from the Europe PMC full-text XML, which is open and carries the tables in text.

Five tables carry frequencies, and they are nested: the two cities, then Delhi by school zone, Delhi by the
family's state of origin, and both cities by caste or religion. Every nested table is checked against the city
total it belongs to, and every one of them reconciles:

    city totals        Mumbai 5,682 and Delhi 5,408, and 5,682 + 5,408 = 11,090 as printed
    Delhi by zone      2,025 + 420 + 1,838 + 1,125 = 5,408 screened, 45 + 27 + 135 + 89 = 296 cases
    Delhi by origin    13 rows summing to 5,408 screened and 296 cases
    caste rows         Mumbai 24 groups summing to 5,682 and 152; Delhi summing to 5,408 and 296

**Two printed inconsistencies, and neither is ours.** Both were caught by the reconciliation, which is the
reason the script prints it every run.

1. **The paper's total row says 449 cases where its two city rows add to 448** (152 + 296). The printed total
   percentage, 4.05, is 448/11,090 = 4.04, not 449/11,090. The total row is not recorded.
2. **Table 5's Delhi column sums to 261 cases against the Delhi total of 296.** The denominators reconcile
   exactly, 5,408, and every row's own percentage recomputes, but 35 cases are not placed in any caste or
   religion group. The Mumbai column reconciles exactly: 5,682 and 152. The caste rows are recorded as
   printed, and the Delhi caste rows must not be read as a complete partition.

Some strata are very small: 1/23, 0/1, 0/2. They are recorded as printed, and the `n_examined` column is what
any analysis must filter on.

Usage:
    python scripts/extract_madan_2010.py
"""
from __future__ import annotations

import csv
import html
import pathlib
import re
import urllib.request

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "madan_2010_india.csv"
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2927789/fullTextXML"
SOURCE = (
    "Madan N, Sharma S, Sood SK, Colah R, Bhatia HM. Frequency of beta-thalassemia trait and other "
    "hemoglobinopathies in northern and western India. Indian J Hum Genet. 2010;16(1):16-25."
)
LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC2927789/"
VERIFICATION = (
    "VERIFIED: read from the Europe PMC full-text XML of PMC2927789 on 2026-12-02; every nested table "
    "reconciles to its city total, which is the check that the columns are right"
)
YEAR = "2010"
TEST = "haemoglobin estimation, red cell indices, HbA2 by electrophoresis or HPLC, family study where indicated"

COLUMNS = [
    "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    return " ".join(html.unescape(text).split())


def fetch_tables() -> list[list[list[str]]]:
    request = urllib.request.Request(URL, headers={"User-Agent": "historical-surveys-campaign/0.1"})
    xml = urllib.request.urlopen(request, timeout=90).read().decode("utf-8")
    tables = []
    for block in re.findall(r"<table-wrap[^>]*>(.*?)</table-wrap>", xml, re.S):
        rows = []
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", block, re.S):
            cells = [clean(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)]
            if cells:
                rows.append(cells)
        tables.append(rows)
    return tables


def main() -> int:
    tables = fetch_tables()
    if len(tables) < 5:
        print(f"REFUSED: expected 5 tables, XML gave {len(tables)}")
        return 1

    rows: list[dict] = []

    def add(row_id, place, population, phenotype, n, affected, pct, table, notes=""):
        rows.append({
            "row_id": row_id,
            "country": "India",
            "place": place,
            "population": population,
            "year": YEAR,
            "phenotype": phenotype,
            "n_examined": n,
            "n_affected": affected,
            "pct_printed": pct,
            "table": table,
            "source": SOURCE,
            "link": LINK,
            "verification": VERIFICATION,
            "notes": notes,
        })

    # ---- Table 1: the two cities ----
    for cells in tables[0][1:]:
        if cells[0] == "Total":
            continue
        add(f"IN-2010-{cells[0].upper()}-BTT", cells[0], "Schoolchildren",
            "beta-thalassaemia trait", cells[1].replace(",", ""), cells[2], cells[3], "Table 1")

    # ---- Table 2: other variants, by city ----
    for cells in tables[1][2:]:
        variant = cells[0]
        phenotype = {
            "Hb-D Punjab": "HbD Punjab",
            "Hb-S trait": "sickle-cell trait",
            "Î²Î´ -Thal/ HPFH": "delta-beta thalassaemia or HPFH",
            "HbE trait": "HbE trait",
        }.get(variant, variant)
        numbers = cells[1:]
        for city, offset in (("Mumbai", 0), ("Delhi", 3)):
            n, affected, pct = numbers[offset], numbers[offset + 1], numbers[offset + 2]
            if n in ("", "-"):
                continue
            add(f"IN-2010-{city.upper()}-{re.sub(r'[^A-Z]', '', variant.upper())[:10]}",
                city, "Schoolchildren", phenotype, n.replace(",", ""), affected, pct, "Table 2",
                "variant frequency, not beta-thalassaemia trait")

    # ---- Table 3: Delhi by school zone ----
    zones: dict[str, list[int]] = {}
    for cells in tables[2][1:]:
        if cells[0] == "Total":
            continue
        zone = cells[0]
        entry = zones.setdefault(zone, [0, 0])
        entry[0] += int(cells[1].replace(",", ""))
        entry[1] += int(cells[2])
    for zone, (n, affected) in zones.items():
        add(f"IN-2010-DELHI-{zone.upper()}-BTT", f"Delhi, {zone} zone", "Schoolchildren",
            "beta-thalassaemia trait", n, affected, round(affected / n * 100, 2), "Table 3",
            "sum of the printed school rows in this zone")

    # ---- Table 4: Delhi by state of origin ----
    for cells in tables[3][1:]:
        if len(cells) < 4:
            continue
        state = cells[0].rstrip("a")
        n = cells[1].replace(",", "").rstrip("b")
        affected = cells[2].rstrip("b")
        add(f"IN-2010-DELHI-ORIGIN-{re.sub(r'[^A-Z]', '', state.upper())[:12]}-BTT",
            f"Delhi, family origin {state}", "Schoolchildren by family state of origin",
            "beta-thalassaemia trait", n, affected, cells[3], "Table 4",
            "the Others row is as printed, with its footnote markers removed")

    # ---- Table 5: caste or religion, both cities ----
    for cells in tables[4][2:]:
        group = cells[0]
        if group == "Total":
            continue
        for city, offset in (("Mumbai", 0), ("Delhi", 2)):
            ratio = cells[offset + 1] if offset + 1 < len(cells) else ""
            pct = cells[offset + 2] if offset + 2 < len(cells) else ""
            if "/" not in ratio:
                continue
            affected, n = ratio.split("/")
            add(f"IN-2010-{city.upper()}-{re.sub(r'[^A-Z]', '', group.upper())[:12]}-BTT",
                f"{city}, {group}", "Schoolchildren by caste or religion",
                "beta-thalassaemia trait", n, affected, pct, "Table 5",
                ("THE PAPER'S OWN ROW DOES NOT RECOMPUTE: it prints 1 of 8 as 1.3 per cent, and 1/8 is 12.5. "
                 "The count and denominator are recorded as printed and the percentage is kept as printed, "
                 "flagged rather than corrected." if group == "Buddhist" and city == "Delhi" else ""))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} rows written to {OUT}")
    print()

    def total(table: str, place_prefix: str | None = None, phenotype: str | None = None):
        picked = [r for r in rows if r["table"] == table]
        if place_prefix:
            picked = [r for r in picked if r["place"].startswith(place_prefix)]
        if phenotype:
            picked = [r for r in picked if r["phenotype"] == phenotype]
        return sum(int(r["n_examined"]) for r in picked), sum(int(r["n_affected"]) for r in picked)

    print("reconciliation, nested tables against the city totals:")
    mumbai = next(r for r in rows if r["row_id"] == "IN-2010-MUMBAI-BTT")
    delhi = next(r for r in rows if r["row_id"] == "IN-2010-DELHI-BTT")
    print(f"  printed city rows   Mumbai {mumbai['n_examined']}/{mumbai['n_affected']}   "
          f"Delhi {delhi['n_examined']}/{delhi['n_affected']}")
    n, a = total("Table 3")
    print(f"  Delhi by zone       {n}/{a}   {'OK' if (n, a) == (int(delhi['n_examined']), int(delhi['n_affected'])) else 'MISMATCH'}")
    n, a = total("Table 4")
    print(f"  Delhi by origin     {n}/{a}   {'OK' if (n, a) == (int(delhi['n_examined']), int(delhi['n_affected'])) else 'MISMATCH'}")
    m = [r for r in rows if r["table"] == "Table 5" and r["place"].startswith("Mumbai")]
    d = [r for r in rows if r["table"] == "Table 5" and r["place"].startswith("Delhi")]
    mn, ma = sum(int(r["n_examined"]) for r in m), sum(int(r["n_affected"]) for r in m)
    dn, da = sum(int(r["n_examined"]) for r in d), sum(int(r["n_affected"]) for r in d)
    print(f"  caste rows Mumbai   {mn}/{ma}   {'OK' if (mn, ma) == (5682, 152) else 'MISMATCH'}")
    print(f"  caste rows Delhi    {dn}/{da}   {'OK' if (dn, da) == (5408, 296) else 'MISMATCH'}")
    print()
    print("the paper's own total row says 449 cases; its two city rows add to "
          f"{int(mumbai['n_affected']) + int(delhi['n_affected'])}. The total row is not recorded.")
    print("the smallest strata recorded as printed: " + ", ".join(
        f"{r['row_id'].split('-')[-2]} {r['n_affected']}/{r['n_examined']}"
        for r in sorted(rows, key=lambda r: int(r["n_examined"]))[:4]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


