Parent: #180

## Why this candidate

MUC1 carries a variable number tandem repeat that encodes a densely glycosylated mucus-barrier domain, and repeat copy number clusters into four length classes rather than a distribution. A preprint posted 2026-12-05 argues the classes are a pleiotropic trade-off under selection: the long class rose in Holocene Europe alongside zoonotic exposure and is associated with kidney and pregnancy traits, while the short class rose convergently in Tibetan and Andean highlanders and is associated with higher haemoglobin and greater gastric cancer risk.

It was raised as an Atlas candidate by the project owner. It is also structurally different from every candidate in #180 so far: HbS, HbC, G6PD, HFE, APOL1 and Duffy-null are all keyed to a variant or a small set of variants, while this one is a continuous repeat length with no rsID of its own.

Primary source:

- Pajic P, Gu B, Bonesteel C, Chen RJ, Chaisson MJP, Gokcumen O, Malaker SA. *MUC1 repeat variation links ancient adaptation to trade-offs in modern disease.* medRxiv, posted 2026-12-05. doi `10.64898/2026.12.03.26369593`. **Preprint, not peer reviewed.**
- Supplement: https://www.medrxiv.org/content/10.64898/2026.12.03.26369593v1.supplementary-material

## Scientific objective

Determine whether MUC1 VNTR length-class frequencies can become P1 observations, and if so whether they belong in the allele-based literature-evidence path or in the carrier-observations table.

## Assessment: what exists now

I read the preprint and its supplement. **31 numbers are printed in the running text.** The ones a layer would need:

| what | count | frequency | location |
|---|---:|---:|---|
| Tibetans, rs760077-T | 991 people | 94% | Results, highlander paragraph |
| Andeans, rs760077-T | 426 people | 94% | Results, highlander paragraph |
| Aymara-Andean haplotypes, MUC1-short | 124 haplotypes | 94.4% | Results, highlander paragraph |
| Tibetan haplotypes, MUC1-short | 66 haplotypes | 97% | Results, highlander paragraph |
| East Asian, MUC1-short | regional | 76% | Results, 1kGP paragraph |
| Admixed American, MUC1-short | regional | 67% | Results, 1kGP paragraph |
| European, MUC1-long | regional | 41% | Results, 1kGP paragraph |
| African, MUC1-long | regional | 38% | Results, 1kGP paragraph |

The paper states it genotyped the VNTR in **2,489 1kGP individuals, 4,978 haplotypes, 26 populations**, and that "all data" is in Supplementary Table 1.

**Supplementary Table 1 is not in the posted supplement.** The file is 28 pages of figures. Its extracted text contains no `Supplementary Table 1`, and its one reference to a table names a `Supplementary Table 3` that is also absent. Fig. 1d, which carries the per-population class frequencies, is a chart. The data availability statement says the study-generated figure data and analysis code will be made available **after peer review**.

## Two problems independent of the withholding

**1. The unit is not the carrier table's unit.** The carrier table's denominator is people examined. This paper reports an allele frequency of a tagging SNP in people and a class frequency over **haplotypes**. Four of the eight rows above have haplotype denominators. They cannot enter a people-denominator table without a unit error.

**2. There is no variant identity for a repeat-length class.** `VARIANT_ID_PATTERN` accepts `chr-pos-ref-alt` or an explicit `phenotype:` composite. A VNTR length class is neither. This is the same shape of question as the thalassaemia composite in #515 and is arguably the cleaner test case, because the classes are defined by the authors and stable (short 21-55 repeats, medium 56-67, long 68-89, extreme >100).

## Independent checks on the supporting claims

| claim | route | result |
|---|---|---|
| rs4072037 and gastric cancer | PubMed `rs4072037` | **66 papers**, including 2026 work on H. pylori and host genotype |
| MUC1 VNTR and kidney disease (ADTKD-MUC1) | PubMed `MUC1 VNTR kidney disease ADTKD` | **15 papers**, incl. *Kidney Int* 2026 on targeted VNTR long-read diagnosis and de novo cases |
| rs760077 is an established MUC1 tag | PubMed `rs760077` | **1 paper**, a gout GWAS in *Ann Rheum Dis* 2021. The preprint measured the LD itself (r² = 0.89), so this is a note on the marker's independent record, not a defect |
| rs4072037 allele frequencies in gnomAD | gnomAD GraphQL, four variant-id forms | **refused, HTTP 400 on every form**; the paper's 806,593-individual check is not reproduced here |
| population frequencies from Ensembl | Ensembl REST for both SNPs | variants returned, **0 population records** |

One clarification on the kidney claim: ADTKD-MUC1 is caused by a frameshift within the VNTR, not by repeat length as such. Any future row that says "long alleles associate with kidney traits" has to keep that distinction.

## Verdict

**Does not currently qualify.** Not because the science is weak, but because the qualifying dataset is not published. What exists are regional aggregates over haplotypes and four highlander rows, none of which is per-population counts with coordinates.

## Expected output and acceptance evidence for a qualifying version

- One row per 1kGP population per length class, with the haplotype count and the class count from Supplementary Table 1, or the people-level equivalent.
- Coordinates and radii taken from the existing P0 aliases for those 26 populations, not from the paper.
- The `variant_id` decision recorded before any row is written.
- Reproduction of at least the four printed highlander frequencies from the normalized rows.
- Sampling design and ascertainment per row: 1kGP is a convenience panel, not population screening.

**Re-check condition:** the peer-reviewed version, or the authors' figure data release. Both are dated after review, so this is a watch item rather than a task.

## Engineering interface and downstream consumers

If the data appears and the `variant_id` question is answered, this is a literature-evidence contribution over populations the registry already holds, so no geography work is required. P2 must not import the preprint's rendered figures as measured data.
