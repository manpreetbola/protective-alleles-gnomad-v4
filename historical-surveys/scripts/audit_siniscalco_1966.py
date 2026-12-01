#!/usr/bin/env python3
"""audit_siniscalco_1966: check the extracted rows three ways, then match them to the atlas layer.

Three separate questions, and they are not the same question:

1. **Is the phenotype column right?** Table 1 has two traits side by side, Gd(-) then TH(+). A row labelled
   G6PD must carry the Gd(-) percentage and a row labelled thalassaemia must carry the TH(+) one. This
   re-reads the PDF and checks every row against the column it claims.
2. **Is each percentage consistent with a count?** The table prints percentages and denominators and no
   counts. Where the atlas layer holds the same survey with counts, the printed percentage can be checked
   against deficient/males. Disagreement means a transcription error or a different survey.
3. **What is already in the atlas?** The layer holds rows for Italy that cite Siniscalco 1966. Anything
   matched is a re-derivation; only the unmatched rows are new.

Usage:
    python scripts/audit_siniscalco_1966.py
    python scripts/audit_siniscalco_1966.py --atlas <map_g6pd_surveys.csv> --rows <extracted.csv>
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_ROWS = HERE.parent / "data" / "siniscalco_1966_sardinia.csv"
DEFAULT_ATLAS = pathlib.Path(
    r"C:\Users\Bola\vault\genomeos\genomeos-upstream\data\raw\map_g6pd_surveys.csv")
DEFAULT_PDF = pathlib.Path(r"C:\Users\Bola\vault\research\corpus\pdf\10665_262935_PMC2475975.pdf")


def parse_table_one(pdf: pathlib.Path) -> dict[str, tuple[str, str, str, str]]:
    """village slug -> (gd_n, gd_pct, th_n, th_pct), straight from the page 5 text layer."""
    import fitz  # PyMuPDF

    text = fitz.open(pdf)[4].get_text()
    lines = [line.strip() for line in text.splitlines()]
    out: dict[str, tuple[str, str, str, str]] = {}
    index = 0
    while index < len(lines):
        match = re.match(r"^(\d{1,2})\.\s+(.+)$", lines[index])
        if not match:
            index += 1
            continue
        village = match.group(2).strip()
        values = []
        cursor = index + 1
        while cursor < len(lines) and len(values) < 5 and not re.match(r"^\d{1,2}\.\s+", lines[cursor]):
            if lines[cursor]:
                values.append(lines[cursor])
            cursor += 1
        if len(values) == 5:
            out[slug(village)] = (values[1], values[2], values[3], values[4])
        index = cursor
    return out


def slug(name: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "", name.upper())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", default=str(DEFAULT_ROWS))
    parser.add_argument("--atlas", default=str(DEFAULT_ATLAS))
    parser.add_argument("--pdf", default=str(DEFAULT_PDF))
    args = parser.parse_args()

    with pathlib.Path(args.rows).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    print("== 1. phenotype column check ==")
    table = parse_table_one(pathlib.Path(args.pdf))
    print(f"  villages in the PDF table: {len(table)}")
    wrong = []
    for row in rows:
        village = row["row_id"].split("-")[2]
        if village not in table:
            wrong.append((row["row_id"], "village not in the PDF table"))
            continue
        gd_n, gd_pct, th_n, th_pct = table[village]
        if row["row_id"].endswith("G6PD"):
            if (row["n_examined"], row["pct_printed"]) != (gd_n, gd_pct):
                wrong.append((row["row_id"], f"G6PD row carries {row['n_examined']}/{row['pct_printed']}, "
                                             f"table has {gd_n}/{gd_pct} in the Gd(-) column"))
        elif row["row_id"].endswith("-TH"):
            if (row["n_examined"], row["pct_printed"]) != (th_n, th_pct):
                wrong.append((row["row_id"], f"TH row carries {row['n_examined']}/{row['pct_printed']}, "
                                             f"table has {th_n}/{th_pct} in the TH(+) column"))
        else:
            wrong.append((row["row_id"], "row_id has neither -G6PD nor -TH"))
    print(f"  rows checked: {len(rows)}   mismatched: {len(wrong)}")
    for item in wrong[:10]:
        print("   ", item)

    print()
    print("== 2. percentage against the atlas counts ==")
    with pathlib.Path(args.atlas).open(encoding="utf-8", newline="") as handle:
        atlas = [row for row in csv.DictReader(handle)]
    siniscalco = [
        row for row in atlas
        if row.get("country") == "Italy" and "siniscalco" in (row.get("citation") or "").lower()
    ]
    print(f"  atlas rows citing Siniscalco 1966: {len(siniscalco)}")

    # A one-decimal printed percentage cannot be compared to a ratio by subtraction: the paper rounds, and
    # some rows are rounded to the nearest half. The comparison that survives rounding is the implied count.
    # round(pct * n / 100) should equal the atlas's own deficient count.
    mine_buckets: dict[tuple[int, int], list[dict]] = {}
    total_g6pd = 0
    for row in rows:
        if not row["row_id"].endswith("G6PD"):
            continue
        total_g6pd += 1
        n = int(row["n_examined"])
        implied = round(float(row["pct_printed"]) * n / 100.0)
        mine_buckets.setdefault((n, implied), []).append(row)

    atlas_buckets: dict[tuple[int, int], list[dict]] = {}
    for row in siniscalco:
        if row.get("number_males_deficient") in (None, "", "-"):
            continue
        key = (int(row["number_males"]), int(row["number_males_deficient"]))
        atlas_buckets.setdefault(key, []).append(row)

    explained = []
    mine_extra = []
    for key, items in sorted(mine_buckets.items()):
        have = len(atlas_buckets.get(key, []))
        if have >= len(items):
            explained.extend(items)
        else:
            explained.extend(items[:have])
            mine_extra.extend(items[have:])
            print(f"  bucket n={key[0]:>4} deficient={key[1]:>3}: {len(items)} of mine, {have} in the atlas")

    atlas_extra = []
    for key, items in sorted(atlas_buckets.items()):
        have = len(mine_buckets.get(key, []))
        if have < len(items):
            atlas_extra.extend(items[have:])

    print(f"  my G6PD rows whose implied count exists in the atlas: {len(explained)} of {total_g6pd}")
    print(f"  my G6PD rows with no atlas bucket (n, implied count): {len(mine_extra)}")
    print(f"  atlas Siniscalco rows not accounted for by Table 1: {len(atlas_extra)}")

    # the percentage check that is still worth printing: how far the printed figure sits from the ratio
    worst = 0.0
    worst_row = None
    for key in mine_buckets:
        n, deficient = key
        ratio = deficient / n * 100.0
        for row in mine_buckets[key]:
            delta = abs(float(row["pct_printed"]) - ratio)
            if delta > worst:
                worst = delta
                worst_row = (row["row_id"], row["pct_printed"], round(ratio, 2))
    print(f"  largest gap between a printed percentage and its implied ratio: {worst:.2f} points {worst_row}")

    print()
    print("== 3. what is actually new ==")
    if mine_extra:
        print("  my G6PD rows absent from the atlas layer:")
        for row in mine_extra:
            print(f"    {row['row_id']:<34} n={row['n_examined']:>4}  {row['pct_printed']}%  {row['place']}")
    else:
        print("  every G6PD row of mine has an atlas partner: the G6PD half is a re-derivation")
    thalassaemia = [r for r in rows if r["row_id"].endswith("-TH")]
    print()
    print(f"  thalassaemia rows: {len(thalassaemia)}")
    print("  the atlas has no thalassaemia entity, so none of these can already be in a layer")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
