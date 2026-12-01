# The ascertainment test

Does the sampling frame explain the reported frequency better than the country does? Tested on the 34
rows that carry a printed percentage.

## Method

Variance explained (eta-squared) by three groupings: the sampling frame, the country and the phenotype.
Significance from a permutation test, 5,000 shuffles, seed 20261130. The predictions were fixed before
the computation: frame above country, and frame surviving at p < 0.05.

## Result

| grouping | eta-squared, all 34 rows | permutation p | eta-squared, 23 sickle-cell rows | p |
|---|---:|---:|---:|---:|
| sampling frame | **0.563** | **0.0008** | **0.607** | **0.001** |
| country | 0.419 | 0.011 | 0.409 | 0.017 |
| phenotype | 0.031 | 0.32 | n/a | n/a |

Phenotype explains almost nothing, so the sickle and thalassaemia rows are not separated by their labels.
The frame is the largest single explainer. On the 11 thalassaemia rows alone the two are indistinguishable
(0.718 against 0.729) and neither is significant at that size.

![The ascertainment test](figures/ascertainment_test.png)

## The same place, two frames

| place | first frame | second frame | ratio |
|---|---|---|---:|
| Athens | hospital adults, 1952: 49.1% | population, 1953: 0.0% | infinite |
| Mersin | hospital Eti-Turks, 1958: 46.6% | population, 1958: 0.0% | infinite |
| Lake Copais | selected families, 1951: 57.1% | population, 1957: 19.0% | 3.0x |
| Cyprus | selected village, 1951: 47.7% | schoolchildren, 1951: 17.9% | 2.7x |

## The counterexample, kept in the record

Inside one frame, at one place, the numbers still differ: Mersin hospital samples give 46.6% in the
Eti-Turk series of 138 and 6.7% in the Eti-Turk haemoglobin series of 60. The frame is the largest
explainer and not the only one. Within-frame spreads run to 46 points.

## What would overturn it

A larger set where country eta-squared exceeds frame eta-squared; a same-place pair inside one frame
differing as much as pairs across frames; or a mislabelled frame in the data. The frame labels have been
set from each paper's own population line, and they need an independent reviewer before this is cited
publicly.

## Reproduce

`python scripts/ascertainment_test.py` in this directory, which reads `data/surveys.csv` and prints the
table above.

## Pooled test with the 1970-2020 rows, and the era control

Five 1970-2020 rows were verified against their open-access full texts and added: Saudi Arabia national
premarital screening (n = 1,572,140), Hainan province (n = 166,936), Mumbai (n = 5,682) and Delhi
(n = 5,408). That introduces a confound worth testing: the modern rows are all population or school
frames with low percentages, so an era grouping could explain what looks like a frame effect.

| grouping | eta-squared, 39 rows | permutation p |
|---|---:|---:|
| sampling frame | **0.583** | **0.0004** |
| country | 0.462 | 0.010 |
| phenotype | 0.087 | 0.18 |
| **era (1925-1965 against 1970-2020)** | **0.078** | **0.071** |

Era explains almost nothing and does not reach significance. The frame effect is not an artefact of
pooling two eras.

**The ordering holds inside each era.** Mean printed frequency by frame: selected family or village 60.3,
hospital or clinic 28.9, defined community 14.2, schoolchildren 13.4 in 1925-1965 against 4.1 in
1970-2020, population 8.0 in 1925-1965 against 1.9 in 1970-2020. The modern programme rows sit lower
within their frame, which is the real era effect, and the frame ordering does not change.

**The five verified modern rows, with their caveats:**

| row | n | carriers | printed | caveat |
|---|---:|---:|---|---|
| Saudi Arabia, β-trait | 1,572,140 | 28,235 | 1.80 per 1,000 | shares the denominator with the HbS row |
| Saudi Arabia, HbS | 1,572,140 | 66,649 | 42.4 per 1,000 | 4,313 cases separate from the 66,649 carriers |
| Hainan, β-thalassaemia | 166,936 | 2,305 | 1.38% | the paper says "carriers or patients", so it is not a pure carrier count |
| Mumbai | 5,682 | 152 | 2.68% | the paper prints 5,682 in one sentence and 5,684 in another |
| Delhi | 5,408 | 296 | 5.47% | contains a Punjabi-origin stratum of 2,213 that must not be added |
