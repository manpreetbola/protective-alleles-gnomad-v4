# MUC1: the lead, the data, and what it would take

Written 2026-12-07. Brian Schilder sent this preprint into a group with "Would be good to add data on
MUC1". This is what that would involve, checked against the paper rather than against the suggestion.

Read from the preprint itself: `research/corpus/papers/pajic_2026_muc1.pdf`, 27 pages, 79,586 characters of
text extracted with pymupdf, and its supplement `pajic_2026_muc1_supplement.pdf`, 28 pages, 27,294 characters.

## The paper

Pajic P, Gu B, Bonesteel C, Chen RJ, Chaisson MJP, Gokcumen O, Malaker SA. "MUC1 repeat variation links
ancient adaptation to trade-offs in modern disease." **medRxiv**, posted 2026-12-05.
doi `10.64898/2026.12.03.26369593`. **Preprint, not peer reviewed.** CC-BY 4.0.

MUC1's variable number tandem repeat (VNTR) encodes a densely glycosylated domain that forms the mucus
barrier. The repeat comes in four length groups, and the paper argues they are a pleiotropic trade-off:
MUC1-long thickens the barrier and was selected in Holocene Europe as animal husbandry raised zoonotic
exposure, at the cost of kidney and pregnancy traits. MUC1-short rose convergently in Tibetan and Andean
highlanders, associates with higher haemoglobin, and carries greater gastric cancer risk.

## What the paper actually provides as data

**31 numbers are printed in the running text**, extracted to `muc1_printed_counts.csv` with the section each
comes from. Three carry arithmetic and all three reconcile:

| check | arithmetic | printed |
|---|---|---|
| HPRC length-group split | 262 + 51 + 134 + 5 = 452 | 452 haplotypes |
| Aymara-Andean short share | 117 / 124 = 94.35 | 94.4% |
| Tibetan short share | 64 / 66 = 96.97 | 97% |

The numbers a layer would need are these:

| what | count | frequency | where |
|---|---:|---:|---|
| Tibetans, rs760077-T | 991 people | 94% | Results, highlander paragraph |
| Andeans, rs760077-T | 426 people | 94% | Results, highlander paragraph |
| Aymara-Andean haplotypes, MUC1-short | 124 haplotypes | 94.4% | Results, highlander paragraph |
| Tibetan haplotypes, MUC1-short | 66 haplotypes | 97% | Results, highlander paragraph |
| East Asian, MUC1-short | regional | 76% | Results, 1kGP paragraph |
| Admixed American, MUC1-short | regional | 67% | Results, 1kGP paragraph |
| European, MUC1-long | regional | 41% | Results, 1kGP paragraph |
| African, MUC1-long | regional | 38% | Results, 1kGP paragraph |

**What is not provided, and this is the crux.** The paper genotyped the VNTR in **2,489 1kGP individuals,
4,978 haplotypes, 26 populations**, and says "All data found in Supplementary Table 1". The posted
supplement is **figures only**: 28 pages, no `Supplementary Table 1` string anywhere in its extracted text,
one passing reference to a "Supplementary Table 3" that is also not in the file. Fig. 1d, which holds the
per-population length-group frequencies, is a chart. The data availability statement says the study-generated
figure data and analysis code come **after peer review**.

So the one dataset that would make an MUC1 layer, per-population repeat-class frequencies over 1kGP
populations, does not exist in public yet.

## Independent checks

| claim | check | result |
|---|---|---|
| kidney disease is real and current | PubMed `MUC1 VNTR kidney disease ADTKD` | **15 papers**, incl. Kidney Int 2026 on VNTR long-read diagnosis and de novo ADTKD-MUC1 |
| gastric cancer association is real | PubMed `rs4072037` | **66 papers**, incl. 2026 work on H. pylori and host genotype |
| rs4072037 is the established marker | PubMed `rs4072037 gastric cancer` | 38 papers |
| rs760077 is an established MUC1 marker | PubMed `rs760077` | **1 paper**, and it is a gout GWAS in *Ann Rheum Dis* 2021, not MUC1 |
| the VNTR itself has population literature | PubMed `MUC1 VNTR population` | 10 papers |
| gnomAD frequencies for either SNP | gnomAD GraphQL, four variant-id forms | **refused, HTTP 400 on every form**; not reproduced |
| Ensembl population frequencies | Ensembl REST for both SNPs | returned the variants, **0 population records** |

The rs760077 line is the one worth keeping. The preprint's LD analysis leans on it as the primary tag
(r² = 0.89, 0.93 without South Asians), and it has one PubMed paper, for gout. That is not a defect in the
paper, which measured the LD itself. It means a layer built on the tag would rest on a marker with no
independent population-genetics record to check it against.

## Fit for the atlas

**The good news.** The populations involved are 1kGP and HPRC, and 1kGP is already in genomeOS's P0 registry
with reviewed coordinates and radii. A MUC1 layer would not hit the geography wall that the thalassaemia
villages hit, where every place needs a new alias.

**The problem, in two parts.**

1. **It is not a carrier state.** The atlas's carrier table counts people carrying a state over people
   examined. What the paper prints is an allele frequency of a tagging SNP in people, and a class frequency
   over haplotypes. Putting 124 haplotypes into a table whose denominator is people would be a unit error of
   exactly the kind the schema exists to prevent. MUC1 belongs in the **allele-based** literature-evidence
   path, not the carrier table.
2. **It needs a variant identity that does not exist.** A VNTR length class is not an rsID. The catalogue
   would need a composite, the way `phenotype:g6pd-deficiency` is a composite, and the question of what
   `variant_id` a repeat-length class takes is the same question as the thalassaemia entity. It would be the
   second test case for that decision, not a way around it.

## What can be done today, and what waits

**Today:** nothing that enters the atlas. Four printed rows exist, three of them over haplotypes, and none is
in a shape the contract takes without a decision the maintainers have not made. What can be done is what this
document is: the numbers extracted, the gaps named, and the two decisions isolated.

**What would unlock it:** the peer-reviewed version's Supplementary Table 1, which would give per-population
counts over 26 1kGP populations. With that plus a `variant_id` decision, MUC1 becomes a straightforward
literature-evidence contribution using populations the registry already holds.

**The one thing to ask him, when there is a reason to:** whether a VNTR length class may be keyed as a
composite variant, and whether the allele-based path may carry class frequencies. One of those two answers
opens the work. Neither is ours to decide.

## Leads traced

- **ADTKD-MUC1** is the kidney disease. It is caused by a frameshift within the VNTR, not by repeat length
  directly, which is a distinction the preprint's "long alleles associated with kidney traits" flattens.
  Wenzel et al., *Kidney Int* 2026, on targeted VNTR long-read sequencing and de novo cases.
- **rs4072037** and gastric cancer, 66 papers, with the current work framed around H. pylori and the gastric
  microbiome rather than the SNP alone.
- **High-altitude adaptation**: the preprint's own HighLand dataset (Tibetans, Colla, Quechua, Aymara) is the
  source, and it is a separate resource from 1kGP.
- **Mucin evolution**: Pajic et al., *Sci Adv* 2022, "A mechanism of gene evolution generating mucin function",
  is the earlier paper that establishes de novo VNTR acquisition in mucins.

## What this document is not

It is not a claim that MUC1 is a good or bad layer. It is the list of what the paper prints, what it withholds,
what other sources say, and the two decisions that stand between the lead and an artefact. The honest summary
is one sentence: the science is real and the data is not out yet.
