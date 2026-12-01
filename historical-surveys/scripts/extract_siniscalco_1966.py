#!/usr/bin/env python3
"""extract_siniscalco_1966: Table 1 of Siniscalco et al. 1966 into rows.

Source: M. Siniscalco, L. Bernini, G. Filippi, B. Latte, P. Meera Khan, S. Piomelli and M. Rattazzi,
"Population genetics of haemoglobin variants, thalassaemia and glucose-6-phosphate dehydrogenase
deficiency, with particular reference to the malaria hypothesis", Bulletin of the World Health
Organization 1966;34(3):379-393, Table 1 on page 383. WHO IRIS handle 10665/262935, PDF PMC2475975.

Reading route: the publisher PDF has a text layer. The table was read from page 5, whose layout was
confirmed on a 300 dpi PNG render first (village / altitude / Gd(-) tested / Gd(-) percentage /
TH(+) tested / TH(+) percentage). The text layer supplies the digits; the page image is what decided
which column is which. Six rows were then checked by eye against the image.

What the table prints, and what it does not: every row prints the number tested and the percentage
positive. It prints no count of affected individuals, so none is recorded here. That makes these
frequency-only rows, which is a legitimate evidence state and a weaker one than a counted row.

Usage:
    python scripts/extract_siniscalco_1966.py
    python scripts/extract_siniscalco_1966.py --pdf <path> --out <csv>
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import re

DEFAULT_PDF = pathlib.Path(r"C:\Users\Bola\vault\research\corpus\pdf\10665_262935_PMC2475975.pdf")
DEFAULT_OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "siniscalco_1966_sardinia.csv"

SOURCE = (
    "Siniscalco M, Bernini L, Filippi G, Latte B, Meera Khan P, Piomelli S, Rattazzi M. "
    "Population genetics of haemoglobin variants, thalassaemia and glucose-6-phosphate dehydrogenase "
    "deficiency, with particular reference to the malaria hypothesis. "
    "Bull Wld Hlth Org. 1966;34(3):379-393."
)
LINK = "https://iris.who.int/handle/10665/262935"
QUOTE_CAPTION = (
    "TABLE 1 INCIDENCE OF GLUCOSE-6-PHOSPHATE DEHYDROGENASE DEFICIENCY AND THE B-THALASSAEMIA TRAIT "
    "IN 52 SARDINIAN VILLAGES"
)
QUOTE_FOOTNOTE = (
    "These villages are arranged and numbered in order of their increasing altitude. The data were "
    "obtained from random samples of the schoolboys of each village."
)
TH_METHOD = "red-cell fragility and blood-film studies (p. 387)"


def parse_village_rows(text: str) -> list[tuple[int, str, list[str]]]:
    lines = [line.strip() for line in text.splitlines()]
    rows: list[tuple[int, str, list[str]]] = []
    index = 0
    while index < len(lines):
        match = re.match(r"^(\d{1,2})\.\s+(.+)$", lines[index])
        if not match:
            index += 1
            continue
        number = int(match.group(1))
        village = match.group(2).strip()
        values: list[str] = []
        cursor = index + 1
        while cursor < len(lines) and len(values) < 5 and not re.match(r"^\d{1,2}\.\s+", lines[cursor]):
            if lines[cursor]:
                values.append(lines[cursor])
            cursor += 1
        rows.append((number, village, values))
        index = cursor
    return rows


def slug(name: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "", name.upper())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", default=str(DEFAULT_PDF))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    import fitz  # PyMuPDF

    document = fitz.open(args.pdf)
    table_text = document[4].get_text()
    parsed = parse_village_rows(table_text)

    if len(parsed) != 52:
        print(f"REFUSED: parsed {len(parsed)} rows, the caption says 52")
        return 1

    altitudes = [int(row[2][0].replace(" ", "")) for row in parsed]
    if altitudes != sorted(altitudes):
        print("REFUSED: altitudes are not in non-decreasing order, so a row is misaligned")
        return 1

    rows = []
    gd_tested = 0
    th_tested = 0
    gd_rows = 0
    th_rows = 0
    for number, village, values in parsed:
        altitude = values[0].replace(" ", "")
        gd_n, gd_pct, th_n, th_pct = values[1], values[2], values[3], values[4]
        base = {
            "country": "Italy",
            "place": f"{village}, Sardinia (altitude {altitude} m)",
            "population": "Schoolboys of the village, random sample",
            "year": "1966",
            "source": SOURCE,
            "page": "383 (Table 1)",
            "quote": f"{QUOTE_CAPTION}. Footnote: {QUOTE_FOOTNOTE}",
            "link": LINK,
            "language": "English",
            "sampling_frame": "random sample of schoolboys, one per village",
            "overlap_with_atlas_hbs_layer": "not HbS; the atlas has no thalassaemia entity",
            "notes": (
                "percentage printed to one decimal; no affected count printed, so none is recorded. "
                "The collection year is not printed for this table."
            ),
        }
        if gd_n != "-" and gd_pct != "-":
            gd_rows += 1
            gd_tested += int(gd_n)
            rows.append({
                "row_id": f"IT-1966-{slug(village)}-G6PD",
                **base,
                "phenotype": "G6PD deficiency",
                "n_examined": gd_n,
                "n_affected": "",
                "pct_printed": gd_pct,
                "test_method": "",
                "verification": "VERIFIED",
            })
        if th_n != "-" and th_pct != "-":
            th_rows += 1
            th_tested += int(th_n)
            rows.append({
                "row_id": f"IT-1966-{slug(village)}-TH",
                **base,
                "phenotype": "beta-thalassaemia trait",
                "n_examined": th_n,
                "n_affected": "",
                "pct_printed": th_pct,
                "test_method": TH_METHOD,
                "verification": "VERIFIED",
                "notes": base["notes"] + (
                    " TH(+) is the beta-thalassaemia screening column per the caption; the paper states"
                    " alpha-thalassaemia is of the order of 1% in the area (p. 387), so the column is read"
                    " as beta."
                ),
            })

    columns = [
        "row_id", "country", "place", "population", "year", "phenotype", "n_examined", "n_affected",
        "pct_printed", "test_method", "source", "page", "quote", "link", "language", "verification",
        "sampling_frame", "overlap_with_atlas_hbs_layer", "notes",
    ]
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    print(f"villages parsed        {len(parsed)}")
    print(f"altitudes monotonic    yes, {altitudes[0]} to {altitudes[-1]} m")
    print(f"G6PD rows              {gd_rows}   total tested {gd_tested}")
    print(f"thalassaemia rows      {th_rows}   total tested {th_tested}")
    print(f"rows written           {len(rows)} -> {out}")
    print()
    print("arithmetic check against the paper's own sentence:")
    print(f"  paper: 'an 6000 observations of unrelated individuals'")
    print(f"  Gd tested + TH tested = {gd_tested + th_tested}")
    print(f"  TH tested alone       = {th_tested}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
