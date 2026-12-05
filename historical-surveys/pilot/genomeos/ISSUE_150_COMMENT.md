POSTED to genomeOS/genomeOS issue #150 on 2026-12-04: https://github.com/genomeOS/genomeOS/issues/150#issuecomment-7430588317

This file is the text that was posted. Nothing here is pending.

---

Offering a concrete row set against this issue, since it asks for a predeclared set of original
population measurements and the ledger behind it is public and already assembled.

## What the rows are

An independent literature ledger, public at `github.com/manpreetbola/protective-alleles-gnomad-v4`
under `historical-surveys/`, holds 202 G6PD deficiency rows across 15 files. Of those, **88 print
both a denominator and a count whose percentage recomputes from them**, which clears the count rule
in `docs/literature-evidence-curation.md` without any derivation: `count_basis = reported`, not
`frequency_reconstructed`.

| file | rows |
|---|---:|
| ethiopia_2018_woredas.csv | 21 |
| nepal_2020_districts.csv | 15 |
| tzoneva_1980_bulgaria.csv | 12 |
| balgir_2010_kharia.csv | 11 |
| smru_2017_border.csv | 11 |
| thailand_1970_1999.csv | 10 |
| iran_1970_1999.csv | 5 |
| alriyami_2001_oman.csv, cyprus_1973_1999.csv, greece_1970_1999.csv | 1 each |

Years span 1974 to 2020, clustered in the 1980s (25) and 2010s (43). Every row maps to
`phenotype:g6pd-deficiency`, which already exists, so nothing here waits on a new entity.

## What this issue adds that a count audit does not

#415 measures the shape of the existing survey layer and finds 48 of 95 countries resting on one
citation. These rows are a different kind of input: retrospective literature measurements, largely
from the 1970s and 1980s, in places the survey layer covers thinly or once.

That is an argument for them and also against them. They are not independent of Howes, because many
of the same papers feed it, and they are not `population_random` in the trial sense. Each row's
`sampling_design` has to come from the paper, and I am not defaulting any of them.

## The sex audit, done

This issue says never infer sex composition from a population label, so I audited it from what each
row itself records, and left anything unstated unresolved. The audit is committed at
`pilot/genomeos/g6pd_sex_audit.csv` with the evidence string used for every row.

| class | rows | what it means for the denominator |
|---|---:|---|
| `male_only` | **25** | `allele_denominator_from_hemizygous_males` applies directly, no assumption |
| `both_sexes` | 22 | needs sex-level accounting, cannot use a diploid fallback |
| `female_only` | 28 | the hemizygous derivation does not apply at all |
| `not_stated` | 13 | unresolved, stays out |

**So the offer today is 25 rows, not 88.** The other 63 clear the count rule and do not clear the
X-linked denominator rule, and I am not going to derive anything to close that gap. Most
classifications come from an explicit `sex` column in the ledger row rather than from prose, which is
the strongest form of this evidence available; the 13 unstated rows have nothing in the row to read,
and a paper would have to be reopened to settle them.

## Format

The rows are currently in a 19-column campaign schema, not the 37-column literature-evidence
contract. Converting them is work, not a formality, and I would rather do it once against the shape
you want than twice. Is the right next step a small batch converted to the 37-column form with all
19 field-evidence decisions, on the male-only subset, so the shape can be checked before the rest is
converted?

Reproduce the counts with `python scripts/promotable_counts.py` in the ledger repository.
