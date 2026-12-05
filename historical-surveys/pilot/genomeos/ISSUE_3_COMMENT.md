POSTED to genomeOS/genomeOS issue #3 on 2026-12-04: https://github.com/genomeOS/genomeOS/issues/3#issuecomment-7430590985

This file is the text that was posted. Nothing here is pending.

---

﻿A source class that is not in the list above, offered as a source assessment. Two of our extracted
tables come from it, so it has been exercised rather than only surveyed.

## What it is

`archive.org`, collection `theses-and-dissertations`: **415,754 items, 397,704 of them texts**, of
which **237,350** come from a Leiden digitisation programme that filmed European medical and science
dissertations, largely German and French, from the 1880s to the 1990s.

**2,888 of the collection are lending-restricted.** Every search below returned **zero** restricted
items, so the topic slice is fully readable.

## Access terms

No key, no login, no borrow for the unrestricted items:

```
https://archive.org/advancedsearch.php?q=collection:(theses-and-dissertations)+AND+title:(HLA)
    &fl%5B%5D=identifier&rows=200&output=json
https://archive.org/download/<identifier>/<identifier>_djvu.txt     # OCR text
https://archive.org/download/<identifier>/<identifier>.pdf          # pages, for the tables
```

Licence: `no_restriction_found` on the items inspected, not `explicitly_open`. These are third-party
scans and I have not traced a licence per item, so the finding is recorded honestly rather than
promoted.

## Why it is worth the list

| search | items | restricted |
|---|---:|---:|
| HLA / HL-A | 64 | 0 |
| thalassaemia spellings | 31 | 0 |
| sickle-cell spellings | 23 | 0 |
| favism and G6PD | 4 | 0 |
| blood groups | 111 | 4 |
| enzyme polymorphisms | 72 | 1 |
| cystic fibrosis | 47 | 0 |
| haemochromatosis | 30 | 0 |
| alpha-1 antitrypsin | 29 | 0 |
| interleukin or cytokine | 41 | 0 |
| population genetics | 15 | 0 |

The blood group count is the one that matters for target-of-record problems elsewhere: Mourant,
Kopec and Domaniewska-Sobczak is the standard compilation of pre-digital blood group frequencies and
is lending-restricted on archive.org. **107 unrestricted blood group dissertations are the primary
studies that compilation digests.** The compilation is closed; the literature it was built from is
open.

## The citation form already exists

`docs/literature-evidence-curation.md` admits `thesis:<repository>:<id>` as a `citation_id`, and its
own worked example cites a ledger repository as a commit-pinned
`repo:github.com/...@<sha>:<path>`. So a dissertation enters the contract without any new machinery.

Three worked examples, each read from the page image with its arithmetic checked:

- `thesis:archive.org:IA41556033_0089`, Tzschoppe 1975, Mainz: gene and haplotype frequencies of the
  HL-A system in 1,291 blood donors, 21 rows, both loci closing to 1.0000 on genes plus blank.
- `thesis:archive.org:IA40154814_0017`, Mustakallio 1937, Finland: 7,298 people typed for ABO and the
  A subgroups by mother tongue, 4 rows, every row's counts summing to its stated total.
- `thesis:archive.org:IA41547201_0072`, Bienzle 1985, Liberia: haemoglobin genotypes in twelve tribes,
  1,578 examined, 12 rows, the tribe sizes summing to the stated total and the carrier counts
  pooling to the printed 8.9 per cent.

## What it does not solve

**Geography.** No file in the ledger carries a coordinate, these included. A dissertation names a
place in prose, so ingestion depends on an exact P0 alias exactly as everything else does.

**OCR is not the table.** These are scanned typescript, some printed sideways. Every number we took
came from a rendered page image and was checked against a printed total, because a column order read
off the OCR alone produced an impossible table the first time.

**It is not a surface.** The eleven counts above are candidate items, not observations. The
literature-evidence contract still governs what can promote.

Reproduce with `scripts/harvest_theses.py` and `scripts/promotable_counts.py` in
`github.com/manpreetbola/protective-alleles-gnomad-v4`, under `historical-surveys/`, where
`docs/SOURCE_CLASS_DISSERTATIONS.md` carries the full route and the blocked paths.
