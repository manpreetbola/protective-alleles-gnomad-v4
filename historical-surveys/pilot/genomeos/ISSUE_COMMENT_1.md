Adding the data, because the body claimed numbers and attached nothing. That was a fair objection to raise.

## Where the rows are

All public, no login. The paths in the body were wrong; these are the ones that return HTTP 200:

- Pilot table, 26 rows in the contract shape: [`pilot/genomeos/saudi_2011_2015_carrier_observations.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/saudi_2011_2015_carrier_observations.csv)
- Row-by-row provenance for it: [`saudi_2011_2015_provenance.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/saudi_2011_2015_provenance.csv)
- The 321 blocked thalassaemia rows, one row each: [`thalassaemia_blocked.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/pilot/genomeos/thalassaemia_blocked.csv)
- The source table the pilot came from: [`alhamdan_2017_saudi_regions.csv`](https://raw.githubusercontent.com/manpreetbola/protective-alleles-gnomad-v4/main/historical-surveys/data/alhamdan_2017_saudi_regions.csv)

## The half of the pilot that needs the entity

Thirteen regions, from one published table. `carriers` is derived from the printed rate; `gap` is the distance from a whole person, and the refused threshold is 0.5.

| region | n examined | printed rate | derived carriers | gap | lat | lon | radius km |
|---|---:|---:|---:|---:|---:|---:|---:|
| Al-Baha | 29,161 | 1.32% | 385 | 0.075 | 20.237 | 41.462 | 102.4 |
| Al-Jouf | 29,339 | 0.29% | 85 | 0.083 | 29.767 | 39.563 | 304.3 |
| Asir | 165,316 | 0.67% | 1,108 | 0.383 | 19.167 | 43.167 | 251.3 |
| Eastern Region | 211,727 | 2.37% | 5,018 | 0.070 | 23.304 | 50.126 | 793.5 |
| Hail | 38,567 | 0.33% | 127 | 0.271 | 26.992 | 41.489 | 339.6 |
| Jazan | 72,420 | 3.21% | 2,325 | 0.318 | 17.333 | 42.667 | 136.4 |
| Makkah | 238,978 | 1.44% | 3,441 | 0.283 | 21.670 | 41.500 | 402.6 |
| Maddinah | 81,286 | 0.81% | 658 | 0.417 | 25.135 | 39.163 | 375.2 |
| Najran | 24,836 | 0.24% | 60 | 0.394 | 18.000 | 45.667 | 464.4 |
| North Border | 22,260 | 0.76% | 169 | 0.176 | 30.000 | 42.667 | 418.3 |
| Qasim | 70,057 | 0.40% | 280 | 0.228 | 26.194 | 43.457 | 278.1 |
| Riyadh | 200,652 | 0.70% | 1,405 | 0.436 | 23.333 | 45.333 | 578.2 |
| Tabouk | 45,983 | 0.63% | 290 | 0.307 | 28.325 | 37.633 | 403.1 |

The other thirteen rows of the pilot are sickle-cell trait from the same regions, and they carry the same shape under `chr11-5227002-T-A`.

The coordinates are gazetteer proposals, not source values, and are marked `proposed_unreviewed`. Per the rule that geography comes only from an exact P0 alias, they demonstrate the shape and must not be ingested as they stand.

## The 270 denominators behind the claim

`thalassaemia_blocked.csv` carries all 321 rows with the ledger id, country, place, year, phenotype, denominator, printed rate, count where the source prints one, the source citation and the ledger file. 270 have a denominator. By country:

| country | rows with a denominator |
|---|---:|
| India | 113 |
| Italy | 54 |
| China | 27 |
| Thailand | 22 |
| Malaysia | 15 |
| Saudi Arabia | 14 |
| Iraq | 12 |
| Cyprus | 5 |
| Greece | 3 |
| Singapore, Jordan, Oman, Turkey | 2, 1, 1, 1 |

## How to re-derive the counts rather than trust them

Two commands, from a clone of the ledger repo:

```
python scripts/genomeos_offer.py        # 321 rows, 270 with a denominator
python pilot/genomeos/build_blocked_evidence.py   # prints MATCH against those numbers
```

The second is a check on the first: it rebuilds the table with the same phenotype bucketing and refuses to agree silently. Its first version used a substring test and produced 323 and 272; the precedence rules in `genomeos_offer.py` are what make it 321 and 270.

## What would make this easier to review

If there is a house way to attach a source table to an issue, say so and I will use it instead of a raw link. I am not asking for anyone to fetch from my repo; whatever is easiest for you to check is what I would rather provide.
