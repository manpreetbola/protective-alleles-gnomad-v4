## What happens

`scripts/fetch_afnd_frequencies.py` fails immediately. Every endpoint it calls returns HTTP 404:

```
/hla6006a.asp   HTTP 404
/kir6002a.asp   HTTP 404
/cyt6001a.asp   HTTP 404
```

The site itself is up: `https://www.allelefrequencies.net/` returns 200, with a new front end and new routes
(`/hla/`, `/kir/`, `/cytokine/`, `/populations/`, `/api-documentation/`). The Wayback Machine's last capture
of `hla6006a.asp` is 2026-10-04, so the rebuild happened after that.

**AFND now has a JSON API.** `scripts/fetch_afnd_frequencies.py` still scrapes the old `.asp` pages, so the
AFND corpus cannot be re-fetched until the script is pointed at the API.

## The new API, as documented

Docs: https://www.allelefrequencies.net/api-documentation/

**`GET https://www.allelefrequencies.net/api/hla/allele-frequencies/search`**

Parameters (from the docs table):

| parameter | values |
|---|---|
| `allele` | `A*01:01` |
| `locus` | A, B, C, DPA1, DPB1, ... |
| `country` | `Albania` |
| `geographicalRegion` | `Europe` |
| `ethnicity` | `Amerindian` |
| `populationStandard` | `goldOnly`, `goldAndSilver` |
| `showFrequencies` | `positives`, `negatives` |
| `dataset` | `Literature`, `Proceedings of IHWs`, `Unpublished` |
| `typeStudy` | `Anthropology Study`, `Blood Donor`, ... |
| `sortBy` | `allele`, `alleleFrequencyDesc`, `population`, `populationFrequencyDesc` |

The documentation's own examples use `size=100`. Paging parameters `page` and `size` work:

```
GET .../api/hla/allele-frequencies/search?locus=A&page=2         -> 200
GET .../api/hla/allele-frequencies/search?locus=A                -> 200, totalElements ...
```

Response is paginated JSON: `content`, `totalElements`, `currentPage`, `size`, `totalPages`. Each record:

`allele`, `calculatedFrequency`, `countryCode`, `dataset`, `ethnicity`, `geneFrequency`, `notes`,
`phenoFrequency`, `population`, `populationId`, `populationStandard`, `sampleSize`, `sampleYear`, `typeStudy`

So the fields the adapter needs (`population`, `sampleSize`, `allele`, allele frequency) are all there. The
frequency arrives as `geneFrequency` and `phenoFrequency` (two fields, not the old `indivs_over_n` /
`alleles_over_2n` columns), and `calculatedFrequency` can be null.

## What else is on the API

- `/api/hla/haplotype-frequencies/search` exists: 400 without its required parameters.
- `/api/kir/gene-frequencies/search` exists but returned 500 on both a bare and a `locus=` request.
- A cytokine endpoint was not found: `/api/cytokine/allele-frequencies/search` and
  `/api/cytokines/allele-frequencies/search` both 404.
- Only the HLA allele-frequency endpoint has documentation on the api-documentation page.

## What I did not do

I did not rewrite the fetcher. It is a 200-line script whose output feeds the AFND corpus and the HLA,
cytokine and KIR artifacts, and the shape of the new API response differs (`geneFrequency` vs the old column
layout), so the mapping needs a decision about the two frequency fields before a rewrite. If you want it, say
which frequency field the adapter should read and I will write the new fetcher against the API.

Context: this came up while extending the correlation-range question in #519 to the AFND-fitted layers. Their
observations come from this fetch, so the variogram could not be run for those 28 artifacts.

I also checked whether any issue already reported this: none does, hence this one.
