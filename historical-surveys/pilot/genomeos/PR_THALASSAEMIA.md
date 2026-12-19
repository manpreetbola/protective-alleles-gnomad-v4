## What it does

Adds the β-thalassaemia target for golden test 3: **123 carrier-screening truth rows** from 16 sources in 8 countries (1951–2019), as a reference module, a committed CSV and 16 tests, modelled on #498's CFTR truth table.

## Why it matters

#515 admitted β-thalassaemia to golden test 3 under the entity key `phenotype:thalassaemia-trait` and asked for this PR. #47 names β-thalassaemia as one of four required golden-test-3 targets; until #498 the tracker had a candidate for none of them. This supplies the truth side only — the comparison still needs an estimate to compare against.

## What the rows carry

- **123 rows**, one per phenotype measurement in one sampled population; `source_record_id` unique; `variant_id` = `phenotype:thalassaemia-trait`.
- **`count_basis: reported` throughout.** The source prints a denominator, a count and a percentage that recomputes from them (largest gap to `carriers / n_tested`: 0.00058, the source's own rounding). Nothing is derived.
- **`assay`: six phenotype classes, kept separate** — beta-thalassaemia trait 90, thalassaemia carrier (alpha or beta combined) 21, delta-beta thalassaemia 6, thalassaemia trait 3, βδ -Thal/ HPFH 2, beta-thalassaemia carrier 1. A combined screen is not a β-thalassaemia trait rate; a scorer must pick a class.
- **`design_class`:** population_random 90, carrier_screening 30, healthy_reference 3.
- **Geography joins the literature registry, not a gazetteer proposal.** `population_id` is a `literature-…` P0 id carried by `reference/thalassaemia_screening_populations.tsv` (114 populations) and `reference/thalassaemia_screening_aliases.tsv` — the reviewed input for #516's `--literature-populations / --literature-aliases` route. Places that did not resolve to a single point were refused, not snapped.
- **`radius_rule` on every row:** half the gazetteer bounding-box diagonal (114), the parent administrative unit that matched (6), floored at 10 km (3). No radius is defaulted.
- **`reading_level`:** 122 full text or page images, 1 abstract (`GR-1992-GREECE-BTHAL`, Tegos 1992).
- **Proposals, not verified truth:** `verified_by` is blank; these are `automated_proposal` / `pending` under the literature-evidence contract.
- 19 of the 142 promotable rows were refused before the table: 12 no coordinate (aggregates, ambiguous names), 4 clinical series, 3 no readable design.

## Files

- `genomeos/reference/thalassaemia_screening.py` — loader, closed vocabularies, `truth_rows()`, `populations()`, `aliases()`
- `reference/thalassaemia_screening_truth.csv` — the 123 rows (24 columns)
- `reference/thalassaemia_screening_populations.tsv` — 114 `literature-…` populations, the #516 input
- `reference/thalassaemia_screening_aliases.tsv` — their 114 labels
- `tests/test_thalassaemia_screening_reference.py` — 16 tests
- `docs/research/thalassaemia-screening-2026-12.md` — the reading record and the scoring properties

## What is not here

- The comparison itself. There is no estimate in this PR to score the truth rows against.
- A literature route into `CARRIER_OBSERVATIONS_SCHEMA`. #515 left that open; these rows enter the reference path as golden-test truth.

## What I verified

- `pytest tests/test_thalassaemia_screening_reference.py -q` — 16 passed.
- `ruff check`, `scripts/check_module_size.py`, `scripts/check_private_files.py`, `scripts/freeze_contract.py --check`, `scripts/smoke.py` — all pass.
- Full `pytest` run: see the first comment.

## Design sections

§8 golden test 3 (carrier-screening parity), §6 (P0 registry join).

**Advances #47** — does not close it: the comparison is still missing. Admitted on #515.
