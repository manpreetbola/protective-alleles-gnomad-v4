#!/usr/bin/env python3
"""Audit sex composition for the promotable G6PD rows.

genomeOS issue #150 forbids inferring sex composition from a population label, and the
X-linked denominator rule turns on it: a male-only sample gives ac/an directly with no
assumption, a pooled sample cannot promote without sex-level accounting.

So this classifies every promotable G6PD row from what the row itself records, and leaves
anything unstated as unresolved rather than guessing:

  male_only   the row states males, boys, men, or a hemizygous denominator
  both_sexes  the row states both sexes, or states a female count alongside a male count
  not_stated  nothing in the row says either way; unresolved, not promotable yet

Writes pilot/genomeos/g6pd_sex_audit.csv and prints the summary.

Run: python scripts/audit_g6pd_sex.py
"""
import csv
import glob
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
OUT = os.path.normpath(os.path.join(HERE, "..", "pilot", "genomeos", "g6pd_sex_audit.csv"))

SKIP = {"era_backlog.csv", "leads.csv", "sources.csv", "india_1966_review_leads.csv"}
TEXT_FIELDS = ("sex", "population", "sampling_frame", "notes", "quote", "test_method")

MALE = re.compile(r"\b(male|males|men|boys|boy|schoolboys|hemizygous|males only)\b", re.I)
FEMALE = re.compile(r"\b(female|females|women|girls|girl)\b", re.I)
BOTH = re.compile(r"\b(both sex|both sexes|either sex|all subjects|newborns|neonates|"
                  r"cord blood|consecutive births|children)\b", re.I)


def classify(row):
    """Return (class, the text that justifies it)."""
    sexfield = str(row.get("sex", "")).strip()
    parts = []
    for f in TEXT_FIELDS:
        v = str(row.get(f, "")).strip()
        if v:
            parts.append((f, v))

    # 1. an explicit sex column wins
    if sexfield:
        low = sexfield.lower()
        if low in ("male", "m", "males", "men"):
            return "male_only", f"sex column = {sexfield!r}"
        if low in ("female", "f", "females", "women"):
            return "female_only", f"sex column = {sexfield!r}"
        if low in ("both", "both sexes", "all", "mixed", "mf"):
            return "both_sexes", f"sex column = {sexfield!r}"

    # 2. then the free text
    for f, v in parts:
        if f == "sex":
            continue
        if MALE.search(v) and not FEMALE.search(v):
            return "male_only", f"{f}: {v[:120]!r}"
    for f, v in parts:
        if f == "sex":
            continue
        if MALE.search(v) and FEMALE.search(v):
            return "both_sexes", f"{f}: {v[:120]!r}"
    for f, v in parts:
        if f == "sex":
            continue
        if FEMALE.search(v) and not MALE.search(v):
            return "female_only", f"{f}: {v[:120]!r}"
        if BOTH.search(v):
            return "both_sexes", f"{f}: {v[:120]!r}"
    return "not_stated", ""


def main():
    recs = []
    for path in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
        name = os.path.basename(path)
        if name in SKIP:
            continue
        with open(path, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                p = (r.get("phenotype") or "").lower()
                if not (("g6pd" in p) or ("glucose" in p) or ("favism" in p)):
                    continue
                n = str(r.get("n_examined", "")).strip()
                c = str(r.get("n_affected", "")).strip()
                pct = str(r.get("pct_printed", "")).strip()
                if not (n and c):
                    continue
                try:
                    ni, ci = int(float(n)), int(float(c))
                    pf = float(pct.replace("%", "").strip())
                except Exception:
                    continue
                if abs(ci / ni * 100.0 - pf) > max(0.051, pf * 0.011):
                    continue
                cls, why = classify(r)
                recs.append({
                    "row_id": r.get("row_id", ""), "ledger_file": name,
                    "country": r.get("country", ""), "place": r.get("place", ""),
                    "year": r.get("year", ""), "phenotype": r.get("phenotype", ""),
                    "n_examined": ni, "n_affected": ci, "pct_printed": pct,
                    "sex_class": cls, "sex_evidence": why,
                    "hemizygous_derivation_applies": "yes" if cls == "male_only" else "no",
                    "promotable": "yes" if cls == "male_only" else "no_pending_sex_accounting",
                })

    fields = ["row_id", "ledger_file", "country", "place", "year", "phenotype",
              "n_examined", "n_affected", "pct_printed", "sex_class", "sex_evidence",
              "hemizygous_derivation_applies", "promotable"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in recs:
            w.writerow(r)

    tally = Counter(r["sex_class"] for r in recs)
    print("promotable G6PD rows audited:", len(recs))
    for k in ("male_only", "both_sexes", "female_only", "not_stated"):
        if tally[k]:
            print("  %-12s %d" % (k, tally[k]))
    print()
    print("by file:")
    per = Counter((r["ledger_file"], r["sex_class"]) for r in recs)
    for (f, cls), n in sorted(per.items()):
        print("  %-34s %-12s %d" % (f, cls, n))
    print()
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
