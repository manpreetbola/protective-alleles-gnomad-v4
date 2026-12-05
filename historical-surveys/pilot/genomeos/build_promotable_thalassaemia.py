#!/usr/bin/env python3
"""build_promotable_thalassaemia: the rows that need no derivation and no ruling.

`scripts/promotable_counts.py` says 142 thalassaemia rows carry a printed denominator, a printed count,
and a percentage that recomputes from them. Those are the rows that can enter as `count_basis: reported`
with nothing assumed, which is a different claim from the 270 denominators in issue #515.

This writes `pilot/genomeos/promotable_thalassaemia.csv`: one line per promotable row, with the place,
the printed counts, the printed percentage, its source, and a country so the coordinate work can be
scoped.

It does not invent a count, a place or a coordinate. A row whose percentage does not recompute within
the tolerance `scripts/promotable_counts.py` uses is excluded and counted as a refusal, not rounded into
the set.

Usage:
    python pilot/genomeos/build_promotable_thalassaemia.py
"""
from __future__ import annotations

import csv
import glob
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data"
OUT = HERE / "promotable_thalassaemia.csv"

SKIP = {"era_backlog.csv", "leads.csv", "sources.csv", "india_1966_review_leads.csv"}
COLUMNS = ["ledger_row_id", "country", "place", "year", "phenotype", "n_examined", "n_affected",
           "pct_printed", "recomputed", "gap", "source", "link", "table", "ledger_file"]


def bucket(pheno: str) -> str:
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
    return "other"


def number(value: str | None) -> float | None:
    value = (value or "").strip().replace(",", "").replace("\u00b7", ".").replace("%", "")
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def main() -> int:
    promotable, refused = [], []
    for path in sorted(glob.glob(str(DATA / "*.csv"))):
        name = pathlib.Path(path).name
        if name in SKIP or "backup" in name:
            continue
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if bucket(row.get("phenotype") or row.get("condition")) != "thalassaemia":
                    continue
                n, affected, pct = (number(row.get("n_examined")), number(row.get("n_affected")),
                                    number(row.get("pct_printed")))
                if n is None or affected is None or pct is None:
                    continue
                if n <= 0 or affected > n:
                    refused.append((row.get("row_id", ""), "count or denominator impossible"))
                    continue
                recomputed = affected / n * 100
                gap = abs(recomputed - pct)
                # the same tolerance scripts/promotable_counts.py uses, so the two never disagree:
                # one flat half-point of rounding, widened in proportion for large percentages
                if gap > max(0.051, pct * 0.011):
                    refused.append((row.get("row_id", ""), f"{affected}/{n} = {recomputed:.2f} vs {pct}"))
                    continue
                promotable.append({
                    "ledger_row_id": row.get("row_id", ""),
                    "country": row.get("country", ""),
                    "place": row.get("place", ""),
                    "year": row.get("year", ""),
                    "phenotype": row.get("phenotype") or row.get("condition", ""),
                    "n_examined": int(n),
                    "n_affected": int(affected),
                    "pct_printed": pct,
                    "recomputed": f"{recomputed:.2f}",
                    "gap": f"{gap:.3f}",
                    "source": (row.get("source") or "")[:140],
                    "link": row.get("link", ""),
                    "table": row.get("table", ""),
                    "ledger_file": name,
                })

    promotable.sort(key=lambda r: (r["country"], r["place"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(promotable)

    print(f"{len(promotable)} promotable thalassaemia rows -> {OUT.name}")
    print(f"refused: {len(refused)}")
    for row_id, reason in refused[:10]:
        print(f"  {row_id:<34}{reason}")
    print()
    print("by country:")
    counts: dict[str, int] = {}
    for row in promotable:
        counts[row["country"]] = counts.get(row["country"], 0) + 1
    for country, count in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {country:<16}{count:>4}")
    print()
    places = sorted({r["place"] for r in promotable})
    print(f"distinct places: {len(places)}")
    print("first 12:", ", ".join(places[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
