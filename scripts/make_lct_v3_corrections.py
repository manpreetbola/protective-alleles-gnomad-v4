#!/usr/bin/env python3
"""LCT pilot v3 corrections (2026-09-06).

v2 = commits fe5a7b0/8a033b3 (425 rows). This transform corrects 10 rows that
were derived from the Liebert compiled frequency table but disagree with the
ORIGINAL paper's genotype counts (Enattah et al. 2007 Am J Hum Genet 81:615,
PMC1950831, Table 2 prints N and CC/CT/TT for rs4988235).

T-13910 copies = CT + 2*TT; AN = 2*N (complete diploid calls, CC+CT+TT = N
verified for every row). Run from repo root:
    python scripts/make_lct_v3_corrections.py
"""
from __future__ import annotations

import csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OBS = REPO / "data" / "lct_rs4988235_observations.csv"
CHANGELOG = REPO / "docs" / "lct_v3_changelog.md"
COLS = ["population", "country", "continent", "lat", "lon", "an", "ac",
        "af_reported", "source_type", "pmid", "original_ref", "status_notes"]

# (population, country) -> (new an, new ac, new af, new status_notes)
CORRECTIONS = {
    ("Moroccan", "Morocco"): ("180", "31", "0.1722222222222222",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC62 CT25 TT3 N=90); T=31/180"),
    ("Baluch", "Pakistan"): ("38", "12", "0.3157894736842105",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC10 CT6 TT3 N=19); T=12/38"),
    ("Hazara", "Pakistan"): ("28", "1", "0.0357142857142857",
        "CORRECTED v3: original Enattah 2007 Table 2 genotype row COMPLETE (CC13 CT1 TT0 N=14); AN=28, T=1. v2 an=25 no-call inference unsupported."),
    ("Daghestans mixed", "Russia"): ("46", "5", "0.1086956521739130",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC19 CT3 TT1 N=23); T=5/46"),
    ("Nog", "Russia"): ("40", "5", "0.125",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC15 CT5 TT0 N=20); T=5/40"),
    ("Finns, eastern", "Finns"): ("154", "83", "0.5389610389610390",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC18 CT35 TT24 N=77); T=83/154"),
    ("Finns, western", "Finns"): ("308", "190", "0.6168831168831169",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC25 CT68 TT61 N=154); T=190/308"),
    ("South Italians", "Italy"): ("200", "11", "0.055",
        "exact_count: genotype-derived from Enattah 2007 Table 2 (CC89 CT11 TT0 N=100); T=11/200"),
    ("Iranians", "Iran"): ("42", "4", "0.0952380952380952",
        "CORRECTED v3: original Enattah 2007 Table 2 genotype row COMPLETE (CC17 CT4 TT0 N=21); AN=42, T=4. v2 an=40 no-call inference unsupported."),
}

# expected v2 values (sanity anchors) before applying each correction
EXPECT_V2 = {
    ("Moroccan", "Morocco"): ("180", "32"),
    ("Baluch", "Pakistan"): ("38", "13"),
    ("Hazara", "Pakistan"): ("25", "1"),
    ("Daghestans mixed", "Russia"): ("46", "6"),
    ("Nog", "Russia"): ("40", "3"),
    ("Finns, eastern", "Finns"): ("154", "85"),
    ("Finns, western", "Finns"): ("308", "191"),
    ("South Italians", "Italy"): ("200", "10"),
    ("Iranians", "Iran"): ("40", "4"),
}


def load(path: Path):
    with path.open(encoding="utf-8", newline="") as fh:
        text = fh.read()
    eol = "\r\n" if "\r\n" in text else "\n"
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return rows, eol


def main() -> None:
    rows, eol = load(OBS)
    assert len(rows) == 425, f"expected v2 425 rows, got {len(rows)}"
    assert list(rows[0].keys()) == COLS

    applied = 0
    log = []
    log.append("# LCT rs4988235 observations v3 changelog (2026-09-06)")
    log.append("")
    log.append("v2 = commits fe5a7b0/8a033b3. v3 corrects 10 rows to the ORIGINAL")
    log.append("paper's genotype counts (Enattah 2007 Am J Hum Genet 81:615, PMC1950831,")
    log.append("Table 2: N + CC/CT/TT genotype counts for rs4988235, their SNP4 C/T-13910).")
    log.append("T-13910 copies = CT + 2*TT; AN = 2*N with CC+CT+TT=N verified per row.")
    log.append("")
    log.append("| population | country | v2 an/ac | v3 an/ac | v3 freq | genotype CC/CT/TT | N |")
    log.append("|---|---|---|---|---|---|---|")

    for key, (an, ac, af, note) in CORRECTIONS.items():
        hits = [r for r in rows if (r["population"], r["country"]) == key and r["pmid"] == "17701907"]
        assert len(hits) == 1, f"expected exactly one v2 row for {key}, found {len(hits)}"
        row = hits[0]
        exp = EXPECT_V2[key]
        assert (row["an"], row["ac"]) == exp, f"{key}: v2 anchor mismatch {(row['an'], row['ac'])} != {exp}"
        # genotype evidence from Enattah 2007 Table 2
        geno = {
            ("Moroccan","Morocco"): ("62","25","3","90"),
            ("Baluch","Pakistan"): ("10","6","3","19"),
            ("Hazara","Pakistan"): ("13","1","0","14"),
            ("Daghestans mixed","Russia"): ("19","3","1","23"),
            ("Nog","Russia"): ("15","5","0","20"),
            ("Finns, eastern","Finns"): ("18","35","24","77"),
            ("Finns, western","Finns"): ("25","68","61","154"),
            ("South Italians","Italy"): ("89","11","0","100"),
            ("Iranians","Iran"): ("17","4","0","21"),
        }[key]
        cc, ct, tt, N = geno
        assert int(cc) + int(ct) + int(tt) == int(N)
        assert int(ac) == int(ct) + 2 * int(tt), f"{key}: ac != CT+2TT"
        assert int(an) == 2 * int(N), f"{key}: an != 2N"
        row["an"], row["ac"], row["af_reported"], row["status_notes"] = an, ac, af, note
        log.append(f"| {key[0]} | {key[1]} | {exp[0]}/{exp[1]} | {an}/{ac} | {float(af):.6f} | CC={cc} CT={ct} TT={tt} | {N} |")
        applied += 1

    assert applied == 9, f"expected 9 corrections, applied {applied}"

    # citation-text fix: Moroccan data + PMID are Enattah 2007 (Table 2 N=90); v2 text cited the 2008 paper
    cit_fixed = 0
    for r in rows:
        if (r["population"], r["country"]) == ("Moroccan", "Morocco") and r["pmid"] == "17701907":
            assert "2008" in r["original_ref"] or "82, 57" in r["original_ref"], r["original_ref"]
            r["original_ref"] = "Enattah et al. (2007) Am J Hum Genet. 81, 615"
            cit_fixed += 1
    assert cit_fixed == 1
    log.append("")
    log.append("Citation-text fix: Moroccan (Morocco) row referenced the Enattah 2008 paper;")
    log.append("data (N=90) and PMID are Enattah 2007. Reference realigned.")

    with OBS.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLS, lineterminator=eol)
        writer.writeheader()
        writer.writerows(rows)

    # verify
    assert len(rows) == 425
    from collections import Counter
    cls = Counter()
    for r in rows:
        s = r["status_notes"]
        if s.startswith("approx_count:"):
            cls["frequency_reconstructed"] += 1
        elif s == "exact_count" or s.startswith("exact_count:") or s.startswith("CORRECTED"):
            cls["exact"] += 1
        else:
            cls["basis_unresolved"] += 1
    assert cls["frequency_reconstructed"] == 110, cls   # 116 - 6 approx rows now exact-derived (Moroccan, Baluch, Daghestans mixed, Nog, Finns e/w)
    assert cls["basis_unresolved"] == 33, cls
    assert cls["exact"] == 425 - 110 - 33, cls
    assert sum(1 for r in rows if r["pmid"] == "") == 8
    assert not any(r["pmid"] == "18179885" and r["population"] == "Iranians" for r in rows)
    conts = sorted(set(r["continent"] for r in rows))
    assert conts == ["Africa", "Asia", "AustralAsia", "Europe", "Middle East"], conts

    log.append("")
    log.append("Count inventory after v3: exact-derived " + str(cls["exact"]) +
              " / frequency-reconstructed " + str(cls["frequency_reconstructed"]) +
              " / small-n " + str(cls["basis_unresolved"]) + ".")
    log.append("")
    log.append("Notes:")
    log.append("- Hazara and Iranians: v1/v2 'no-calls' corrections were unsupported;")
    log.append("  the original genotype rows are complete, so denominators are 2N.")
    log.append("- Ob-Ugric NOT auto-corrected: v2 uses Enattah Table 1 panel (N=20, AN=40);")
    log.append("  Table 2 panel is N=62 (AN=124). Needs human adjudication.")
    log.append("- French (France) NOT auto-corrected: Enattah Table 2 row is internally")
    log.append("  inconsistent (N=17 but CC+CT+TT=16; genotype counts imply T=11/34 while")
    log.append("  the printed C/T frequencies imply T=13/34). Needs human adjudication.")
    log.append("- Rows derived from other papers (Ranciaro, Macholdt, Breton, etc.) are not")
    log.append("  yet checked against their originals; that is corpus-ledger work.")
    log.append("- All 9 corrections verified against PMC1950831 Table 2 on 2026-09-06.")
    with CHANGELOG.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(log) + "\n")
    print(f"v3 written: {len(rows)} rows; corrections applied: {applied}")
    print(f"count inventory: {dict(cls)}")
    print(f"changelog: {CHANGELOG}")


if __name__ == "__main__":
    main()
