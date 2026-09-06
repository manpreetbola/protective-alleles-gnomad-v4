#!/usr/bin/env python3
"""LCT pilot v2 corrections (2026-09-06).

Transforms the v1 dataset pinned by bschilder/genomeOS audit
(commit 7c2b1cc, sha256 7cb47508...) into v2 by fixing four defect
classes found during post-audit review:

  1. longitude cell containing a non-breaking space (Kalash, Pakistan)
  2. duplicated Iranians cohort (identical 4/40 sample listed for both
     Enattah 2007 PMID 17701907 and Enattah 2008 PMID 18179885 in the
     source table; canonical record kept with the earlier publication)
  3. citation text corruption on 7 rows (original_ref replaced by
     "present paper" strings while PMID stayed correct); text realigned
     to the source table's own citation
  4. continent label typo "AustalAsia" -> "AustralAsia" (Papuan row)

Every change is an explicit, asserted row edit. Run from repo root:
    python scripts/make_lct_v2_corrections.py
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OBS = REPO / "data" / "lct_rs4988235_observations.csv"
EXCLUDED = REPO / "data" / "lct_rs4988235_excluded.csv"
CHANGELOG = REPO / "docs" / "lct_v2_changelog.md"

V1_SHA256 = "7cb47508217f6536f76264085ffabb698b9706337be52422076a22b87920594a"
COLS = ["population", "country", "continent", "lat", "lon", "an", "ac",
        "af_reported", "source_type", "pmid", "original_ref", "status_notes"]

# (population, country, an, ac) -> corrected citation text (verbatim source-table label)
REF_FIXES = [
    ("Greeks", "Greece", "200", "18", "Anagnostou et al. (2009) Am J Hum Biol. 21, 217"),
    ("Erzya", "Russia", "60", "16", "Enattah et al. (2007) Am J Hum Genet. 81, 615"),
    ("Moksha", "Russia", "60", "17", "Enattah et al. (2007) Am J Hum Genet. 81, 615"),
    ("Spanish", "Spain", "1718", "663", "Agueda et al. (2010) Caclif Tissue Int. 87, 14"),
    ("Swedes", "Sweden", "784", "578", "Almon et al. (2007) Scand J Gastroenterol. 42, 165"),
    ("Urban Arabs", "Israel", "162", "0", "Ingram et al. (2007) Hum Genet. 120, 779"),
]

DUP_DROP = {  # row removed as duplicate cohort; canonical twin keeps PMID 17701907
    "population": "Iranians", "country": "Iran", "an": "40", "ac": "4",
    "pmid": "18179885",
}
DUP_EXCLUDED_REASON = (
    "duplicate cohort: identical 42-chromosome Iranian sample (4/40) appears for both "
    "Enattah et al. (2007) PMID 17701907 and Enattah et al. (2008) PMID 18179885 in "
    "the Liebert 2017 source table; canonical record kept with the earlier publication. "
    "Moved here in v2, not counted as an independent observation."
)
IRANIANS_KEEP_REF = "Enattah et al. (2007) Am J Hum Genet. 81, 615"

KALASH_LON_FIX = {  # NBSP-prefixed longitude
    "population": "Kalash", "country": "Pakistan",
    "old": "\u00a071.68", "new": "71.68",
}
CONTINENT_FIX = {  # misspelled continent label
    "population": "Papuan", "country": "Papua New Guinea",
    "old": "AustalAsia", "new": "AustralAsia",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> tuple[list[dict[str, str]], str]:
    with path.open(encoding="utf-8", newline="") as fh:  # Path.read_text has no newline arg before 3.13
        text = fh.read()
    eol = "\r\n" if "\r\n" in text else "\n"
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return rows, eol


def save(path: Path, rows: list[dict[str, str]], eol: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLS, lineterminator=eol)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if sha256(OBS) != V1_SHA256:
        raise SystemExit(f"v1 sha mismatch: {sha256(OBS)}")
    rows, eol = load(OBS)
    assert len(rows) == 426, f"expected 426 rows, got {len(rows)}"
    assert list(rows[0].keys()) == COLS

    log: list[str] = []
    log.append("# LCT rs4988235 observations v2 changelog (2026-09-06)")
    log.append("")
    log.append("v1 = commit 7c2b1cc (audited by bschilder/genomeOS, docs/audits/"
               "lct-rs4988235-pilot.json). v2 = this commit. Changes are row-level, "
               "explicit, and reproducible via scripts/make_lct_v2_corrections.py.")
    log.append("")

    def key(row, an=None, ac=None):
        return (row["population"], row["country"], row["an"] if an is None else an,
                row["ac"] if ac is None else ac)

    # --- Fix 1: NBSP longitude (Kalash) ---
    n = 0
    for row in rows:
        if row["population"] == KALASH_LON_FIX["population"] and row["country"] == KALASH_LON_FIX["country"]:
            if row["lon"] == KALASH_LON_FIX["old"]:
                row["lon"] = KALASH_LON_FIX["new"]
                n += 1
    assert n == 1, f"Kalash NBSP fix applied {n} times (expected 1)"
    log.append("## 1. Kalash (Pakistan) longitude non-breaking space")
    log.append("- lon cell started with a non-breaking space (\\xa0 before 71.68). Fixed to `71.68`.")
    log.append("")

    # --- Fix 2: continent typo (Papuan) ---
    n = 0
    for row in rows:
        if row["population"] == CONTINENT_FIX["population"] and row["country"] == CONTINENT_FIX["country"]:
            if row["continent"] == CONTINENT_FIX["old"]:
                row["continent"] = CONTINENT_FIX["new"]
                n += 1
    assert n == 1, f"continent fix applied {n} times (expected 1)"
    log.append("## 2. Continent label typo")
    log.append("- `AustalAsia` -> `AustralAsia` for Papuan / Papua New Guinea (only occurrence of the typo).")
    log.append("")

    # --- Fix 3: drop duplicated Iranians cohort ---
    before = len(rows)
    kept = []
    dropped = None
    for row in rows:
        if (row["population"] == DUP_DROP["population"] and row["country"] == DUP_DROP["country"]
                and row["an"] == DUP_DROP["an"] and row["ac"] == DUP_DROP["ac"]
                and row["pmid"] == DUP_DROP["pmid"]):
            dropped = row
        else:
            kept.append(row)
    assert dropped is not None, "Iranians PMID 18179885 duplicate row not found"
    assert len(kept) == before - 1, "unexpected row count after duplicate removal"
    rows = kept
    log.append("## 3. Duplicated Iranians cohort removed")
    log.append("- Two rows carried identical counts (4/40, table N=42 with no-calls) for Iran / Iranians,")
    log.append("  one citing Enattah et al. (2007) PMID 17701907 and one Enattah et al. (2008)")
    log.append("  PMID 18179885 (the source table lists both). Treated as the same recruited cohort")
    log.append("  re-reported; kept the earlier publication (PMID 17701907) as the canonical record and")
    log.append("  moved the PMID 18179885 row to data/lct_rs4988235_excluded.csv with the reason below.")
    log.append("")
    # canonical Iranians row citation text
    n = 0
    for row in rows:
        if (row["population"] == DUP_DROP["population"] and row["country"] == DUP_DROP["country"]
                and row["an"] == DUP_DROP["an"] and row["ac"] == DUP_DROP["ac"]
                and row["pmid"] == "17701907"):
            row["original_ref"] = IRANIANS_KEEP_REF
            n += 1
    assert n == 1, f"Iranians canonical row fix applied {n} times (expected 1)"

    # --- Fix 4: realign citation text on the 7 affected rows ---
    fixed = []
    for pop, ctry, an, ac, ref in REF_FIXES:
        hits = [row for row in rows if key(row) == (pop, ctry, an, ac)]
        assert len(hits) == 1, f"REF_FIX row {pop}/{ctry}/{an}/{ac} matched {len(hits)} rows"
        row = hits[0]
        old_ref = row["original_ref"]
        row["original_ref"] = ref
        fixed.append((pop, ctry, an, ac, old_ref, ref))
    log.append("## 4. Citation text realigned to the source table (7 rows)")
    log.append("")
    log.append("| population | country | an | ac | pmid | v1 original_ref | v2 original_ref |")
    log.append("|---|---|---|---|---|---|---|")
    for pop, ctry, an, ac, ref in REF_FIXES:
        row = next(r for r in rows if key(r) == (pop, ctry, an, ac))
        log.append(f"| {pop} | {ctry} | {an} | {ac} | {row['pmid']} | (see v1) | {ref} |")
    log.append("")
    log.append("v1 stored `present paper` / `present paper, Mulcare (2006) PhD thesis, UCL` on these")
    log.append("rows while the PMID column kept the true source; the citation text now matches the")
    log.append("PMID. PMID-to-paper identity remains to be re-verified against PubMed during the")
    log.append("curation pass for rows whose source-table citation was ambiguous.")
    log.append("")

    # --- write v2 observations ---
    save(OBS, rows, eol)

    # --- append to excluded file ---
    ex_rows, ex_eol = load(EXCLUDED)
    ex_cols = list(ex_rows[0].keys())
    assert ex_cols == ["population", "country", "continent", "reason"]
    ex_rows.append({
        "population": dropped["population"],
        "country": dropped["country"],
        "continent": dropped["continent"],
        "reason": DUP_EXCLUDED_REASON,
    })
    with EXCLUDED.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=ex_cols, lineterminator=ex_eol)
        writer.writeheader()
        writer.writerows(ex_rows)

    # --- write changelog (explicit LF; write_text would translate to CRLF on Windows) ---
    with CHANGELOG.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(log) + "\n")

    # --- verify ---
    assert len(rows) == 425
    assert sha256(OBS) != V1_SHA256
    from collections import Counter
    cls = Counter()
    for r in rows:
        s = r["status_notes"]
        if s.startswith("approx_count:"):
            cls["frequency_reconstructed"] += 1
        elif s == "exact_count" or s.startswith("CORRECTED"):
            cls["exact"] += 1
        else:
            cls["basis_unresolved"] += 1
    assert cls["exact"] == 276, cls
    assert cls["frequency_reconstructed"] == 116, cls
    assert cls["basis_unresolved"] == 33, cls
    assert sum(1 for r in rows if r["pmid"] == "") == 8
    assert sum(1 for r in rows if r["lon"] != r["lon"].strip()) == 0
    assert sum(1 for r in rows if r["original_ref"].strip() != r["original_ref"]) == 0
    # integrity rule: "present paper" refs must carry PMID 29063188 (Liebert 2017)
    mm = [r for r in rows
          if ("present paper" in r["original_ref"] or "Mulcare (2006)" in r["original_ref"])
          and r["pmid"] and r["pmid"] != "29063188"]
    assert mm == [], [f"{r['population']}/{r['country']} pmid={r['pmid']}" for r in mm]
    assert not any(r["pmid"] == "18179885" and r["population"] == "Iranians"
                   and r["country"] == "Iran" and r["an"] == "40" and r["ac"] == "4"
                   for r in rows)
    conts = sorted(set(r["continent"] for r in rows))
    assert conts == ["Africa", "Asia", "AustralAsia", "Europe", "Middle East"], conts
    assert len(set(tuple(r[c] for c in COLS) for r in rows)) == 425

    print(f"v2 written: {len(rows)} rows (was 426)")
    print(f"count inventory: {dict(cls)}")
    print(f"excluded rows now: {len(ex_rows)}")
    print(f"citation fixes: {len(fixed)} + Iranians canonical ref")
    print(f"changelog: {CHANGELOG}")


if __name__ == "__main__":
    main()
