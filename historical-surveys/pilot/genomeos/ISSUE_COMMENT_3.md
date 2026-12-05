The promotable set is now an artefact that either passes your schema or does not. It passes.

## What it is

**123 rows**, from the 142 that carry a printed denominator, a printed count and a percentage that recomputes — `count_basis: reported`, nothing derived, nothing rounded, nothing reconstructed. They cover **114 distinct places** across ten countries.

Validation, run in this repository's own `.venv` against `genomeos.observations.schema`:

```
SCHEMA PASS: 123 rows, 17 columns
sampling_design
population_random      90
carrier_screening      30
healthy_reference       3
```

Files are public and need no login:

- [`pilot/genomeos/promotable_evidence.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/promotable_evidence.csv) — the 17 contract columns
- [`pilot/genomeos/promotable_populations.tsv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/promotable_populations.tsv) — the 121 places in the `--literature-populations` shape
- [`pilot/genomeos/promotable_geocode.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/promotable_geocode.csv) — every place, resolved or refused, with its query, matched name and bounding box
- [`pilot/genomeos/promotable_evidence_refusals.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/promotable_evidence_refusals.csv) — the 19 that did not survive, and which field stopped each

## Where the judgement was, and how it was made

`assay` and the date range come from the row. `sampling_design` is read from the source's own description of who was sampled, using the same hint table `scripts/genomeos_offer.py` applies, and `disease_ascertainment_excluded` follows from that design rather than from a second keyword: `population_random`, `carrier_screening`, `newborn_screening` and `healthy_reference` sample people without regard to disease status, so ascertainment cannot have inflated the carrier count. A clinical case series is refused instead of being flagged false, which is why four rows are out.

Geography is a gazetteer match, marked `proposed_unreviewed`, with the query string, the returned name, the bounding box and the radius on every place. Six places resolved only to their parent administrative unit and say so. Five radii are floored at 10 km and say so. Eleven place names were refused because they name several places rather than one, including `All Guangdong`, the four Guangdong area totals and a list of Sicilian provinces.

## Two things I got wrong and fixed, so they are not in the table

The first geocoder resolved 12 of 132 places because it queried the paper's full place string and demanded English in a gazetteer answer returned in Chinese. The second resolved 123 and included **a car rental in Carini, a car-repair shop in Dohuk, a substation, a motorway entrance outside Thessaloniki and an HP factory standing in for Malaysia**. A place-type whitelist on the gazetteer's category and type rejects those now. The count looked fine both times; only reading the output found it.

## And one thing about your schema

`CARRIER_OBSERVATIONS_SCHEMA` now requires `source_record_id`, uniquely indexed. The 26-row pilot in the first comment on this issue was built against the older 16 columns and had stopped passing without saying so. Both tables carry it now: the pilot at 26 rows and this one at 123, both validated in the same run.

## What is still needed

One entity name. Nothing else in this set is waiting on you: the counts are printed, the geography is labelled as proposed, and the schema is the one in the repository today.
