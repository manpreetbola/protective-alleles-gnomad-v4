## Where this fits

#180 asks which disease-associated alleles have HbS/G6PD-grade geospatial frequency evidence, and its provisional answer is three disease systems, with HbC the only obvious addition. Its candidates are HFE (#181), HbC (#182), **α-thalassaemia (#183)**, Duffy-null (#184) and APOL1 (#185).

**There is no β-thalassaemia candidate.** Yet golden test 3 is the only test that validates the ascertainment correction (§7.1), and `docs/superpowers/specs/2026-08-22-genome-os-atlas-v1-design.md` names β-thalassaemia as one of its four required targets:

> **Golden test 3 — carrier-frequency parity against screening programmes.** CFTR F508del, SMN1, HEXA, and β-thalassaemia have carrier frequencies measured directly by population carrier- and newborn-screening programmes in defined regions. Our ascertainment-corrected estimates, fitted from healthy-reference panel data, must reproduce those screening-derived frequencies within overlapping intervals.

So the design names β-thalassaemia as required validation material, and the tracker has no candidate for it. This issue proposes the candidate and brings the reference data with it.

## 1. Scientific objective and product claim

Supply directly measured, region-level β-thalassaemia carrier frequencies from screening programmes, so that golden test 3 has screening truth to check ascertainment-corrected estimates against, and so that `phenotype:thalassaemia-trait` can exist as an artifact beside `phenotype:g6pd-deficiency`.

The claim it supports is narrow: an ascertainment-corrected estimate from healthy-reference panel data reproduces a directly measured screening frequency, region by region, within overlapping intervals.

## 2. Measurable output and acceptance evidence

From a literature ledger assembled independently of this repository and public at `github.com/manpreetbola/protective-alleles-gnomad-v4` (`historical-surveys/`): 879 rows across 35 data files, 704 carrying a printed denominator. The counts below are printed by `scripts/genomeos_offer.py` there, so they can be re-run rather than taken on trust:

| bucket | rows | printed denominator | maps to |
|---|---:|---:|---|
| HbS and sickle-cell | 102 | 91 | `hbs-rs334` (exists) |
| G6PD deficiency | 202 | 191 | `phenotype:g6pd-deficiency` (exists) |
| **β-thalassaemia** | **321** | **270** | **no entity** |
| HbE | 81 | 74 | no entity |
| HbD | 32 | 32 | no entity |
| HbCS | 22 | 22 | no entity |
| HPFH | 7 | 7 | no entity |

The four smaller blocked buckets are a separate issue and are not claimed here.

**Attached as evidence, not as a PR: a 26-row pilot** built from one published table (Alhamdan et al. 2017, Saudi premarital screening: 13 regions × 2 phenotypes). It is in the 16-column shape and validated against `CARRIER_OBSERVATIONS_SCHEMA` in this repository's own environment:

```
SCHEMA PASS: all 26 rows satisfy CARRIER_OBSERVATIONS_SCHEMA
variant_id
chr11-5227002-T-A               13
phenotype:thalassaemia-trait    13
```

Half the pilot lands today under `hbs-rs334` and half needs the entity, so one table shows both halves of the argument.

## 3. Engineering component and public interface

No new component, and no new schema. One artifact keyed `phenotype:thalassaemia-trait`, built and served through the same path as `phenotype:g6pd-deficiency`. The observation contract, the geography path, the fitting machinery and the read API are unchanged.

## 4. Assumptions, refusal conditions and downstream consumers

**Assumptions.** These are carrier states over individuals, which is what `CARRIER_OBSERVATIONS_SCHEMA` measures. Premarital screening of couples is `carrier_screening` with `disease_ascertainment_excluded: true`.

**Refusal conditions, and three places the rules bite:**

- **The count is not printed.** Several sources print a denominator and a percentage and no count. In the pilot, `carriers` is `round(rate/100 * n)` and every row records the distance from a whole person; anything further than 0.5 is refused, and the largest gap is 0.467. Under "only the closed, executable derivation allowlist may create a value not printed literally by the source", **this is a decision I am asking you for, not one I am taking.** If a rate-to-count derivation cannot be admitted, the pilot is rejected on that ground and the remaining 288 rows stay out. It is the single question that decides the whole contribution.
- **Geography comes from P0, not from me.** No file in the ledger carries a latitude or longitude. The pilot's coordinates were produced by gazetteer lookup and are marked `proposed_unreviewed`; **they are there to prove the shape and must not be ingested.** I have read the rule that geography comes only from an exact P0 alias and its reviewed `uncertainty_radius_km`; ingestion would have to join against the registry, and places that do not resolve are refused rather than snapped.
- **The radius has a stated rule, not a default.** Half the diagonal of the geocoded bounding box, recorded with the box, so a reviewer can recompute it. Both the value and the rule are in the pilot's provenance file. It is offered as a shape, not as the house rule.

**Downstream consumers.** Any surface fitted from these rows. They are carrier counts over people, not allele frequencies over chromosomes, and must not be rendered as one.

## What I am asking for

1. Whether a β-thalassaemia candidate belongs under #180, given golden test 3 requires one.
2. If yes, the entity key, so the pilot's `variant_id` can be final.
3. A ruling on the derived-count question in §4, because it gates the other 288 rows.

No PR is attached and none will be opened until this is triaged.

---

*I do not have triage rights, so the `type:*`, `P*:`, `skill:*` and `priority:*` labels are not applied. This is my first issue here; if any of the framing does not match the house pattern, say which and I will correct it rather than argue.*
