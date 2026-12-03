#!/usr/bin/env python3
"""Report what the ledger can offer genomeOS, computed from data/.

Prints three things and asserts none of them:
  1. rows per phenotype bucket, with how many carry a printed denominator
  2. which buckets map to an artifact the catalogue already carries
  3. sampling-design coverage against the seven designs in their CARRIER_OBSERVATIONS_SCHEMA
  4. whether any file carries a coordinate

Run: python scripts/genomeos_offer.py
"""
import csv
import glob
import os
import re
import sys
from collections import Counter, defaultdict

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
DATA = os.path.normpath(DATA)

# not extraction data
SKIP = {"era_backlog.csv", "leads.csv", "sources.csv", "india_1966_review_leads.csv"}

# buckets that map onto an artifact the atlas already carries
EXISTS = {
    "HbS and sickle-cell": "hbs-rs334",
    "G6PD deficiency": "phenotype:g6pd-deficiency",
}
BLOCKED = {
    "thalassaemia": "no entity in the catalogue",
    "HbE": "no entity in the catalogue",
    "HbD": "no entity in the catalogue",
    "HbCS": "no entity in the catalogue",
    "HPFH": "no entity in the catalogue",
}

DESIGN_HINTS = [
    ("newborn_screening", r"newborn|nouveau-n|neugeb|cord blood|sang de cordon"),
    ("carrier_screening", r"premarital|pre-marital|couple|pregnant|antenatal|carrier screening|prevention programme|screening programme"),
    ("healthy_reference", r"blood donor|donor|healthy|reference"),
    ("clinical_case", r"patient|hospital|case"),
    ("clinical_control", r"control"),
    ("population_random", r"random|population sample|schoolchild|village|province|region|district|woreda"),
]


def bucket(pheno):
    p = (pheno or "").lower()
    if not p:
        return "no phenotype column"
    if "g6pd" in p or "glucose" in p or "favism" in p or "dehydrogenase" in p:
        return "G6PD deficiency"
    if "sickle" in p or "hbs" in p or "drepan" in p:
        return "HbS and sickle-cell"
    if "thal" in p:
        return "thalassaemia"
    if re.search(r"\bhbe\b|hbe ", p):
        return "HbE"
    if re.search(r"\bhbd\b|hbd ", p):
        return "HbD"
    if "hbcs" in p or "constant spring" in p:
        return "HbCS"
    if "hpfh" in p:
        return "HPFH"
    if re.search(r"hla|hl-a", p):
        return "HLA"
    return "mixed or none detected"


def main():
    rows = Counter()
    denom = Counter()
    files = defaultdict(set)
    years = defaultdict(list)
    coord_files = []
    design = Counter()

    for path in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
        name = os.path.basename(path)
        if name in SKIP:
            continue
        with open(path, encoding="utf-8") as fh:
            rdr = csv.DictReader(fh)
            cols = rdr.fieldnames or []
            recs = list(rdr)
        if any(re.search(r"^(lat|latitude|lon|longitude|coord|geohash|radius)", c, re.I) for c in cols):
            coord_files.append(name)
        for r in recs:
            b = bucket(r.get("phenotype") or r.get("condition") or "")
            rows[b] += 1
            files[b].add(name)
            if str(r.get("n_examined", "")).strip():
                denom[b] += 1
            m = re.match(r"(\d{4})", str(r.get("year", "")).strip())
            if m:
                years[b].append(int(m.group(1)))
            text = " ".join(str(r.get(k, "")) for k in ("population", "sampling_frame"))
            hit = "convenience"
            for d, pat in DESIGN_HINTS:
                if re.search(pat, text, re.I):
                    hit = d
                    break
            design[hit] += 1

    print("%-26s %6s %8s %6s %s" % ("bucket", "rows", "with n", "files", "years"))
    for b, n in rows.most_common():
        ys = years[b]
        print("%-26s %6d %8d %6d %s" % (b[:26], n, denom[b], len(files[b]),
                                        f"{min(ys)}-{max(ys)}" if ys else "-"))
    print("%-26s %6d %8d %6d" % ("TOTAL", sum(rows.values()), sum(denom.values()),
                                 len(set().union(*files.values()))))

    ok = sum(denom[b] for b in EXISTS)
    ok_rows = sum(rows[b] for b in EXISTS)
    blocked_thal_rows, blocked_thal_denom = rows["thalassaemia"], denom["thalassaemia"]
    other_blocked = sum(denom[b] for b in BLOCKED if b != "thalassaemia")

    print()
    print("rows whose phenotype maps to an artifact that already exists: %d (%d with a denominator)" % (ok_rows, ok))
    for b, art in EXISTS.items():
        print("   %-22s -> %-28s %4d rows, %4d with a denominator" % (b, art, rows[b], denom[b]))
    print("rows blocked on a missing entity:")
    for b, why in BLOCKED.items():
        print("   %-22s -> %-28s %4d rows, %4d with a denominator" % (b, why, rows[b], denom[b]))
    print("   thalassaemia is %d of the blocked denominators, the other four are %d together"
          % (blocked_thal_denom, other_blocked))

    print()
    print("sampling design coverage:")
    for d, n in design.most_common():
        print("   %-22s %d" % (d, n))

    print()
    print("files carrying a coordinate column: %d %s" % (len(coord_files), coord_files or ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
