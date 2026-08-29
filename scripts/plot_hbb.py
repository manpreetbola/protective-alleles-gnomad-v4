#!/usr/bin/env python3
"""
plot_hbb.py — bar chart of HBB rs334 (sickle) allele frequency by genetic
ancestry group, gnomAD v4.1.1 joint.

Reads data/ancestry_af.csv (filtered to HBB rs334) and writes
figures/hbb_rs334_ancestry.png.

Title note: the x-axis is gnomAD genetic ancestry groups (self-identified +
genetically inferred), NOT countries — a world map needs ancestry, not borders.

Usage:
    python scripts/plot_hbb.py
"""
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HBB_RSID = "rs334"

plt.rcParams.update(
    {
        "figure.facecolor": "#0d1117",
        "axes.facecolor": "#0d1117",
        "axes.edgecolor": "#30363d",
        "axes.labelcolor": "#8b949e",
        "text.color": "#c9d1d9",
        "xtick.color": "#8b949e",
        "ytick.color": "#8b949e",
        "grid.color": "#21262d",
        "font.size": 11,
    }
)

RED = "#f85149"      # the sickle story
GRAY = "#8b949e"     # everything else
ACCENT = "#f0f6fc"

rows = []
with open("data/ancestry_af.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["gene"] == "HBB" and r["rsid"] == HBB_RSID:
            rows.append(r)

# sort descending by AF so the 5% vs 0% story reads left to right
rows.sort(key=lambda r: float(r["af"]), reverse=True)

labels = [r["ancestry_label"] for r in rows]
afs = [float(r["af"]) for r in rows]
homs = [int(r["homozygotes"]) for r in rows]

fig, ax = plt.subplots(figsize=(11, 6))
colors = [RED if lbl == "African/African American" else GRAY for lbl in labels]
bars = ax.bar(labels, afs, color=colors, zorder=3)

ax.set_ylabel("Allele frequency (joint, gnomAD v4.1.1)")
ax.set_title(
    "HBB rs334 (sickle) allele frequency by gnomAD v4 ancestry — not countries",
    fontsize=13,
    fontweight="bold",
    loc="left",
    color=ACCENT,
)
ax.set_ylim(0, max(afs) * 1.25)
ax.grid(axis="y", alpha=0.35, zorder=0)
ax.tick_params(axis="x", rotation=30)

# value labels + homozygote counts
for bar, af, hom in zip(bars, afs, homs):
    if af > 0:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(afs) * 0.015,
            f"{af:.4f}" if af >= 0.001 else f"{af:.5f}",
            ha="center",
            va="bottom",
            fontsize=9,
            color=ACCENT,
        )
        if hom > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() * 0.55,
                f"{hom} homozygotes",
                ha="center",
                va="center",
                fontsize=8,
                color="#0d1117" if bar.get_facecolor()[0] > 0.5 else "#c9d1d9",
            )

fig.text(
    0.07,
    0.02,
    "Source: gnomAD v4.1.1 joint, variant 11-5227002-T-A (rs334) — gnomad.broadinstitute.org/variant/11-5227002-T-A",
    fontsize=8,
    color="#8b949e",
)
fig.text(
    0.07,
    0.9,
    "~5% of African/African American alleles carry sickle HbS; ~0 in East Asian / Finnish.",
    fontsize=10,
    color=RED,
    fontweight="bold",
)

plt.tight_layout(rect=[0, 0.06, 1, 0.92])
plt.savefig("figures/hbb_rs334_ancestry.png", dpi=200, bbox_inches="tight", facecolor="#0d1117")
print("wrote figures/hbb_rs334_ancestry.png")
