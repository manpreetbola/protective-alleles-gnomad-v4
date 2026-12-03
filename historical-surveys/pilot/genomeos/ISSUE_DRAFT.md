## What this is

A proposal to add one phenotype artifact, `phenotype:thalassaemia-trait`, and the carrier observations behind it. Not a feature request: the observation contract, the geography path and the fitting machinery already exist. What is missing is the entity.

## 1. Scientific objective

Beta-thalassaemia trait and HbE trait are among the most common monogenic carrier states in the world and they vary by more than an order of magnitude within single countries. The atlas currently carries one phenotype, `phenotype:g6pd-deficiency`, so it can render G6PD and cannot render the larger phenotype. This proposes the missing entity so that carrier observations of thalassaemia have somewhere to land.

## 2. Measurable output and acceptance evidence

`scripts/genomeos_offer.py` prints these from the ledger and can be re-run rather than taken on trust:

| bucket | rows | with a denominator | maps to |
|---|---:|---:|---|
| HbS and sickle-cell | 102 | 91 | `hbs-rs334` (exists) |
| G6PD deficiency | 202 | 191 | `phenotype:g6pd-deficiency` (exists) |
| thalassaemia | 321 | 270 | **no entity** |
| HbE | 81 | 74 | no entity |
| HbD | 32 | 32 | no entity |
| HbCS | 22 | 22 | no entity |
| HPFH | 7 | 7 | no entity |

**282 rows carry both a printed denominator and a phenotype the catalogue already defines.** A further **321 thalassaemia rows, 270 with a denominator**, are blocked on the one entity. The four smaller blocked buckets add 135 more denominators.

Acceptance evidence: a carrier-observations table that passes `CARRIER_OBSERVATIONS_SCHEMA` unchanged.

## 3. Engineering component and public interface

No new component. A new artifact keyed `phenotype:thalassaemia-trait`, built through the same path as `phenotype:g6pd-deficiency`, served by the same read API.

Attached to this issue as evidence, not as a PR: **a 26-row pilot** built from one published table, in the exact contract shape, validated against `CARRIER_OBSERVATIONS_SCHEMA` locally in this repository's own environment.

It is deliberately half a test: 13 of its rows are sickle-cell trait and land today under `hbs-rs334`, and the other 13 are beta-thalassaemia trait and need the entity. One table shows both halves of the argument.

## 4. Assumptions, refusal conditions and downstream consumers

**Assumptions.** Carrier states are counted over individuals, which is what `CARRIER_OBSERVATIONS_SCHEMA` is for. Premarital, school and village screening are all `carrier_screening` or `population_random`, and the pilot uses `carrier_screening` with `disease_ascertainment_excluded` true because the source screened asymptomatic couples.

**Refusal conditions, all applied in the pilot rather than defaulted:**

- **No printed count.** The pilot's source prints a denominator and a percentage and no count, so `carriers` is derived as `round(rate/100 * n)`. Each row records the derivation and the distance from a whole person; a row further than 0.5 people from an integer is refused. The largest gap in the pilot is 0.467.
- **No coordinates in the source.** None of the ledger's 35 files carries a latitude or longitude. Every coordinate in the pilot is an administrative-boundary lookup against a public gazetteer, marked `proposed_unreviewed`, with the query string recorded so a reviewer can repeat it.
- **Wrong gazetteer hits.** The first build produced a zero radius for Riyadh: the lookup had matched a phone shop on Riyadh Street in Al Khobar. The pilot now refuses any hit that is not inside the country or whose bounding box spans less than 50 km.

**Downstream consumers.** Any surface fitted from these rows. The rows are not genotype counts and must not be read as allele frequencies.

## Not requested

No change to the schema, the fitting code, the API or the rendering. If the answer is that the entity should wait, the rows keep and the pilot keeps.

---
*Prepared as an external contribution. The pilot table and its provenance file live outside the ledger so that they cannot be mistaken for ingested observations.*
