# Nature's trials — protective / dual-effect alleles on gnomAD v4

A small public table from **gnomAD v4** (807,162 people, ~786 million SNVs).

These are known, naturally occurring spellings where one copy can **protect** (or lower risk) and two copies can **cost** — or where breaking a “disease gene” is actually helpful (PCSK9). Frequencies are **joint / Total** from gnomAD v4.1.1. Ancestry groups are gnomAD’s genetic ancestry labels, **not countries**.

This is **not** a new discovery. It is **not** an analysis of all 786 million variants. It is **not** medical advice.

## Why this slice

Most gnomAD rows are noise for a map. Dual-effect / protective alleles are the rows a medicine might copy. PCSK9 inhibitor drugs already did. Sickle (HBB rs334) is the textbook case: one copy and malaria; two copies and sickle cell disease.

Context: a public 22 Aug 2026 note on mapping naturally occurring alleles in gnomAD v4, including inadvertent effects such as sickle vs malaria. This repo is a starter layer for that kind of map — not affiliated with Origin Genomics or any lab.

## Files

| File | What it is |
|---|---|
| `historical-surveys/` | **second dataset.** 33 historical haemoglobinopathy survey rows from 14 papers, 1925-1965, with pages, quotes and the check against what the atlas already holds |
| `data/protective_alleles.csv` | 3 variants: joint AC, AN, AF, homozygotes |
| `data/ancestry_af.csv` | Same, split by 10 genetic ancestry groups (no XX/XY) |
| `figures/hbb_rs334_ancestry.png` | HBB rs334 AF by ancestry |
| `screenshots/` | gnomAD variant pages used as source |
| `docs/index.html` | One-page visual (open in a browser) |
| `scripts/fetch_gnomad.py` | Re-pull numbers from the official gnomAD API |
| `scripts/plot_hbb.py` | Rebuild the chart |

## The three variants

1. **HBB rs334 — `11-5227002-T-A` (p.Glu7Val, c.20A>T)**  
   Joint AF **0.002652** (4,272 alleles, **40** homozygotes). About **5%** of African/African American alleles; ~0 in East Asian and Finnish. Use **T-A**, not T-G.

2. **PCSK9 rs11591147 — `1-55039974-G-T` (p.Arg46Leu / R46L)**  
   Joint AF **0.014868** (23,500 alleles, **226** homozygotes). Lower LDL. Drugs copy this biology. Use **G-T**, not G-A.

3. **APP rs63750847 — `21-25897620-C-T` (p.Ala673Thr / A673T)**  
   Joint AF **0.000188** (303 alleles, **0** homozygotes). Icelandic allele reported to lower Alzheimer risk (Jonsson et al., *Nature* 2012). Concentrated in Finnish and other European groups.

## How to rerun

```bash
pip install pandas matplotlib
python scripts/fetch_gnomad.py
python scripts/plot_hbb.py
```

Method: gnomAD v4 only; joint numbers; AF = AC / AN as on the browser; screenshots in `screenshots/`. If one rsID hits two alleles, the **protein change** decides.

## Limits

- Not a systematic screen of protective alleles in all of gnomAD.
- Not AlphaFold, not embryo editing, not a clinical test.
- ClinVar labels live on the linked variant pages.

Built by Manpreet Bola. Public gnomAD v4 data (Broad Institute).
