"""Reproduce the ascertainment test. Reads ../data/surveys.csv and prints the table."""
"""Apply the research-proof-engine to the ascertainment claim.

CLAIM: across the historical haemoglobinopathy survey rows, the sampling frame explains a larger share of
the variance in reported carrier frequency than the country does.

Predictions, fixed before computing:
  P1  within a place measured by two frames, the ratio between the two numbers is at least 2.
  P2  eta-squared for frame exceeds eta-squared for country, on all rows and on sickle-cell rows alone.
  P3  the frame effect survives a permutation test at p < 0.05.

Counterexample hunt: a place measured twice by the SAME frame with values far apart, and any frame group
whose spread is as wide as the country spread.
"""
from __future__ import annotations

import csv
import itertools
import pathlib
import random
import statistics

DATA = pathlib.Path(__file__).resolve().parent.parent / "data" / "surveys.csv"
rows = list(csv.DictReader(DATA.read_text(encoding="utf-8").splitlines()))
for row in rows:
    text = str(row["pct_printed"]).replace("·", ".").replace(",", ".")
    try:
        row["pct"] = float(text)
    except ValueError:
        row["pct"] = None
rows = [r for r in rows if r["pct"] is not None]
print(f"rows with a percentage: {len(rows)}")


def eta_squared(values: list[float], labels: list[str]) -> float:
    grand = statistics.fmean(values)
    total = sum((value - grand) ** 2 for value in values)
    if total == 0:
        return 0.0
    groups: dict[str, list[float]] = {}
    for value, label in zip(values, labels):
        groups.setdefault(label, []).append(value)
    between = sum(len(group) * (statistics.fmean(group) - grand) ** 2 for group in groups.values())
    return between / total


def permutation_p(values: list[float], labels: list[str], observed: float, rounds: int = 5000) -> float:
    rng = random.Random(20261130)
    pool = list(labels)
    hits = 0
    for _ in range(rounds):
        rng.shuffle(pool)
        if eta_squared(values, pool) >= observed:
            hits += 1
    return (hits + 1) / (rounds + 1)


def report(title: str, subset: list[dict]) -> None:
    values = [r["pct"] for r in subset]
    print()
    print("=" * 96)
    print(f"{title}  (n = {len(subset)})")
    for grouping in ("sampling_frame", "country", "phenotype"):
        labels = [r[grouping] for r in subset]
        observed = eta_squared(values, labels)
        p = permutation_p(values, labels, observed)
        groups: dict[str, list[float]] = {}
        for value, label in zip(values, labels):
            groups.setdefault(label, []).append(value)
        print(f"  {grouping:16s} eta2 = {observed:5.3f}   permutation p = {p:.4f}   "
              f"groups = {len(groups)}")


report("ALL ROWS", rows)
report("SICKLE-CELL ROWS ONLY", [r for r in rows if r["phenotype"].startswith("sickle")])
report("THALASSAEMIA ROWS ONLY", [r for r in rows if r["phenotype"].startswith("thal")])

print()
print("=" * 96)
print("P1  within-place pairs across frames")
by_place: dict[str, list[dict]] = {}
for row in rows:
    key = row["place"].split(",")[0].strip().lower()
    by_place.setdefault(key, []).append(row)

for place, group in sorted(by_place.items()):
    frames = {r["sampling_frame"] for r in group}
    if len(group) < 2 or len(frames) < 2:
        continue
    values = sorted(r["pct"] for r in group)
    low, high = values[0], values[-1]
    ratio = "infinite (low is 0)" if low == 0 else f"{high / low:.1f}x"
    print(f"  {place[:34]:36s} {[round(v, 2) for v in values]}  ratio {ratio}")
    for row in group:
        print(f"       {row['sampling_frame']:28s} {row['pct']:6.2f}  {row['row_id']}")

print()
print("=" * 96)
print("counterexample hunt: same place, same frame, values far apart")
for place, group in sorted(by_place.items()):
    by_frame: dict[str, list[float]] = {}
    for row in group:
        by_frame.setdefault(row["sampling_frame"], []).append(row["pct"])
    for frame, values in by_frame.items():
        if len(values) > 1 and max(values) - min(values) > 5:
            print(f"  {place[:34]:36s} {frame:28s} {[round(v, 2) for v in values]}")

print()
print("within-frame spread, to compare against within-country spread")
for grouping in ("sampling_frame", "country"):
    groups: dict[str, list[float]] = {}
    for row in rows:
        groups.setdefault(row[grouping], []).append(row["pct"])
    spreads = {name: max(values) - min(values) for name, values in groups.items()}
    print(f"  {grouping}:")
    for name, spread in sorted(spreads.items(), key=lambda kv: -kv[1]):
        print(f"     {name[:34]:36s} spread {spread:6.2f}")
