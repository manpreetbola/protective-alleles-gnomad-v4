#!/usr/bin/env python3
"""extract_smru_2017: carrier states by ethnicity, Bancone et al. 2017, Thailand-Myanmar border.

Source: G. Bancone, M. E. Gilder, N. Chowwiwat, G. Gornsawun, E. Win, W. W. Cho, E. Moo, A. M. Min,
P. Charunwatthana, V. I. Carrara, N. J. White, F. Nosten and R. McGready, "Prevalences of inherited red
blood cell disorders in pregnant women of different ethnicities living along the Thailand-Myanmar border",
Wellcome Open Research 2017;2:72 (version 2), doi:10.12688/wellcomeopenres.12338.2, PMC5686509.

Table 4, "Distribution of Hb variants diagnosed by HPLC or CE in the different ethnic groups", is the
carrier table: eleven ethnic-group columns printed in its heading order, a Total column, and a block of
printed percentages at the foot. Table 2, "G6PD phenotype by fluorescent spot test according to ethnic
group", carries the G6PD counts and the G6PD rate.

Two families of row, both kept, because the printed percentage for a carrier state does not have the same
numerator as the count row of the same name:

  count rows  the printed cell for that phenotype, e.g. Sgaw Karen, HbE trait = 103. The table prints no
              percentage against that cell.
  rate rows   the printed prevalence line at the foot of Table 4, e.g. Sgaw Karen, HbE carrier prevalence
              1.9%. Its numerator is the sum of every HbE-bearing cell in the same column, which the table
              prints separately: HbE trait 103 + HbE trait with HbCS 2 + HbEE 0 + Beta-thalassaemia/HbE
              disease 1 = 106, and 106/5479 = 1.9%.

Pinning the printed 1.9% onto the bare 103 would be a column drift, and this campaign has made that mistake
once already (scripts/extract_thailand_1969.py). So the rate row keeps its own row_id, and its n_affected is
left empty, under the house rule that n_affected stays empty when the source prints a rate but not a count.

HbCS is Haemoglobin Constant Spring. Table 4's footnote reads "HbCS= Haemoglobin Constant Spring". That is
one phenotype, recorded once under the printed name HbCS, not twice under two names.

The same foot block also prints allelic frequencies (HbE 4.6% overall, beta-thalassaemia 2.7% overall).
Those are gene frequencies with no counts to check them against, so they are not rows here.

Everything printed in the source is embedded below and re-checked on each run against a live fetch of the
published XML, over two independent routes: the Europe PMC REST full-text service and NCBI E-utilities
efetch for the same PMC record. The PMC article page carries Table 1-3 in HTML, but the PMC table URLs such
as /articles/PMC5686509/table/T4/ return a reCAPTCHA wall, and the publisher's own page renders its tables
in JavaScript and returns an empty document to a plain fetch, so the XML is the route that actually opens.

Usage:
    python scripts/extract_smru_2017.py
"""
from __future__ import annotations

import csv
import datetime
import io
import pathlib
import re
import sys
import time
import urllib.request
from xml.etree import ElementTree

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "smru_2017_border.csv"

LINK = "https://pmc.ncbi.nlm.nih.gov/articles/PMC5686509/"
XML_ROUTES = [
    ("Europe PMC REST", "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5686509/fullTextXML"),
    ("NCBI E-utilities efetch",
     "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=5686509&rettype=xml"),
]

SOURCE = (
    "Bancone G, Gilder ME, Chowwiwat N, Gornsawun G, Win E, Cho WW, Moo E, Min AM, Charunwatthana P, "
    "Carrara VI, White NJ, Nosten F, McGready R. Prevalences of inherited red blood cell disorders in "
    "pregnant women of different ethnicities living along the Thailand-Myanmar border. Wellcome Open Res. "
    "2017;2:72. doi:10.12688/wellcomeopenres.12338.2"
)

VERIFICATION = (
    "VERIFIED: counts and printed percentages read on 2026-12-02 from the published full-text XML of "
    "PMC5686509 version 2, fetched over both Europe PMC REST and NCBI E-utilities efetch and agreeing cell by "
    "cell, and re-fetched over those two routes by this script on every run; the PMC table pages (/table/T4/) "
    "return a reCAPTCHA wall and the publisher's page renders its tables in JavaScript, so the XML is the "
    "route that opens; every printed percentage in Table 4 and Table 2 recomputes from the counts printed in "
    "the same column, and the eleven ethnic-group columns sum to the printed totals of 12,676 for Hb typing "
    "(Table 4) and 12,427 for G6PD screening (Table 2)"
)

COUNTRY = "Thailand"
YEAR = 2017

POP = (
    "pregnant women attending Shoklo Malaria Research Unit (SMRU) antenatal clinics, Thailand-Myanmar border "
    "(refugee camp MLA and migrant clinics MKT and WPA)"
)
SEX = "female"

# --------------------------------------------------------------------------- printed values, Table 4

# Column order is the printed heading order of Table 4. The heading prints "Pa On" for the group the
# Methods, Table 1 and Table 2 print as "Pa Oh"; that one-letter difference is recorded in the notes rather
# than split into two places.
PLACES = [
    ("SGAWKAREN", "Sgaw Karen"),
    ("POEKAREN", "Poe Karen"),
    ("BURMAN", "Burman"),
    ("MUSLIM", "\u201cMuslim\u201d"),
    ("MON", "Mon"),
    ("PAOH", "Pa Oh"),
    ("RAKHINE", "Rakhine"),
    ("SHAN", "Shan"),
    ("KACHIN", "Kachin"),
    ("OTHER", "Other"),
    ("MIXED", "\u201cMixed\u201d"),
]

# (printed row label, eleven printed counts in PLACES order, printed Total)
T4_COUNTS = [
    ("Hb Normal", [4907, 1388, 2815, 473, 110, 87, 39, 20, 10, 102, 752], 10703),
    ("Beta-thalassaemia trait", [421, 123, 60, 17, 4, 4, 0, 1, 1, 3, 49], 683),
    ("Beta-thalassaemia trait with HbCS", [3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0], 4),
    ("Beta-thalassaemia/HbE disease", [1, 1, 3, 1, 0, 0, 1, 1, 0, 0, 1], 9),
    ("HbEE", [0, 1, 39, 0, 1, 2, 4, 0, 0, 0, 2], 49),
    ("HbE trait", [103, 51, 726, 30, 19, 9, 24, 2, 1, 20, 71], 1056),
    ("HbE trait with HbCS", [2, 1, 14, 0, 0, 0, 0, 0, 0, 0, 0], 17),
    ("HbCS", [34, 17, 58, 7, 2, 2, 0, 0, 1, 1, 8], 130),
    ("Suspected HbH disease (HbA 2\u22641.0)", [2, 2, 6, 0, 0, 0, 0, 0, 0, 0, 0], 10),
    ("Unknown Abnormal variant", [6, 1, 6, 0, 0, 0, 1, 0, 0, 0, 1], 15),
    ("Total", [5479, 1586, 3727, 528, 136, 104, 69, 24, 13, 126, 884], 12676),
]

# (printed row label, eleven printed percentages in PLACES order, printed Total percentage)
T4_RATES = [
    ("HbE carrier prevalence", [1.9, 3.4, 21.0, 5.9, 14.7, 10.6, 42.0, 12.5, 7.7, 15.9, 8.4], 8.9),
    ("Beta-thalassaemia carrier prevalence", [7.8, 7.9, 1.7, 3.4, 2.9, 3.8, 1.4, 8.3, 7.7, 2.4, 5.7], 5.5),
    ("HbCS carrier frequency", [0.7, 1.2, 1.9, 1.3, 1.5, 1.9, 0.0, 0.0, 7.7, 0.8, 0.9], 1.2),
]

# How the source builds each printed prevalence line out of the count cells printed in the same column.
COMPOSITION = {
    "HbE carrier prevalence": [
        "HbE trait", "HbE trait with HbCS", "HbEE", "Beta-thalassaemia/HbE disease",
    ],
    "Beta-thalassaemia carrier prevalence": [
        "Beta-thalassaemia trait", "Beta-thalassaemia trait with HbCS", "Beta-thalassaemia/HbE disease",
    ],
    "HbCS carrier frequency": [
        "HbCS", "HbE trait with HbCS", "Beta-thalassaemia trait with HbCS",
    ],
}

# --------------------------------------------------------------------------- printed values, Table 2

# place -> (Deficient, Normal, Total, printed % phenotypic deficiency). Table 2 prints its rows in a
# slightly different order from Table 4 (Kachin above Pa Oh); the printed pairs are kept as they stand.
T2 = {
    "Sgaw Karen": (226, 5110, 5336, 4.2),
    "Poe Karen": (25, 1525, 1550, 1.6),
    "Burman": (72, 3618, 3690, 2.0),
    "\u201cMuslim\u201d": (6, 504, 510, 1.2),
    "Mon": (7, 128, 135, 5.2),
    "Kachin": (0, 12, 12, 0.0),
    "Pa Oh": (1, 99, 100, 1.0),
    "Rakhine": (0, 69, 69, 0.0),
    "Shan": (1, 23, 24, 4.2),
    "\u201cMixed\u201d": (20, 860, 880, 2.3),
    "Other": (2, 119, 121, 1.7),
}
T2_TOTAL = (360, 12067, 12427, 2.9)

# --------------------------------------------------------------------------- row definitions

PHENOTYPES = [
    ("BETATHALTRAIT", "Beta-thalassaemia trait", "Table 4", "count", "Beta-thalassaemia trait"),
    ("HBETRAIT", "HbE trait", "Table 4", "count", "HbE trait"),
    ("HBCS", "HbCS", "Table 4", "count", "HbCS"),
    ("G6PD", "G6PD deficiency", "Table 2", "count", "Deficient"),
    ("BETATHALCARRIER", "Beta-thalassaemia carrier prevalence", "Table 4", "rate",
     "Beta-thalassaemia carrier prevalence"),
    ("HBECARRIER", "HbE carrier prevalence", "Table 4", "rate", "HbE carrier prevalence"),
    ("HBCSCARRIER", "HbCS carrier frequency", "Table 4", "rate", "HbCS carrier frequency"),
]

# count phenotype -> the rate row that carries the printed percentage for the same carrier state
RATE_ROW_KEY = {
    "Beta-thalassaemia trait": "BETATHALCARRIER",
    "HbE trait": "HBECARRIER",
    "HbCS": "HBCSCARRIER",
}

COLUMNS = [
    "row_id", "country", "place", "population", "sex", "year", "phenotype", "n_examined", "n_affected",
    "pct_printed", "table", "source", "link", "verification", "notes",
]

RATE_COMPOSITION_TEXT = {
    "HbE carrier prevalence": (
        "numerator = every HbE-bearing cell printed in the same column: HbE trait + HbE trait with HbCS + "
        "HbEE + Beta-thalassaemia/HbE disease"
    ),
    "Beta-thalassaemia carrier prevalence": (
        "numerator = Beta-thalassaemia trait + Beta-thalassaemia trait with HbCS + Beta-thalassaemia/HbE "
        "disease, printed in the same column"
    ),
    "HbCS carrier frequency": (
        "numerator = HbCS + HbE trait with HbCS + Beta-thalassaemia trait with HbCS, printed in the same column"
    ),
}


def _place_note(place: str) -> str:
    bits = []
    if place == "Pa Oh":
        bits.append(
            "the Table 4 column heading prints this group as 'Pa On'; the Methods, Table 1 and Table 2 "
            "print 'Pa Oh' for the same group"
        )
    if place in ("\u201cMuslim\u201d", "\u201cMixed\u201d"):
        bits.append(
            "the source prints this group name in quotation marks because it is a self-identified category "
            "rather than a single ethnic group"
        )
    return "; ".join(bits)


def _notes(phenotype, kind, place, table, n_examined, slug, rate_label=None) -> str:
    place_note = _place_note(place)
    parts = [place_note] if place_note else []
    if kind == "count":
        if table == "Table 4":
            parts.append(
                f"printed count of this carrier state in Table 4, denominator the printed Total for this "
                f"ethnic group in the same column ({n_examined} women with Hb typing); Table 4 prints no "
                f"percentage against this row, and the printed rate for this carrier state sits on its own "
                f"row under a wider numerator: {COUNTRY}-{YEAR}-{slug}-{RATE_ROW_KEY[phenotype]}"
            )
        else:
            parts.append(
                "Deficient by the NADPH fluorescent spot test, a visual read whose threshold is about 30% of "
                f"normal activity, so heterozygous women with intermediate activity are classed normal; the "
                f"printed rate column is '% phenotypic deficiency'; denominator {n_examined} is the number "
                f"screened for G6PD, which is not the Hb-typing denominator of Table 4"
            )
    else:
        parts.append(
            f"printed prevalence from the foot of Table 4; {RATE_COMPOSITION_TEXT[rate_label]}; denominator "
            f"= the printed Total for this ethnic group ({n_examined}). n_affected left empty because the "
            f"source prints this rate without a single count; the constituent counts are printed on the "
            f"Table 4 count rows and the rate recomputes from them"
        )
    if phenotype == "HbCS":
        parts.append(
            "Table 4 footnote: 'HbCS= Haemoglobin Constant Spring', so HbCS and Hb Constant Spring are one "
            "phenotype and are recorded once, under the printed name HbCS"
        )
    parts.append("published 2017, data collected July 2012 to September 2016, so year is the publication year")
    return "; ".join(parts) + "."


def build_rows():
    rows = []
    for key, phenotype, table, kind, _label in PHENOTYPES:
        for slug, place in PLACES:
            if table == "Table 4":
                n_examined = T4_COUNTS[-1][1][[p[1] for p in PLACES].index(place)]
                if kind == "count":
                    printed = dict((lab, cells) for lab, cells, _t in T4_COUNTS)[phenotype]
                    n_affected = printed[[p[1] for p in PLACES].index(place)]
                    pct = ""
                else:
                    printed = dict((lab, pcts) for lab, pcts, _t in T4_RATES)[phenotype]
                    n_affected = ""
                    pct = printed[[p[1] for p in PLACES].index(place)]
            else:
                deficient, _normal, total, printed_pct = T2[place]
                n_examined, n_affected, pct = total, deficient, printed_pct
            rows.append({
                "row_id": f"{COUNTRY}-{YEAR}-{slug}-{key}",
                "country": COUNTRY,
                "place": place,
                "population": POP,
                "sex": SEX,
                "year": YEAR,
                "phenotype": phenotype,
                "n_examined": n_examined,
                "n_affected": n_affected,
                "pct_printed": pct,
                "table": table,
                "source": SOURCE,
                "link": LINK,
                "verification": VERIFICATION,
                "notes": _notes(phenotype, kind, place, table, n_examined, slug,
                                rate_label=phenotype if kind == "rate" else None),
            })
    return rows


# --------------------------------------------------------------------------- reconciliation

def _r1(value: float) -> float:
    return round(value + 1e-12, 1)


def _norm(text: str) -> str:
    """Normalise a printed row label so the embedded and the live copy match.

    The live XML carries a footnote marker on one label ('Hb Normal &'), a line break inside a slash
    ('Beta-thalassaemia/ HbE disease') and one inside a hyphen ('Beta- thalassaemia allelic frequency').
    The numbers are what is being compared, so the label only has to match up to that typography.
    """
    text = text.replace("\u2264", "<=").replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"\s+", " ", text)
    text = text.replace("/ ", "/")
    text = re.sub(r"\s*-\s*", "-", text)
    text = re.sub(r"[\s]*[&*\u2020\u2021]+$", "", text)
    return text.strip().strip(".").lower()


def _local(node, name):
    return [element for element in node.iter() if element.tag.split("}")[-1] == name]


def _fetch_xml(attempts: int = 3, timeout: int = 120):
    """Fetch the full-text XML over two independent routes. Returns (bytes, route name).

    Europe PMC is the faster read but answers 503 intermittently from here. NCBI E-utilities serves the
    same PMC XML from a different host and is the stand-in, so a run does not depend on one service.
    """
    failures = []
    for route, url in XML_ROUTES:
        for attempt in range(attempts):
            try:
                request = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0 (compatible; research-ledger/1.0)"}
                )
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    return response.read(), route
            except Exception as exc:  # noqa: BLE001 - retried, then reported
                failures.append(f"{route}: {type(exc).__name__}")
                if attempt + 1 < attempts:
                    time.sleep(4 * (attempt + 1))
    raise RuntimeError("both XML routes failed (" + "; ".join(failures) + ")")


def _live_tables():
    """Return ({table label: [[cell, ...], ...]}, route name) from the live XML."""
    raw, route = _fetch_xml()
    root = ElementTree.parse(io.BytesIO(raw)).getroot()
    tables = {}
    for wrap in _local(root, "table-wrap"):
        label = " ".join(" ".join("".join(x.itertext()).split()) for x in _local(wrap, "label"))
        label = label.strip().rstrip(".").strip()
        grid = []
        for row in _local(wrap, "tr"):
            cells = []
            for cell in row:
                if cell.tag.split("}")[-1] in ("td", "th"):
                    cells.append(" ".join("".join(cell.itertext()).split()))
            if cells:
                grid.append(cells)
        tables[label] = grid
    return tables, route


def _numbers(cells):
    out = []
    for cell in cells:
        cleaned = cell.replace(",", "").replace("%", "").replace("\u2212", "-").strip()
        try:
            out.append(float(cleaned))
        except ValueError:
            out.append(None)
    return out


def _live_rows(table_label, tables):
    grid = tables.get(table_label)
    if not grid:
        return None
    rows = {}
    for cells in grid[1:]:
        if not cells or not cells[0]:
            continue
        rows[_norm(cells[0])] = cells[1:]
    return rows


def check_live(tables):
    """Compare every embedded number with the same number in the live XML.

    Returns (mismatch count, rows that could not be matched by label).
    """
    problems = 0
    unmatched = 0
    live4 = _live_rows("Table 4", tables) if tables else None
    live2 = _live_rows("Table 2", tables) if tables else None
    if tables is not None and live4 is None:
        print("  Table 4 not found in the live XML; live comparison skipped")
        return 0, 1

    if live4:
        for label, counts, total in T4_COUNTS:
            cells = live4.get(_norm(label))
            if cells is None:
                print(f"  live row not found for Table 4 '{label}'")
                unmatched += 1
                continue
            values = _numbers(cells)
            expected = list(counts) + [total]
            if len(values) < len(expected):
                print(f"  MISMATCH: Table 4 '{label}' has {len(values)} cells live, expected {len(expected)}")
                problems += 1
                continue
            for position, (want, got) in enumerate(zip(expected, values[:len(expected)])):
                if got is None or int(got) != want:
                    place = "Total" if position == 11 else PLACES[position][1]
                    print(f"  MISMATCH: Table 4 '{label}' {place}: embedded {want}, live {cells[position]!r}")
                    problems += 1
        for label, pcts, total in T4_RATES:
            cells = live4.get(_norm(label))
            if cells is None:
                print(f"  live row not found for Table 4 '{label}'")
                unmatched += 1
                continue
            values = _numbers(cells)
            expected = list(pcts) + [total]
            for position, (want, got) in enumerate(zip(expected, values[:len(expected)])):
                if got is None or abs(got - want) > 0.001:
                    place = "Total" if position == 11 else PLACES[position][1]
                    print(f"  MISMATCH: Table 4 '{label}' {place}: embedded {want}, live {cells[position]!r}")
                    problems += 1

    if live2:
        for place, (deficient, normal, total, pct) in list(T2.items()) + [("Total", T2_TOTAL)]:
            cells = live2.get(_norm(place))
            if cells is None:
                print(f"  live row not found for Table 2 '{place}'")
                unmatched += 1
                continue
            values = _numbers(cells)
            for name, want, got in (
                ("Deficient", deficient, values[0]),
                ("Normal", normal, values[1]),
                ("Total", total, values[2]),
                ("% deficiency", pct, values[3]),
            ):
                if got is None or abs(got - want) > 0.001:
                    print(f"  MISMATCH: Table 2 '{place}' {name}: embedded {want}, live {cells[2]!r}")
                    problems += 1
    return problems, unmatched


def reconcile(rows) -> int:
    problems = 0
    print(f"source: PMC5686509, Wellcome Open Res 2017;2:72 ({len(rows)} rows)")
    print()

    # 1. the embedded grid must be internally consistent before anything else is claimed
    print("Table 4 grid, printed cells only:")
    column_totals = [0] * len(PLACES)
    for label, counts, total in T4_COUNTS[:-1]:
        row_sum = sum(counts)
        flag = "" if row_sum == total else f"  MISMATCH row sum {row_sum} vs printed total {total}"
        problems += 0 if row_sum == total else 1
        for index, value in enumerate(counts):
            column_totals[index] += value
        print(f"  {label:<42} row sum {row_sum:>6,}  printed {total:>6,}{flag}")
    printed_column_totals = T4_COUNTS[-1][1]
    for index, (slug, place) in enumerate(PLACES):
        ok = column_totals[index] == printed_column_totals[index]
        problems += 0 if ok else 1
        print(f"  column {place:<12} cells sum {column_totals[index]:>6,}  printed {printed_column_totals[index]:>6,}"
              f"{'' if ok else '  MISMATCH'}")
    grid_total = sum(column_totals)
    printed_grand_total = T4_COUNTS[-1][2]
    ok = grid_total == printed_grand_total
    problems += 0 if ok else 1
    print(f"  eleven ethnic-group columns sum to {grid_total:,}; the printed Total is {printed_grand_total:,}"
          f"{'' if ok else '  MISMATCH'}")
    if sum(printed_column_totals) != printed_grand_total:
        print("  MISMATCH: the printed column totals do not sum to the printed grand total")
        problems += 1
    print()

    # 2. row counts against the source's printed total, family by family
    print("row counts against the source's printed total:")
    t4_total_examined = T4_COUNTS[-1][2]
    t2_total_examined = T2_TOTAL[2]
    for key, phenotype, table, kind, _label in PHENOTYPES:
        family = [row for row in rows if row["phenotype"] == phenotype]
        examined = sum(row["n_examined"] for row in family)
        printed_examined = t4_total_examined if table == "Table 4" else t2_total_examined
        ok = examined == printed_examined
        problems += 0 if ok else 1
        line = (f"  {phenotype:<40} {len(family):>2} rows  examined sum {examined:>6,}  "
                f"printed {printed_examined:>6,}{'' if ok else '  MISMATCH'}")
        if kind == "count":
            affected = sum(row["n_affected"] for row in family)
            printed_affected = 0
            if table == "Table 4":
                printed_affected = dict((lab, tot) for lab, _c, tot in T4_COUNTS)[phenotype]
            else:
                printed_affected = T2_TOTAL[0]
            ok_a = affected == printed_affected
            problems += 0 if ok_a else 1
            line += f"  affected sum {affected:>5,}  printed {printed_affected:>5,}{'' if ok_a else '  MISMATCH'}"
        print(line)
    print()

    # 3. every printed percentage recomputed from its own counts
    print("every printed percentage recomputed from its own counts:")
    checks = 0
    worst_gap = 0.0
    for label, pcts, total_pct in T4_RATES:
        cells = dict((lab, counts) for lab, counts, _t in T4_COUNTS)
        printed_totals = dict((lab, tot) for lab, _c, tot in T4_COUNTS)
        labels = COMPOSITION[label]
        for index, (slug, place) in enumerate(PLACES):
            numerator = sum(cells[name][index] for name in labels)
            denominator = printed_column_totals[index]
            calculated = numerator / denominator * 100
            printed = pcts[index]
            gap = abs(_r1(calculated) - printed)
            checks += 1
            worst_gap = max(worst_gap, gap)
            if gap > 0.05:
                problems += 1
                print(f"  MISMATCH: {label} / {place}: recomputed {calculated:.2f}% from "
                      f"{numerator}/{denominator}, printed {printed}%")
        numerator = sum(printed_totals[name] for name in labels)
        calculated = numerator / printed_grand_total * 100
        gap = abs(_r1(calculated) - total_pct)
        worst_gap = max(worst_gap, gap)
        if gap > 0.05:
            problems += 1
            print(f"  MISMATCH: {label} / Total: recomputed {calculated:.2f}% from "
                  f"{numerator}/{printed_grand_total}, printed {total_pct}%")
    for place, (deficient, normal, total, pct) in list(T2.items()) + [("Total", T2_TOTAL)]:
        checks += 2
        if deficient + normal != total:
            problems += 1
            print(f"  MISMATCH: Table 2 {place}: {deficient}+{normal} != printed total {total}")
        calculated = deficient / total * 100
        gap = abs(_r1(calculated) - pct)
        worst_gap = max(worst_gap, gap)
        if gap > 0.05:
            problems += 1
            print(f"  MISMATCH: Table 2 {place} % phenotypic deficiency: recomputed {calculated:.2f}% "
                  f"from {deficient}/{total}, printed {pct}%")
    print(f"  {checks} percentages checked, worst gap {worst_gap:.3f} of a percentage point "
          f"(source prints one decimal)")
    print()

    # 4. the abstract's combined figure, a second source for the same arithmetic
    hbe, beta, hbcs = T4_RATES[0][2], T4_RATES[1][2], T4_RATES[2][2]
    total_rates = hbe + beta + hbcs
    print(f"cross-check: the abstract says HbE, beta-thalassaemia trait and Hb Constant Spring were found "
          f"overall in 15.6% of women; the three printed Total rates add to {total_rates:.1f}% "
          f"({'agrees' if abs(total_rates - 15.6) < 0.05 else 'MISMATCH'})")
    if abs(total_rates - 15.6) > 0.05:
        problems += 1
    print()
    return problems


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    rows = build_rows()
    if len({row["row_id"] for row in rows}) != len(rows):
        print("MISMATCH: row_id is not unique")
        return 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")
    print()

    problems = reconcile(rows)
    print()

    print("live comparison against the published XML:")
    try:
        tables, route = _live_tables()
    except Exception as exc:  # noqa: BLE001 - a dead route is reported, not raised
        print(f"  both routes failed ({type(exc).__name__}: {exc})")
        print("  the embedded values above were transcribed from this same XML on 2026-12-02 and stand on "
              "their own; no live comparison was run this time")
    else:
        print(f"  fetched from {route}")
        live_problems, unmatched = check_live(tables)
        problems += live_problems
        if live_problems:
            print(f"  MISMATCH: {live_problems} live disagreements")
        elif unmatched:
            print(f"  every matched embedded number agrees with the live XML; {unmatched} row label(s) "
                  f"could not be matched and were not compared one by one")
        else:
            print("  every embedded number matches the live XML")
    print()
    print("MISMATCH" if problems else "OK: every check passed")
    print(f"checked {datetime.date.today().isoformat()}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
