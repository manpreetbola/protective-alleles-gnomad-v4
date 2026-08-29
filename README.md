# Nature's trials — protective / dual-effect alleles on gnomAD v4

A thin, honest slice of gnomAD v4 (807,162 people, ~786M SNVs): naturally
occurring alleles where carrying the variant looks like it *should* make you
sick — and instead the carrier is protected, or the cost only appears with two
copies.

> "People who should have gotten sick and never did are the real dataset."
> — the line quoted on Cathy Tie's 22 Aug 2026 gnomAD v4 world-map thread

This repo answers her "Dm me your github" with a starter slice in the format
she asked for: her filter (benefit + cost) x v4 **joint** allele frequency x
ancestry x homozygote count, with sickle (HBB rs334) as row 1.

## What's inside

| File | What it is |
|---|---|
| `data/protective_alleles.csv` | 3 variants, joint/Total numbers (AC, AN, AF, homozygotes) |
| `data/ancestry_af.csv` | AC/AN/AF/homozygotes per genetic ancestry group (10 groups, XX/XY rows excluded) |
| `figures/hbb_rs334_ancestry.png` | HBB rs334 AF by ancestry bar chart |
| `screenshots/` | gnomAD variant-page screenshots (rs334, rs11591147, rs63750847) |
| `docs/index.html` | One-page visual (open locally in any browser) |
| `scripts/fetch_gnomad.py` | Re-fetch all numbers from the official gnomAD GraphQL API |
| `scripts/plot_hbb.py` | Rebuild the chart |

## The three variants

1. **HBB rs334 — 11-5227002-T-A (p.Glu7Val)** — sickle hemoglobin. Joint AF
   0.002652 (4,272 alleles, 40 homozygotes). ~5% of African/African American
   alleles, ~0 in East Asian / Finnish. One copy = malaria protection; two
   copies = sickle cell disease. The classic dual-effect allele.
2. **PCSK9 rs11591147 — 1-55039974-G-T (p.Arg46Leu / R46L)** — loss of
   function, lower LDL cholesterol. Joint AF 0.014868 (23,500 alleles, **226
   homozygotes** — people with two copies of a "disease-gene" knockout who
   show no obvious disease in gnomAD). PCSK9 inhibitor drugs copy this
   biology.
3. **APP rs63750847 — 21-25897620-C-T (p.Ala673Thr / A673T)** — the Icelandic
   protective allele, reported to lower Alzheimer risk (Jonsson et al.,
   Nature 2012). Joint AF 0.000188 (303 alleles, 0 homozygotes), concentrated
   in Finnish + European (non-Finnish) ancestries.

## How to rerun

```bash
pip install pandas matplotlib   # chart only; fetch script is stdlib-only

python scripts/fetch_gnomad.py  # pulls joint + populations from the official API
                                # (https://gnomad.broadinstitute.org/api, dataset gnomad_r4)
python scripts/plot_hbb.py      # rebuilds figures/hbb_rs334_ancestry.png
```

Method: gnomAD v4 only; joint/Total numbers (never exome-only); AF computed
as AC/AN exactly as the browser displays it; every number cross-checked
against the variant page screenshot. If an rsID maps to two alleles, the
protein change column decides (e.g. HBB is 11-5227002-**T-A**, never the
T-G allele).

## Honest limits

- **Not a new discovery.** Not 786M variants analysed. No AlphaFold. No
  embryo how-to.
- These three rows are a starter slice, not a systematic screen — a real
  screen of protective/dual-effect alleles across gnomAD v4 would be a much
  bigger project (and a great one to build together).
- **Not medical advice.** Frequencies describe populations, not individuals.
  ClinVar labels (hemoglobin S for rs334, benign/likely benign for R46L) are
  on the linked variant pages.

Built for Cathy Tie (@CathyTie) after her 22 Aug 2026 world-map note. By
Manpreet Bola (@ManpreetBola).
