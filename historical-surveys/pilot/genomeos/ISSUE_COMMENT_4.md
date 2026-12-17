Two things since the comment above, one of them a correction.

## The HbS number was wrong, and why

`scripts/promotable_counts.py` could not read the middle-dot percentages in `surveys.csv` (`22·22`), and its `except` swallowed nine HbS rows that do pass the rule. Fixed, the promotable set is **301 rows, not 292**:

| bucket | before | after |
|---|---:|---:|
| thalassaemia | 142 | 142 |
| G6PD deficiency | 88 | 88 |
| sickle-cell | 33 | **42** |
| HbE | 13 | 13 |
| HbD | 9 | 9 |
| HPFH | 7 | 7 |
| **total** | **292** | **301** |

So "121 rows promote today under artifacts that already exist" is **130**.

## The other half of the promotable set is built and validates

The 130 rows split 88 G6PD deficiency and 42 sickle-cell trait. Both map to artifacts that already exist:

```
SCHEMA PASS: 94 rows
chr11-5227002-T-A            31
phenotype:g6pd-deficiency    63
```

94 of 130 pass `CARRIER_OBSERVATIONS_SCHEMA` in this repository's own `.venv`. The other 36: 28 have no coordinate (mostly ethnic-group names from the Thailand-Myanmar study, which are people and not places), 6 have no readable sampling design, 2 are clinical series. 102 of the 130 got a coordinate from 72 places through the same gazetteer gates as the thalassaemia table.

Files:

- [`promotable_other_evidence.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/promotable_other_evidence.csv)
- [`promotable_other_populations.tsv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/promotable_other_populations.tsv)

**Nothing in this set waits on a new entity.** It uses `phenotype:g6pd-deficiency` and `chr11-5227002-T-A` with `rs334`, both of which the atlas already serves. The only gate left is the same one every contribution has: a maintainer reading it.

## One question the schema cannot currently answer

G6PD is X-linked, and **43 of the 102 rows have a single-sex denominator**. `CARRIER_OBSERVATIONS_SCHEMA` has no sex column, so a male-only denominator and a both-sex denominator would be indistinguishable.

As built, sex is carried in the population id (`…-male`, `…-female`) and in the assay text, with 41 stratum rows in the populations table so every id has a place. If the house would rather have a sex column, that is a one-line change to the table and a schema question for you.

## Where the two sets stand

**217 rows pass the schema**: 123 thalassaemia waiting on the entity name, 94 G6PD and sickle-cell waiting on nothing but review.
