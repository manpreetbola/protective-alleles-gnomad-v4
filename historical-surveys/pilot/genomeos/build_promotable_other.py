#!/usr/bin/env python3
"""build_promotable_other: the 121 promotable rows that map to artifacts the atlas already has.

The thalassaemia half of the promotable set is done: 142 rows, 123 in the contract shape, blocked only on
an entity name. This is the other half, and it needs no name.

  G6PD deficiency  -> phenotype:g6pd-deficiency   (exists)
  sickle-cell trait -> chr11-5227002-T-A, rs334   (exists)

Promotable uses the same rule as scripts/promotable_counts.py: a printed denominator, a printed count, and
a percentage that recomputes from them within that script's tolerance. Nothing is derived.

Writes `promotable_g6pd_hbs.csv` with a `bucket` column so the two groups can be handled separately
downstream.

Usage:
    python pilot/genomeos/build_promotable_other.py
"""
from __future__ import annotations

import csv
import glob
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data"
OUT = HERE / "promotable_g6pd_hbs.csv"

SKIP = {"era_backlog.csv", "leads.csv", "sources.csv", "india_1966_review_leads.csv"}
COLUMNS = ["ledger_row_id", "bucket", "country", "place", "year", "phenotype", "sex", "n_examined",
           "n_affected", "pct_printed", "recomputed", "gap", "source", "link", "table",
           "population", "ledger_file"]


def bucket(pheno: str) -> str | None:
    p = (pheno or "").lower()
    if "g6pd" in p or "glucose" in p or "favism" in p or "dehydrogenase" in p:
        return "G6PD"
    if "sickle" in p or "hbs" in p or "drepan" in p:
        return "HbS"
    return None


def number(value: str | None) -> float | None:
    value = (value or "").strip().replace(",", "").replace("\u00b7", ".").replace("%", "")
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def main() -> int:
    rows = []
    for path in sorted(glob.glob(str(DATA / "*.csv"))):
        name = pathlib.Path(path).name
        if name in SKIP or "backup" in name:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                b = bucket(row.get("phenotype") or row.get("condition"))
                if b is None:
                    continue
                n, affected, pct = (number(row.get("n_examined")), number(row.get("n_affected")),
                                    number(row.get("pct_printed")))
                if n is None or affected is None or pct is None or n <= 0 or affected > n:
                    continue
                recomputed = affected / n * 100
                gap = abs(recomputed - pct)
                if gap > max(0.051, pct * 0.011):
                    continue
                rows.append({
                    "ledger_row_id": row.get("row_id", ""),
                    "bucket": b,
                    "country": row.get("country", ""),
                    "place": row.get("place", ""),
                    "year": row.get("year", ""),
                    "phenotype": row.get("phenotype") or row.get("condition", ""),
                    "sex": row.get("sex", ""),
                    "n_examined": int(n),
                    "n_affected": int(affected),
                    "pct_printed": pct,
                    "recomputed": f"{recomputed:.2f}",
                    "gap": f"{gap:.3f}",
                    "source": (row.get("source") or "")[:140],
                    "link": row.get("link", ""),
                    "table": row.get("table", ""),
                    "population": (row.get("population") or row.get("sampling_frame") or "")[:160],
                    "ledger_file": name,
                })

    rows.sort(key=lambda r: (r["bucket"], r["country"], r["place"]))
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} promotable G6PD and HbS rows -> {OUT.name}")
    for b in ("G6PD", "HbS"):
        sub = [r for r in rows if r["bucket"] == b]
        places = sorted({r["place"] for r in sub})
        print(f"  {b}: {len(sub)} rows, {len(places)} places")
        sexes = {}
        for r in sub:
            sexes[r["sex"].strip() or "(blank)"] = sexes.get(r["sex"].strip() or "(blank)", 0) + 1
        print(f"      sex: {sexes}")
    mixed = [r for r in rows if "with" in r["phenotype"].lower() or "/" in r["phenotype"]]
    print(f"\n  mixed phenotypes among them: {len(mixed)}")
    for r in mixed[:6]:
        print(f"    {r['ledger_row_id']:<36}{r['phenotype'][:50]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
