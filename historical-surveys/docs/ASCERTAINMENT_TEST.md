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
