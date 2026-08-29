#!/usr/bin/env python3
"""
fetch_gnomad.py — pull joint (Total) allele counts for protective / dual-effect
alleles from the official gnomAD v4 GraphQL API and write the repo CSVs.

Data source: https://gnomad.broadinstitute.org/api  (dataset: gnomad_r4)
Numbers in data/*.csv come from the official API. AF is not returned directly
on the joint aggregate, so it is computed as AC / AN (identical to what the
gnomAD browser displays in the Total column).

Usage:
    python scripts/fetch_gnomad.py

Outputs:
    data/protective_alleles.csv   — one row per variant (joint/Total numbers)
    data/ancestry_af.csv          — one row per variant x genetic ancestry group
                                     (XX/XY sex rows and empty ancestry ids skipped)
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request

API = "https://gnomad.broadinstitute.org/api"
DATASET = "gnomad_r4"
SLEEP_BETWEEN_VARIANTS = 7  # seconds, be polite to the public API

# Genetic ancestry groups as displayed on the variant page (left column order).
# XX / XY sex-stratified rows are intentionally excluded from the CSV.
PAGE_ORDER = ["afr", "mid", "remaining", "amr", "sas", "nfe", "asj", "eas", "fin", "ami"]
LABELS = {
    "afr": "African/African American",
    "mid": "Middle Eastern",
    "remaining": "Remaining",
    "amr": "Admixed American",
    "sas": "South Asian",
    "nfe": "European (non-Finnish)",
    "asj": "Ashkenazi Jewish",
    "eas": "East Asian",
    "fin": "European (Finnish)",
    "ami": "Amish",
}

VARIANTS = [
    {
        "gene": "HBB",
        "rsid": "rs334",
        "variant_id": "11-5227002-T-A",
        "expected_protein": "p.Glu7Val",
        "benefit": "heterozygote = sickle cell trait; malaria protection (the classic dual-effect allele)",
        "cost": "homozygous = sickle cell disease (HbS)",
        "notes": "ClinVar: hemoglobin S. Sickle-vs-malaria example. 40 joint homozygotes in v4.1.1.",
    },
    {
        "gene": "PCSK9",
        "rsid": "rs11591147",
        "variant_id": "1-55039974-G-T",
        "expected_protein": "p.Arg46Leu",
        "benefit": "lower LDL cholesterol; PCSK9 inhibitor drugs copy this biology",
        "cost": "not a typical disease",
        "notes": "Loss-of-function R46L. 226 joint homozygotes at ~1.5% AF with no obvious disease phenotype in gnomAD.",
    },
    {
        "gene": "APP",
        "rsid": "rs63750847",
        "variant_id": "21-25897620-C-T",
        "expected_protein": "p.Ala673Thr",
        "benefit": "reported lower Alzheimer risk (Iceland A673T)",
        "cost": "",
        "notes": "MANE transcript ENST00000346798.8. A673T = the Icelandic protective allele (Jonsson et al., Nature 2012).",
    },
]

QUERY = """
query Variant($variantId: String!, $dataset: DatasetId!) {
  variant(variantId: $variantId, dataset: $dataset) {
    variantId
    rsid
    rsids
    reference_genome
    transcript_consequences {
      gene_symbol
      major_consequence
      hgvsp
      hgvsc
      is_mane_select
    }
    joint {
      ac
      an
      homozygote_count
      populations {
        id
        ac
        an
        homozygote_count
      }
    }
  }
}
"""


def fmt_af(ac, an):
    """AF = AC / AN, formatted without scientific notation (e.g. 0.00003909)."""
    if not an:
        return ""
    af = ac / an
    return f"{af:.8f}".rstrip("0").rstrip(".")


def gql(variant_id, retries=2, wait=15):
    body = json.dumps(
        {"query": QUERY, "variables": {"variantId": variant_id, "dataset": DATASET}}
    ).encode()
    req = urllib.request.Request(
        API, data=body, headers={"Content-Type": "application/json", "Accept": "application/json"}
    )
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries:
                print(f"  429 rate limited, waiting {wait}s ...", file=sys.stderr)
                time.sleep(wait)
                continue
            return {"errors": [{"message": f"HTTP {e.code}: {e.read().decode()[:300]}"}]}
        except Exception as e:
            if attempt < retries:
                print(f"  transient error {e!r}, retrying ...", file=sys.stderr)
                time.sleep(wait)
                continue
            return {"errors": [{"message": str(e)}]}
    return {"errors": [{"message": "unknown failure"}]}


def main():
    variant_rows = []
    ancestry_rows = []

    for i, meta in enumerate(VARIANTS):
        if i > 0:
            print(f"sleeping {SLEEP_BETWEEN_VARIANTS}s between variants ...")
            time.sleep(SLEEP_BETWEEN_VARIANTS)

        vid = meta["variant_id"]
        print(f"== {meta['gene']} {meta['rsid']} {vid}")
        res = gql(vid)

        if "errors" in res or not res.get("data", {}).get("variant"):
            print(f"  ERROR: variant not available in gnomAD v4 joint: {res.get('errors')}")
            variant_rows.append(
                {
                    "gene": meta["gene"],
                    "rsid": meta["rsid"],
                    "variant_id": vid,
                    "protein_change": "",
                    "cdna_change": "",
                    "benefit": meta["benefit"],
                    "cost": meta["cost"],
                    "joint_ac": "",
                    "joint_an": "",
                    "joint_af": "",
                    "joint_homozygotes": "",
                    "notes": "not in gnomAD v4 joint",
                }
            )
            continue

        v = res["data"]["variant"]
        j = v["joint"]

        # protein change from the MANE Select transcript consequence
        protein, cdna = "", ""
        for tc in v.get("transcript_consequences") or []:
            if tc.get("is_mane_select") and tc.get("gene_symbol") == meta["gene"]:
                protein = tc.get("hgvsp") or ""
                cdna = tc.get("hgvsc") or ""
                break
        if protein != meta["expected_protein"]:
            print(f"  WARNING: expected {meta['expected_protein']} but MANE shows {protein}")

        joint_af = fmt_af(j["ac"], j["an"])
        print(
            f"  joint AC={j['ac']} AN={j['an']} AF={joint_af} homozygotes={j['homozygote_count']}"
        )

        variant_rows.append(
            {
                "gene": meta["gene"],
                "rsid": meta["rsid"],
                "variant_id": vid,
                "protein_change": protein,
                "cdna_change": cdna,
                "benefit": meta["benefit"],
                "cost": meta["cost"],
                "joint_ac": j["ac"],
                "joint_an": j["an"],
                "joint_af": joint_af,
                "joint_homozygotes": j["homozygote_count"],
                "notes": meta["notes"],
            }
        )

        pops = {p["id"]: p for p in j.get("populations") or []}
        for aid in PAGE_ORDER:
            p = pops.get(aid)
            if not p or not p.get("an"):  # skip empty ancestry ids
                continue
            ancestry_rows.append(
                {
                    "gene": meta["gene"],
                    "rsid": meta["rsid"],
                    "variant_id": vid,
                    "ancestry_id": aid,
                    "ancestry_label": LABELS[aid],
                    "ac": p["ac"],
                    "an": p["an"],
                    "af": fmt_af(p["ac"], p["an"]),
                    "homozygotes": p["homozygote_count"],
                }
            )
        time.sleep(1)

    var_path = "data/protective_alleles.csv"
    anc_path = "data/ancestry_af.csv"
    with open(var_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "gene", "rsid", "variant_id", "protein_change", "cdna_change",
                "benefit", "cost", "joint_ac", "joint_an", "joint_af",
                "joint_homozygotes", "notes",
            ],
        )
        w.writeheader()
        w.writerows(variant_rows)
    with open(anc_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "gene", "rsid", "variant_id", "ancestry_id", "ancestry_label",
                "ac", "an", "af", "homozygotes",
            ],
        )
        w.writeheader()
        w.writerows(ancestry_rows)

    print(f"wrote {var_path} ({len(variant_rows)} rows)")
    print(f"wrote {anc_path} ({len(ancestry_rows)} rows)")


if __name__ == "__main__":
    main()
