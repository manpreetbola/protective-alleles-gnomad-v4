# Proposal: a thalassaemia-trait phenotype layer for the atlas

**Status: draft for the genomeOS team. Nothing has been posted.**
Every number here traces to a file in `data/`, a script in `scripts/`, or a commit in
`github.com/manpreetbola/protective-alleles-gnomad-v4`. The ledger is 875 rows, 606 of them carrier
frequencies, across 20 countries, and every one passes `scripts/verify_ledger.py`.

---

## 1. The gap, in the atlas's own terms

The atlas carries 30 artifacts and **one phenotype entity**, `phenotype:g6pd-deficiency`. There is no
thalassaemia entity, no HbE entity, no HbC entity.

That asymmetry runs against the data. ClinVar holds **3,641** records for `thalassemia` and **1,180** for
`G6PD[gene]`; HBB alone holds 1,974. The phenotype the atlas is missing is the larger one.

## 2. What cannot land today

**292 verified rows have nowhere to go**: 226 beta-thalassaemia trait, 55 HbE trait, 11 generic thalassaemia
trait. They come from 11 countries and they are the finest-resolution carrier data this project holds:

| country | what the ledger measures | range |
|---|---|---|
| India | HbE trait by city, six cities, 56,780 screened | 0.04% Ludhiana to 23.9% Dibrugarh |
| India | beta-thal trait by caste and religion within cities | 0.87% Christian Bangalore to 9.67% Jain Bangalore |
| Iran | beta-thal carrier by province, 28 provinces | 1.0% Azerbaijan Gharbi to 9.5% Kerman |
| Saudi Arabia | beta-thal trait by region, 13 regions | 0.24% Najran to 3.2% Jazan |
| Viet Nam | HbE by ethnic group, 12,928 surveyed | 0.0% Dao to 44.7% S'Tieng |
| China, Guangdong | carrier by area, 28,479 screened | 15.9% Pearl River Delta to 20.4% Mountain |
| Oman | beta-thal trait and G6PD by region | 0.5% Dhofar to 3.6% North Batinah |
| Iraq | beta-thal trait and sickle by district | 2.8% Akre to 11.5% Bardarash |
| Bulgaria, Greece, Cyprus, Thailand, Nepal, Malaysia | further sub-national rows | see `data/` |

A national average over any of those is an average across populations that differ by one to two orders of
magnitude. That is measured inside single papers, same method, same table, which is why the rows matter and a
country-level figure does not.

## 3. The shape the entity should take

**Mirror `phenotype:g6pd-deficiency`.** The data model already exists; the change is one entity, not a new
architecture.

**Three fields decide whether a row can enter**, and they come from the failure that shaped this campaign:

1. `phenotype` must separate trait from disease. A paper that counts patients and calls them carriers cannot
   enter unchanged.
2. `sampling_design` per row, because the frame explains more of the reported frequency than the country does.
   Measured on 39 historical rows: **eta-squared 0.583 for sampling frame against 0.462 for country**, and
   **0.078 for era** with p = 0.071, so the era explains almost nothing. Four same-place pairs make it
   concrete: Athens 49.1 per cent hospital against 0 population, Mersin 46.6 against 0, Lake Copais 57.1
   against 19.0, Cyprus 47.7 against 17.9.
3. `disease_ascertainment_excluded`, so a family study cannot be pooled with a population sample.

**One adapter**, a sibling of the AFND and MAP adapters, reading a committed survey table that carries those
fields plus place, radius and year.

**One regression test** on the ascertainment lesson: a hospital or selected-family row must not be pooled with
a population row.

## 4. What is already proven, not proposed

The same pipeline has already produced a set on the atlas's own terms for the phenotype that does exist:
`data/atlas_submission_g6pd_male.csv`, **38 male-denominator rows** from Laos, Ethiopia, Saudi Arabia, India and
Nepal, each checked against the current layer for an existing `(country, tested, deficient)` pair. That is the
proof that the method turns literature into adapter-ready rows rather than a pile of citations.

## 5. What is not claimed

These are survey counts with the tests of their era, not genotype counts. Historical place names are used as
printed and no coordinates are assigned. The ledger records nine cases where a published paper's own arithmetic
does not reconcile; those are in row notes rather than smoothed. Rows marked PARTIAL carry a numerator derived
from a printed rate and say so.

## 6. The ask

1. One entity, `phenotype:thalassaemia-trait`, keyed the way G6PD is.
2. One adapter, with `sampling_design` and `disease_ascertainment_excluded` as required fields.
3. One regression test on pooling.

The rows are ready. `docs/WHAT_THE_LEDGER_CAN_CLAIM.md` states what they support and what they do not, and
`docs/ERA_REGISTER.md` shows the coverage era by era.
