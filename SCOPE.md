# SCOPE

## Included

- **Dataset:** gnomAD v4.1.1 only (GRCh38). All frequencies are **joint /
  Total** column numbers — exome or genome alone are never used when joint
  exists.
- **Variants (3):**
  - HBB rs334 (11-5227002-T-A, p.Glu7Val) — sickle / malaria
  - PCSK9 rs11591147 (1-55039974-G-T, p.Arg46Leu) — LDL protection
  - APP rs63750847 (21-25897620-C-T, p.Ala673Thr) — Alzheimer protection
- **Fields per variant:** joint AC, AN, AF, homozygote count; per-ancestry
  AC/AN/AF/homozygotes for the 10 genetic ancestry groups (XX/XY sex rows
  and empty ancestry ids excluded).
- **Method:** browser confirmation of each variant page (screenshots in
  `screenshots/`) + the official gnomAD GraphQL API
  (https://gnomad.broadinstitute.org/api, dataset `gnomad_r4`) via
  `scripts/fetch_gnomad.py`. AF = AC/AN, matching the browser display.
- **Artifacts:** two CSVs, one bar chart, three screenshots, one-page HTML.

## Excluded

- AlphaFold (structural biology is out of scope here).
- A full 786M-variant dump or systematic protective-allele screen — this is
  a 3-variant starter slice.
- Germline / embryo how-to, gene editing, or any clinical application.
- Exome-only or genome-only frequencies; GRCh37 / gnomAD v2 / ExAC numbers.
- XX/XY sex-stratified rows (kept out of `data/ancestry_af.csv` by design).
- Any invented or interpolated frequency: if a number is not on the page or
  from the official API, it is not in this repo.

## Non-goals (says it twice, on purpose)

This is not a discovery claim, not medical advice, and not a product. It is a
reproducible starting point in the exact format requested.
