# Issue draft: β-thalassaemia carrier observations, and the entity they need

For Mannu to file. Nothing here is public yet.

---

## Where this fits

#180 asks which disease-associated alleles have HbS/G6PD-grade geospatial frequency evidence, and its
provisional answer is three disease systems, with HbC the only obvious addition. Its five candidates are HFE
(#181), HbC (#182), **α-thalassaemia (#183)**, Duffy-null (#184) and APOL1 (#185).

**There is no β-thalassaemia candidate.** Yet golden test 3 in
`docs/superpowers/specs/2026-08-22-genome-os-atlas-v1-design.md` requires exactly that:

> CFTR F508del, SMN1, HEXA, and β-thalassaemia have carrier frequencies measured directly by population
> carrier- and newborn-screening programmes in defined regions. Our ascertainment-corrected estimates, fitted
> from healthy-reference panel data, must reproduce those screening-derived frequencies within overlapping
> intervals.

and adds that it is "the **only** test that validates §7.1", the ascertainment correction, because golden tests 1
and 2 use sources that are already well ascertained and pass regardless.

So the design names β-thalassaemia as the test that decides whether the correction works, and the tracker has no
candidate for it. This issue proposes that candidate.

## 1. Scientific objective and product claim

Supply the screening-derived β-thalassaemia carrier frequencies that golden test 3 needs, as observations in the
existing contract, so that `phenotype:thalassaemia-trait` can exist as an artifact alongside
`phenotype:g6pd-deficiency`.

The claim it supports is narrow and checkable: an ascertainment-corrected estimate from healthy-reference panel
data must reproduce a directly measured screening frequency, region by region, within overlapping intervals.

## 2. Measurable output and acceptance evidence

`scripts/genomeos_offer.py` prints these from the ledger and can be re-run rather than taken on trust:

| bucket | rows | with a printed denominator | maps to |
|---|---:|---:|---|
| HbS and sickle-cell | 102 | 91 | `hbs-rs334` (exists) |
| G6PD deficiency | 202 | 191 | `phenotype:g6pd-deficiency` (exists) |
| **thalassaemia** | **321** | **270** | **no entity** |
| HbE | 81 | 74 | no entity |
| HbD | 32 | 32 | no entity |
| HbCS | 22 | 22 | no entity |
| HPFH | 7 | 7 | no entity |

879 rows across 35 files, 704 carrying a printed denominator. 282 rows already map to an artifact that exists.
The four smaller blocked buckets are a separate issue and are not claimed here.

**Acceptance evidence attached to this issue, not as a PR:**

A **26-row pilot** built from one published table (Alhamdan 2017, Saudi premarital screening, 26 rows across 13
regions), in the exact contract shape, validated against `CARRIER_OBSERVATIONS_SCHEMA` in this repository's own
environment:

```
SCHEMA PASS: all 26 rows satisfy CARRIER_OBSERVATIONS_SCHEMA
variant_id
chr11-5227002-T-A               13
phenotype:thalassaemia-trait    13
```

It is deliberately half a test. 13 rows land today under `hbs-rs334` and 13 need the entity, so one table shows
both halves of the argument.

## 3. Engineering component and public interface

No new component. One artifact keyed `phenotype:thalassaemia-trait`, built and served through the same path as
`phenotype:g6pd-deficiency`. The observation contract, the geography path, the fitting machinery and the read API
are unchanged.

## 4. Assumptions, refusal conditions and downstream consumers

**Assumptions.** These are carrier states over individuals, which is what `CARRIER_OBSERVATIONS_SCHEMA` is for.
Premarital screening of couples is `carrier_screening` with `disease_ascertainment_excluded: true`.

**Refusal conditions, applied in the pilot rather than defaulted:**

- **No printed count.** The source prints a denominator and a percentage and no count. `carriers` is derived as
  `round(rate/100 * n)`, and every row records `derivation_gap`, the distance from a whole person. Anything
  further than 0.5 people is refused. The largest gap in the pilot is **0.467**. **This is the decision that
  matters most: if the derivation allowlist cannot admit a count derived from a printed rate, the remaining 288
  thalassaemia rows cannot follow and the pilot should be rejected on that ground rather than absorbed.**
- **No coordinates in the ledger.** None of the 35 files carries a latitude or longitude. Coordinates are
  Nominatim administrative-boundary lookups, marked `proposed_unreviewed`, with the query string and the returned
  display name recorded per row.
- **No defaulted radius.** `radius_km` is **half the diagonal of the geocoded bounding box**,
  `hypot((north-south)*111, (east-west)*111*cos(mid latitude))/2`, recorded with the box and the rule string on
  the row so any radius can be recomputed. Two refusals are built in: a hit outside the country, or one whose box
  spans less than 50 km. The first build had Riyadh matching a phone shop in Al Khobar and the schema caught the
  zero radius it produced.

**Downstream consumers.** Any surface fitted from these rows. They are carrier counts over people and must not
be read as allele frequencies over chromosomes.

## What is being asked

1. A decision on whether a β-thalassaemia candidate belongs under #180, given golden test 3 requires one.
2. If yes, the entity name, so the pilot's `variant_id` can be final.
3. A ruling on the derived-count question above, because it gates the other 288 rows.

No PR is attached and none will be opened until this is triaged.

---
*The pilot table and its provenance live outside `data/` so they cannot be counted as ledger rows or mistaken
for ingested observations.*
