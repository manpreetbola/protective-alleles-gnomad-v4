#!/usr/bin/env python3
"""build_thalassaemia_truth_pr: turn the validated 123-row table into the golden test 3 reference path.

What issue #515's ruling asked for (bschilder, 2026-12-19):

  * the 123 rows, modelled on the CFTR truth table of PR #498: a reference module and a committed CSV
    with closed vocabularies and tests, rows entering as `automated_proposal` / `pending`;
  * geography joining P0 (registry population ids from the #516 literature route), not gazetteer
    proposals;
  * the radius rule stated with each row.

This script writes into ./thalassaemia_truth_pr/:

  thalassaemia_screening_truth.csv    123 rows, truth table
  thalassaemia_screening_populations.tsv   114 reviewed literature populations (the #516 input)
  thalassaemia_screening_aliases.tsv       114 aliases for them

The coordinate, radius and provenance are the ones already audited in promotable_geocode.csv; the
`lit-` population id prefix becomes the `literature-` prefix that #516's adapter requires.
"""
from __future__ import annotations

import csv
import glob
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "thalassaemia_truth_pr"

ISO3 = {"India": "IND", "China": "CHN", "Iraq": "IRQ", "Cyprus": "CYP", "Greece": "GRC",
        "Italy": "ITA", "Malaysia": "MYS", "Oman": "OMN"}

#: Resolved on 2026-12-18: NCBI ID converter for PMC links, PubMed esummary for 1620378, Europe PMC
#: for the Dohuk paper, DOI lookup for 10.1159/000206518. The three reports with no identifier keep
#: the URL and leave both blank.
IDS = {
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC1013759/": ("745215", "10.1136/jmg.15.6.443"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC1049450/": ("4045955", "10.1136/jmg.22.4.288"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC1588975/": ("4695698", "10.1136/bmj.2.5857.38"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC1716305/": ("13171373", ""),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC1814047/": ("14102772", "10.1136/bmj.1.5387.875"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC2927789/": ("20838487", "10.4103/0971-6866.64941"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC3185996/": ("22460244", "10.1007/s12687-010-0016-y"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC3537975/": ("23086467", "10.1007/s12687-012-0114-0"),
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC4161880/": ("25183384", "10.1186/1471-2458-14-905"),
    "https://pubmed.ncbi.nlm.nih.gov/1620378/": ("1620378", ""),
    "https://doi.org/10.1159/000206518": ("6419531", "10.1159/000206518"),
    "https://iris.who.int/handle/10665/117880": ("20795420", "10.26719/2010.16.4.381"),
    "https://applications.emro.who.int/emhj/0202/emhj_1996_2_2_315_319.pdf": ("", ""),
    "https://applications.emro.who.int/emhj/0706/emhj_2001_7_6_1004_1011.pdf": ("", ""),
    "https://hq.moh.gov.my/bpkk/images/Penerbitan/Laporan_Tahunan_2019_BPKK.pdf": ("", ""),
}

TRUTH_COLUMNS = ["source_record_id", "variant_id", "population_id", "place", "iso3", "lat", "lon",
                 "radius_km", "radius_rule", "design_class", "design_detail", "assay", "n_tested",
                 "carriers", "carrier_frequency", "count_basis", "date_lower", "date_upper", "source",
                 "source_url", "source_pmid", "source_doi", "reading_level", "note"]

POPULATION_COLUMNS = ["population_id", "lat", "lon", "uncertainty_radius_km", "location_type",
                      "provenance", "biocultural_notice"]

ALIAS_COLUMNS = ["population_id", "source", "label"]

VARIANT_ID = "phenotype:thalassaemia-trait"


def slug_to_literature(population_id: str) -> str:
    if not population_id.startswith("lit-"):
        raise ValueError(f"unexpected population id {population_id!r}")
    return "literature-" + population_id[4:]


def radius_rule(provenance: str) -> str:
    """The rule that set this row's radius, in words, from the place's audited provenance."""
    head = "half the gazetteer bounding-box diagonal"
    if "radius floored at 10 km" in provenance:
        return head + ", floored at 10 km"
    if "matched a parent administrative unit" in provenance:
        return head + " of the parent administrative unit that matched (not the named settlement)"
    return head


def main() -> int:
    OUT.mkdir(exist_ok=True)

    evidence = list(csv.DictReader((HERE / "promotable_evidence.csv").open(encoding="utf-8")))
    pops = {r["population_id"]: r for r in csv.DictReader(
        (HERE / "promotable_populations.tsv").open(encoding="utf-8"), delimiter="\t")}
    geo = {r["population_id"]: r for r in csv.DictReader(
        (HERE / "promotable_geocode.csv").open(encoding="utf-8"))}

    ledger = {}
    for path in glob.glob(str(ROOT / "data" / "*.csv")):
        for row in csv.DictReader(open(path, encoding="utf-8")):
            if row.get("row_id"):
                ledger[row["row_id"]] = row

    truth = []
    for e in evidence:
        rid = e["source_record_id"]
        pop_id = e["population_id"]
        p = pops[pop_id]
        g = geo[pop_id]
        led = ledger[rid]
        link = (led.get("link") or "").strip()
        pmid, doi = IDS.get(link, ("", ""))
        verification = led.get("verification") or ""
        reading = "abstract" if verification.lstrip().upper().startswith("PARTIAL") else "full_text"

        design_detail = (led.get("population") or "").strip()
        if not design_detail:
            design_detail = "; ".join(x for x in [(led.get("sampling_frame") or "").strip(),
                                                   (led.get("test_method") or "").strip()] if x)

        truth.append({
            "source_record_id": rid,
            "variant_id": VARIANT_ID,
            "population_id": slug_to_literature(pop_id),
            "place": g["place"],
            "iso3": ISO3[led["country"]],
            "lat": p["lat"],
            "lon": p["lon"],
            "radius_km": p["uncertainty_radius_km"],
            "radius_rule": radius_rule(p["provenance"]),
            "design_class": e["sampling_design"],
            "design_detail": design_detail,
            "assay": e["assay"],
            "n_tested": e["n_individuals"],
            "carriers": e["carriers"],
            "carrier_frequency": f"{float(str(led['pct_printed']).replace('%','').replace('\u00b7','.').strip())/100:.6f}",
            "count_basis": "reported",
            "date_lower": e["date_lower"],
            "date_upper": e["date_upper"],
            "source": (led.get("source") or "").strip(),
            "source_url": link,
            "source_pmid": pmid,
            "source_doi": doi,
            "reading_level": reading,
            "note": " ".join((led.get("notes") or "").split())[:400],
        })

    truth.sort(key=lambda r: (r["iso3"], r["place"], r["source_record_id"]))
    with (OUT / "thalassaemia_screening_truth.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=TRUTH_COLUMNS)
        w.writeheader()
        w.writerows(truth)

    used = sorted({r["population_id"] for r in truth})
    out_pops, out_aliases = [], []
    for pid in used:
        old = "lit-" + pid[len("literature-"):]
        p = pops[old]
        g = geo[old]
        prov = g.get("display_name") or ""
        prov = f"gazetteer match for {g['place']!r} in {g['country']}; query {g['query']!r}; " \
               f"matched {prov[:120]!r}; bounding box {g['bounding_box']}"
        if "radius floored at 10 km" in p["provenance"]:
            prov += "; radius floored at 10 km"
        if "matched a parent administrative unit" in p["provenance"]:
            prov += "; matched a parent administrative unit, not the named settlement"
        out_pops.append({
            "population_id": pid, "lat": p["lat"], "lon": p["lon"],
            "uncertainty_radius_km": p["uncertainty_radius_km"],
            "location_type": "sampling", "provenance": prov, "biocultural_notice": "",
        })
        out_aliases.append({"population_id": pid, "source": "literature", "label": g["place"]})

    with (OUT / "thalassaemia_screening_populations.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=POPULATION_COLUMNS, delimiter="\t")
        w.writeheader()
        w.writerows(out_pops)
    with (OUT / "thalassaemia_screening_aliases.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=ALIAS_COLUMNS, delimiter="\t")
        w.writeheader()
        w.writerows(out_aliases)

    print(f"truth rows {len(truth)}; populations {len(out_pops)}; aliases {len(out_aliases)}")
    print("distinct sources:", len({r['source'] for r in truth}))
    print("no pmid:", sum(1 for r in truth if not r["source_pmid"]), "rows;",
          "no doi:", sum(1 for r in truth if not r["source_doi"]))
    print("reading_level:", {v: sum(1 for r in truth if r['reading_level'] == v) for v in ('full_text', 'abstract')})
    print("design_class:", {v: sum(1 for r in truth if r['design_class'] == v) for v in sorted({r['design_class'] for r in truth})})
    print("assay:", {v: sum(1 for r in truth if r['assay'] == v) for v in sorted({r['assay'] for r in truth})})
    print("radius_rule:", {v: sum(1 for r in truth if r['radius_rule'] == v) for v in sorted({r['radius_rule'] for r in truth})})
    print("unused populations (geocoded but no evidence row):", len(set(pops) - {("lit-" + x[len("literature-"):]) for x in used}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
