#!/usr/bin/env python3
"""Count how many ledger rows can actually promote under genomeOS's literature contract.

The distinction that matters is not "has a denominator". It is whether the source
prints a count. Under docs/literature-evidence-curation.md in genomeOS:

  count_basis = reported               -> promotable, ac_lower must equal ac_upper
  count_basis = frequency_reconstructed -> refused
  counts_from_explicit_integer_fraction -> the only allowlisted count derivation, and a
                                           printed percentage is not an integer fraction

So a row with a denominator and a percentage but no printed count cannot promote, however
good its arithmetic looks. This script reports that split per phenotype bucket.

Run: python scripts/promotable_counts.py
"""
import csv
import glob
import os
import re
import sys
from collections import Counter

DATA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
SKIP = {"era_backlog.csv", "leads.csv", "sources.csv", "india_1966_review_leads.csv"}


def bucket(pheno):
    p = (pheno or "").lower()
    if not p:
        return "no phenotype column"
    if "g6pd" in p or "glucose" in p or "favism" in p:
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
    stats = {b: Counter() for b in
             ("thalassaemia", "G6PD deficiency", "HbS and sickle-cell", "HbE", "HbD",
              "HbCS", "HPFH", "HLA", "no phenotype column", "mixed or none detected")}

    for path in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
        if os.path.basename(path) in SKIP:
            continue
        with open(path, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                b = bucket(r.get("phenotype") or r.get("condition") or "")
                s = stats.setdefault(b, Counter())
                s["rows"] += 1
                n = str(r.get("n_examined", "")).strip()
                c = str(r.get("n_affected", "")).strip()
                pct = str(r.get("pct_printed", "")).strip()
                if n:
                    s["denominator"] += 1
                if n and c:
                    s["counted"] += 1
                    try:
                        ni, ci = int(float(n)), int(float(c))
                        pf = float(pct.replace("%", "").replace("\u00b7", ".").strip())  # middle dot is a decimal point in surveys.csv
                        if abs(ci / ni * 100.0 - pf) <= max(0.051, pf * 0.011):
                            s["promotable"] += 1
                    except Exception:
                        pass
                elif n:
                    s["rate_only"] += 1

    print("%-24s %6s %8s %8s %9s %10s" % ("bucket", "rows", "denom", "counted", "promotable", "rate_only"))
    tot = Counter()
    for b, s in sorted(stats.items(), key=lambda kv: -kv[1]["rows"]):
        if not s["rows"]:
            continue
        print("%-24s %6d %8d %8d %9d %10d" % (
            b[:24], s["rows"], s["denominator"], s["counted"], s["promotable"], s["rate_only"]))
        for k in ("rows", "denominator", "counted", "promotable", "rate_only"):
            tot[k] += s[k]
    print("%-24s %6d %8d %8d %9d %10d" % (
        "TOTAL", tot["rows"], tot["denominator"], tot["counted"], tot["promotable"], tot["rate_only"]))
    print()
    print("promotable means: a printed denominator AND a printed count whose percentage")
    print("recomputes from them, so count_basis can be 'reported' without any derivation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
