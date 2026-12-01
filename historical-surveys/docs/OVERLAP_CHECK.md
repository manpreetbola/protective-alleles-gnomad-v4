# Overlap check against the atlas survey layer

## What was checked

The atlas fits HbS from the Malaria Atlas Project `Explorer:HbS_Data` layer, fetched through its public
WFS endpoint: **1,287 rows, 110 countries**. Columns: `latitude, longitude, country, sample_size, hbaa,
hbas, hbss, malaria_hypothesis, population_estimates, area_type, source, citation`. There is **no year
column**, so a row is matched on sample size plus the citation string.

## The verdict, row by row

| rows | verdict |
|---|---|
| 10 | **already in the layer**, same author and same n |
| 11 | author appears in the layer, n differs |
| 12 | **absent from the layer** |

### Already in the layer

Sukumaran, Sanghvi and Vyas 1956 contributes seven Gujarat rows (n = 206, 107, 211, 90, 51, 53, 150), all
present with the same author and the same sample sizes. van den Berghe and Janssen 1950's Astrida row
(n = 1,000) is present. Deliyannis and Tavlarakis 1955's Sykia row (n = 846) is present.

**Anyone presenting those nine as new data is re-deriving the atlas.**

### Author in the layer, n differs

Eleven rows, including Sukumaran's two Bombay rows (n = 201, 222), van den Berghe's Kanda-Kanda (1,020) and
Efe (456) rows, and several Italian thalassaemia rows. Each needs a row-by-row look: the layer may hold a
different survey by the same author, or the same survey with a different sample size.

### Absent from the layer

Twelve rows. Eleven are thalassaemia trait: Sicily (n = 6,739), Ferrara (6,602), Roma (7,595), Lecce (620),
Reggio Calabria (371), Fiano Romano (220), Cyprus Limassol (532), Cyprus random adults (100), Cyprus
Alithinou (65), Mersin Eti-Turk HbE (60), Karditsa (428). One is a sickle-cell row: the 1953 Choremis
sample of 110 unrelated Greeks.

## Why the thalassaemia rows cannot be in the layer

The layer is HbS only. The atlas's catalog lists thirty artifacts: `hbs-rs334`, `g6pd-deficiency`, four
cytokines (IL-10, IL-6, TNF-alpha), seventeen HLA alleles and four KIR genes. There is no thalassaemia
entity, no HbE entity and no HbC entity.

Thalassaemia trait is a phenotype, not a single variant, and the atlas already has one phenotype entity:
`g6pd-deficiency`, keyed `phenotype:g6pd-deficiency`. That is the shape a thalassaemia layer would take.

## What this means for the contribution

The historical HbS rows are mostly a re-derivation. The thalassaemia rows are not in any atlas layer, and
cannot be until a phenotype entity exists. The proposal is therefore a thalassaemia-trait phenotype layer
built from this literature, with the sampling frame recorded per row.

## Scale check at NCBI ClinVar, 2026-11-30

Not a data source for the layer, but the number that shows the phenotype is a populated clinical object
and not a niche. ClinVar record counts from the NCBI E-utilities `esearch`, db `clinvar`:

| query | records |
|---|---:|
| `G6PD[gene]` | 1,180 |
| `HBB[gene]` | 1,974 |
| `HBA1[gene]` | 548 |
| `HBA2[gene]` | 526 |
| `thalassemia` | 3,641 |
| `beta-thalassemia` | 738 |

The atlas already carries a phenotype entity for G6PD deficiency, with 1,180 ClinVar records behind it.
Thalassaemia has 3,641, and HBB alone has 1,974. The phenotype the atlas is missing is larger than the
one it has.
