# Historical haemoglobinopathy surveys, 1925-1965

Thirty-three published allele and phenotype frequency measurements, transcribed from the original papers,
each with its page, its verbatim quote and the route by which it was read. Fourteen papers across Italy,
Greece, Cyprus, Turkey, India, Rwanda and points in between.

This exists because the pre-digital literature is invisible to every text-mining pipeline: the scans have
no text layer. Every row in `data/surveys.csv` was read from a page image or from the Internet Archive's
OCR of the exact journal issue, and carries a `verification` field saying which.

## The finding

**The sampling frame set the answer, and the original authors said so in print.**

| place | sample | result | source |
|---|---|---|---|
| Athens | 116 hospital adults, 1952 | 49·1% | Caminopetros, *Lancet* 1952:692 |
| Athens | 110 unrelated Greeks, 1953 | **0** | Choremis, Ikin, Lehmann, Mourant, Zannos, *Lancet* 1953:910, who called the earlier figure a technique artefact |
| Lake Copais | 21 members of selected families, 1951 | 57·1% | Choremis 1951 |
| Lake Copais | 108 unrelated adults, 1957 | 19% | Choremis 1957:1333 |
| Mersin | 138 hospital Eti-Turks, 1958 | 46·6% | Aksoy, Ikin, Mourant, Lehmann, *BMJ* 1958:938, who wrote it "considerably exceeds" a random sample |
| Mersin | 240 unselected Turks, 1958 | **0** | same paper |
| Cyprus | 65 of 80 in a village chosen for known cases | 47·7% | Banton, *AJHG* 1951:55 |
| Cyprus | 532 Limassol schoolchildren | 17·9% | Fawdry's survey, in Banton, p.54 |
| Cyprus | 100 random adults | 28% | Banton, p.53 |

![The sampling frame sets the answer](figures/frequency_spread.png)

## What the atlas already has, and what it does not

Checked against the Malaria Atlas Project `HbS_Data` layer the atlas fits from (1,287 rows, 110
countries, no year column), matching on sample size and citation:

- **10 rows are already in that layer** — Sukumaran's seven Gujarat rows, van den Berghe's Astrida at
  n = 1,000, Deliyannis's Sykia at n = 846, and one Lake Copais row under a different citation.
- **23 rows are not**, and eleven of those are thalassaemia trait, a phenotype the atlas has no entity
  for. Its thirty artifacts cover HbS, G6PD deficiency, four cytokines, seventeen HLA and four KIR.

![Coverage and overlap](figures/coverage_and_overlap.png)

Detail: [`docs/OVERLAP_CHECK.md`](docs/OVERLAP_CHECK.md).

The campaign to reach what the indexed web does not hold: [`PLAN.md`](PLAN.md), with the live log at [`docs/RESEARCH_LOG.md`](docs/RESEARCH_LOG.md).

Where the quantitative record actually begins, before 1925: [`docs/ORIGINS_1800-1925.md`](docs/ORIGINS_1800-1925.md). The first place-level counts of people are malaria spleen rates from 1900, the first per-person genetic measurement is a blood group table of 100 people in 1910, and the first sickling frequency comparison is 1923.

The finding tested rather than asserted: [`docs/ASCERTAINMENT_TEST.md`](docs/ASCERTAINMENT_TEST.md). The sampling frame explains more variance in the reported frequency than the country does (eta-squared 0.58 against 0.46 on 39 rows, permutation p = 0.0004), and the era explains almost nothing (0.08, p = 0.07), and it does so on the sickle-cell rows alone. Phenotype explains almost nothing. A counterexample inside one frame is kept in the record.

## The data

| file | what it holds |
|---|---|
| `data/surveys.csv` | 33 rows, 19 columns: place, population, year, phenotype, n examined, n affected, printed percentage, test method, source, page, quote, link, language, verification route, sampling frame, overlap verdict, notes |
| `data/sources.csv` | the 14 papers, with the pages each row came from |
| `data/leads.csv` | rows reported by search agents that are not yet verified on a page image |
| `data/modern_verified.csv` | five 1970-2020 rows verified against their open-access full texts, with the caveat each one carries |
| `data/pre1925_origins.json` | thirteen pre-1925 sources with their counts, the sequence from 1892 to 1923 |

Every row names its sampling frame as one of `population`, `schoolchildren`, `defined community`,
`selected family or village`, `hospital or clinic`. The frame is the most important column in the file.

## How the rows were read

1. Find the citation in PubMed's pre-1966 index. Non-English titles appear bracketed and translated.
2. Get the scan from the repository that holds the journal: Internet Archive serial scans (`sim_`
   identifiers) for the Lancet, the BMJ and the AJHG; `lib.itg.be` for the Belgian tropical medicine
   journal; Persée for French anthropology; `currentscience.ac.in` for the Indian letters.
3. Render the page at 200 dpi, or take the Internet Archive OCR text when it is clean.
4. Read the table, then check the printed percentage against the printed counts.
5. Record the page, the quote and the reading route.

Full method, including what does not work: [`docs/METHOD.md`](docs/METHOD.md).
Chronological search log: [`docs/LOG.md`](docs/LOG.md). Next steps: [`docs/PLAN.md`](docs/PLAN.md).

## Limits

- These are survey counts with the tests of their era (sickling tests of several kinds, osmotic
  fragility, electrophoresis later). They are not genotype counts.
- Trait and disease are not separated in every paper. Banton's Alithinou row of 31 includes three
  disease cases and is not a trait-only row.
- The thalassaemia rows are a different phenotype from the sickle-cell rows and must not be pooled
  with them.
- Historical place names are used as printed. No coordinates have been assigned yet.

## Licence and provenance

The data are transcribed facts from published papers, with quotations under fair use for verification.
Each row names its source and page. The papers themselves are not redistributed.
