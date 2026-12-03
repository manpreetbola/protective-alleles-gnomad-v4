# Historical thalassaemia and haemoglobinopathy carrier surveys

Published measurements of how common thalassaemia and haemoglobinopathy carriers are, place by place,
taken from the original papers. Each row carries the sample size, the place, the year, the test that was
used, the page it was read from, a verbatim quote, and the state of its verification.

**875 rows from 64 papers, across 34 countries and nine decades**, from 1925 to the 2020s.

## What this is for

The genomeOS atlas maps how common a variant is and states the uncertainty of each estimate. It carries
`hbs-rs334` and one phenotype entity, `phenotype:g6pd-deficiency`. It has no entity for thalassaemia, and
thalassaemia cannot enter the sickle-cell layer because it is a different phenotype measured, historically,
by a different test.

This repository holds the survey data that a thalassaemia entity would need, gathered before asking for
anything.

## Read this first

| if you want | open |
|---|---|
| what the data is and how it was read | [`docs/METHOD.md`](docs/METHOD.md) |
| the state of every target and the next steps | [`PLAN.md`](PLAN.md) |
| the chronological record of what was tried | [`docs/RESEARCH_LOG.md`](docs/RESEARCH_LOG.md) |
| what was checked against the atlas layer already | [`docs/OVERLAP_CHECK.md`](docs/OVERLAP_CHECK.md) |
| the one tested finding, with its counterexample | [`docs/ASCERTAINMENT_TEST.md`](docs/ASCERTAINMENT_TEST.md) |
| mistakes, and the rule each one produced | [`docs/MISTAKES.md`](docs/MISTAKES.md) |

## How strong the evidence is

This is the part worth reading before trusting a number.

- **Half the rows come from five papers.** Mohanty 2012 has 134 rows, Siniscalco 1966 has 97, Bancone 2019
  has 77, Madan 2010 has 75, Ong 2019 has 54. The other 59 papers carry the other half.
- **21 of the 34 countries rest on a single paper.** Angola, Brazil, Bulgaria, Burkina Faso, Canada,
  Comoros, Ethiopia, Gabon, Jordan, Laos and others have one source each, so nothing cross-checks them.
- **The middle of the century is thin.** 1960s 115 rows, 1970s 10, 1990s 4, then 2000s 236 and 2010s 331.
  Most of the modern bulk comes from screening programmes, which are not independent of each other.
- **Most rows are frequency-only.** Several papers print a percentage and a denominator without printing a
  count of carriers, so the count cannot be recovered without arithmetic the paper did not do.

None of that is a reason to discard the data. It is the reason the sampling frame is a column in every
file. Measured on the historical rows, the sampling frame explains more of a reported frequency than the
country does (eta-squared 0.583 against 0.462, permutation p 0.0004), and four same-place pairs show the
size of the effect: Athens 49.1% from hospital adults and 0% from a population sample, Mersin 46.6% and
0%, Lake Copais 57.1% and 19.0%, Cyprus 47.7% and 17.9%.

## The data files

Every file in `data/` follows the same shape: `place, country, year, population, phenotype, n_examined,
n_affected, pct_printed, test_method, source, page, quote, link, language, verification, sampling_frame`.
Newer files carry `row_id` and an overlap verdict against the atlas layer.

| file | rows | what |
|---|---:|---|
| `icmr_2012_india_cities.csv` | 134 | Indian cities, ICMR programme |
| `siniscalco_1966_sardinia.csv` | 97 | Sardinian villages by altitude, 1966 |
| `smru_2017_border.csv` | 77 | Thai-Myanmar border, migrant and resident populations |
| `madan_2010_india.csv` | 75 | Indian school screening |
| `lao_2019_villages.csv` | 36 | Lao villages |
| `alriyami_2001_oman.csv` | 38 | Oman, regional |
| `dehshal_2013_iran_provinces.csv` | 29 | Iran by province |
| `alhamdan_2017_saudi_regions.csv` | 26 | Saudi Arabia by region |
| `guangdong_2012_china_cities.csv` | 26 | Guangdong by city |
| `who_1985_beta_heterozygotes.csv` | 25 | WHO global estimates, 1985, read off page images |
| `ethiopia_2018_woredas.csv` | 21 | Ethiopia by woreda |
| `who_tif_2008_se_asia.csv` | 21 | WHO south-east Asia estimates |
| `nepal_2020_districts.csv` | 15 | Nepal by district |
| `malaysia_2019_states.csv` | 30 | Malaysia by state |
| `surveys.csv` | 35 | the 1925-1965 historical set |
| the rest | — | smaller country files, leads, and the sources list |

`data/leads.csv`, `data/modern_era_leads_2026-11-30.csv` and `data/india_1966_review_leads.csv` hold rows
that are not yet verified. They are labelled and must not be counted as data.

## Verification

Every row states how it was read: `VERIFIED` from the page image or the paper's own text, `SECONDARY` when
it was read inside another paper's review, `PENDING_VERIFICATION` when it came from an agent and has not
been checked at the source. **764 rows are VERIFIED, four are VERIFIED_WITH_CORRECTION, six are SECONDARY,
and the rest carry a written reason.**

A table is read from the rendered page, never from the OCR text of the same page, because the OCR keeps
the digits and loses the rows.

## Licence and provenance

Transcribed facts from published papers, with short quotations for verification. The papers themselves are
not redistributed. Each row names its source, page and link.
