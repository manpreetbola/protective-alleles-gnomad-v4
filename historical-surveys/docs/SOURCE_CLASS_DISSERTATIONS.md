# A source class nobody has mined: the dissertation corpus

Written 2026-12-02. Every number in this file was measured on that date, against the
live archive.org API, and the one table extracted is checked cell against cell.

## What was found

archive.org holds **415,754 items** in `collection:(theses-and-dissertations)`, of which
**397,704 are `mediatype:texts`**. **237,350** of those sit in `collection:(leiden-university)`,
a digitisation programme that filmed European medical and science dissertations, largely
German and French, from the 1880s to the 1990s.

Across the whole collection **2,888 of the 415,754 items are lending-restricted**, 0.7 per
cent, and inside the Leiden subset 50 of 237,350. Every item returned by the HLA,
thalassaemia, sickle and favism searches below is unrestricted: all four searches returned
**zero** restricted items. For those, `_djvu.txt` and `_djvu.xml` carry no `private` flag
and `https://archive.org/download/<id>/<id>_djvu.txt` returns 200.

```powershell
# the whole route, three calls
# 1. find items
https://archive.org/advancedsearch.php?q=collection:(theses-and-dissertations)+AND+title:(HLA)
    &fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=date&fl%5B%5D=language&rows=200&output=json
# 2. read the OCR text, no key, no login
https://archive.org/download/<identifier>/<identifier>_djvu.txt
# 3. read the page, for any table
https://archive.org/download/<identifier>/<identifier>.pdf
```

## Why this matters for the atlas

The corpus is not a thalassaemia source that happened to turn up. It is a **frequency
source class** that covers most of the catalogue at once. Titles counted on 2026-12-02:

| search | items returned | what they are |
|---|---|---|
| `title:(HLA)` or `title:("HL-A")` | **64** | antigen frequency studies, 1971-1988, nearly all German or French, nearly all `HLA-Antigenfrequenzen bei ...` against a control series |
| `title:(thalass*)` and spellings | **31** | haemoglobinopathy theses dated 1952 to 1985, mixed with false friends from the same word stem (Thalassiophyllum, Thalassothérapie, Thalassinidea) |
| `title:(sichelzell*)`, `title:(drepano*)`, `title:(sickle)` | **23** | sickle-cell studies dated 1959 to 1988, plus a moss genus (Drepanocladus) and a collembolan genus (Drepanocyrtus) |
| `title:(favisme)`, `title:(glucose-6-phosphat*)` | **4** | favism, including Corsica 1969 |
| `title:(h?moglobin*)` | 200 (capped) | mostly 19th-century haemoglobinuria; the haemoglobinopathy items inside it need a full-text pass |
| `title:(malaria)` | **106** | the malaria hypothesis literature, where G6PD and sickle frequencies are the data |

## The rest of the catalogue, counted the same way

The corpus is not limited to the carrier phenotypes. Titles counted on 2026-12-02, with
the restricted count beside each:

| search | total | restricted |
|---|---|---|
| blood groups (`Blutgruppe*`, `blood group*`) | **111** | 4 |
| enzyme polymorphisms (`Polymorphismus`, `polymorphism*`, `polymorphisme`) | **72** | 1 |
| cystic fibrosis (`Mukoviszidose`, `cystic fibrosis`, `Mucoviscidose`) | **47** | 0 |
| haemochromatosis | **30** | 0 |
| alpha-1 antitrypsin | **29** | 0 |
| interleukin | **21** | 0 |
| cytokine / Zytokin | **20** | 0 |
| population genetics | **15** | 0 |
| phenylketonuria | **9** | 0 |
| KIR | **2** | 0 |
| TNF / Tumornekrosefaktor | 0 | 0 |

The blood group count is the one that changes a target. Target 1 of `PLAN.md` is Mourant,
Kopec and Domaniewska-Sobczak, *The Distribution of the Human Blood Groups and Other
Polymorphisms*, which is lending-restricted on archive.org and was logged as blocked. The
**107 unrestricted blood group dissertations** are the primary studies that compilation
was built from. The compilation is a digest of this literature, and the literature is open.

Seventeen of the thirty artifacts in the genome atlas are HLA. The sixty-four HLA
dissertations are disease-association studies with a **control series in the same table**,
which is how a protective direction can be read off a 1975 table at all.

The atlas also has `phenotype:g6pd-deficiency` as its only phenotype entity, and the
favism and malaria theses carry exactly that measurement in populations the English
literature does not index.

## The first extraction, verified

`scripts/extract_tzschoppe_1975_hla.py` reads Tabelle 1 and Tabelle 2 from
`IA41556033_0089`: Tzschoppe, *Gen- und Haplotypfrequenz des HL-A-Systems bei 1291
Blutspendern der Mainzer Transfusionszentrale*, inaugural dissertation, Mainz, 1975.

Output: `data/tzschoppe_1975_mainz_hla.csv`, 21 rows, 19 antigens plus one blank per
locus, with n typed, n positive, printed phenotype percentage, gene frequency by
Bernstein, gene frequency by maximum likelihood, printed standard error and recomputed
standard error.

Checks the script runs and that all pass:

- every printed phenotype percentage recomputes from its own counts to two decimals, in
  all 21 rows
- every printed gene frequency recomputes by `1 - sqrt(1 - f)`, in all 19 antigen rows
- every printed standard error recomputes by `sqrt(f / (4n))` within 1.2 per cent
- **both loci close to 1.0000** when the blank is added: LA 0.8727 plus 0.1273, FOUR
  0.8092 plus 0.1908. This is the strongest check the table allows, because it ties every
  row in a locus together at once.

Two standard-error cells sit under a pen annotation. The digit was recovered by
recomputing the standard error from the counts; the csv records the recomputed value and
the notes column says which cell it is. No digit was guessed from the scan.

## The second extraction, verified

`scripts/extract_bienzle_1985_liberia.py` reads Table 6 from `IA41547201_0072`,
*Beta-Thalassaemie und Sichelzell/Beta-Thalassaemie in Liberia (Westafrika)*, inaugural
dissertation, 1985, printed page 27, PDF page index 30.

Output: `data/liberia_1985_tribes.csv`, 12 rows, one per Liberian tribe, with n examined,
the five printed genotype percentages, the carrier counts derived from n and the
percentage, and the residual percentage the five columns leave unaccounted.

Four checks, all independent of each other, all pass:

- the twelve tribe sizes sum to **1,578**, the total the text states for the study
- the derived heterozygote counts sum to **140 of 1,578 = 8.87 per cent**, and the text
  states **8.9 per cent**
- the homozygous beta-thalassaemia counts sum to **3**, and the text states the syndrome
  occurred *dreimal*
- the S/beta-thalassaemia counts sum to **4**, and the text states *viermal*

This is the table the campaign wanted. Liberia was not in the ledger for 1970-1999, and
the thesis reports more than a frequency: it reports a **significant negative Spearman rank
correlation between the A/beta-thal frequency and the Hb AS frequency across the twelve
tribes, p<0.05**. Two malaria-protective alleles trading off inside one country is the
subject of this repository, measured by someone in 1985 and never indexed anywhere.

## One refusal, and why it is in here

`IA41538111_0018`, *Le Favisme en Corse*, 1969, is the obvious next source for
`phenotype:g6pd-deficiency`. It is a refusal. The thesis reviews G6PD frequencies worldwide
and reports family cases, and its own text states that **no statistic has been carried out
on the deficiency in Corsica**. It has no denominator to give, and reading a page of it for
a number would have meant quoting somebody else's country as if it were Corsica.

A source class is not a source. The count of 4 favism theses is a count of candidates, and
one of the four is a review.

## Routes that are blocked, measured

These are recorded so a later session does not spend an hour rediscovering them.

**The three archive.org workshop proceedings cannot be read.** `histocompatibili0000conf`
(1965, National Academy of Sciences), `clinicalhistocom0002unse` (1978) and
`histocompatibili0000unse` (2000) are lending-restricted: `access-restricted-item: true`,
and `_djvu.txt`, `_djvu.xml`, `_hocr_searchtext.txt.gz` and the `.pdf` all carry
`private: true`.

**Search-inside has no public backend.** The BookReader configuration advertises
`//{{server}}/fulltext/inside.php`. That endpoint answers **200 with JSON** on an
unrestricted item and **403 "Item not available"** on a lending-restricted one, so the
loan is the block and the endpoint itself is fine. The modern reader uses
`ia-fts.archive.org`, which is **NXDOMAIN** from outside archive.org. `openlibrary.org/search/inside`
returned a 200 with no result block in the HTML, then timed out on two retries.

**The control test matters.** The first attempt at a control used items that the
advancedsearch filter had not actually excluded from `inlibrary`, so both controls were
restricted and the 403 proved nothing. A control has to be checked for
`access-restricted-item` before its result is read.

## The harvest, run

Step one and step two are done and measured.

`scripts/harvest_theses.py` pulled `_djvu.txt` for all **120** items across the HLA,
thalassaemia, sickle and favism queries. Each query reported its own restricted count and
each reported **zero**. **120 of 120 downloaded, in 12 seconds on a warm cache and 26
seconds cold**, 16.0 MB in total, into `research/corpus/theses/`. The texts stay on disk so
a table can be re-read without a second download.

The queue is `queues/thesis_candidates.csv`, 120 rows, one per item, carrying character count,
count of lines with a percentage sign, count of table captions, count of frequency words,
count of denominator words and a crude score. The score is not a verdict; it is an ordering
for reading. It puts a 1960 thalassotherapy dissertation at the top because that book prints
a great many percentages about seawater, which is the kind of mistake a word-count score
makes.

What remains:

1. Read the queue, discard the items whose table captions are about something else, and open
   the page images of the rest.
2. Extract each table under its own `scripts/extract_*.py` with its own arithmetic checks, the
   way `extract_tzschoppe_1975_hla.py` does.
3. Do the same for the blood group, haemochromatosis and cytokine groups, which are counted
   above and not yet harvested.

## What this changes about the campaign

The 1970-1989 band carries 38 rows across six countries and 1990-1999 carries 4. The
haemoglobinopathy theses inside this corpus are dated 1952, 1954, 1956, 1957, 1958, 1962,
1964, 1967, 1968, 1969, 1970, 1971 and 1985, and the places named in their titles include
North Africa, Morocco, Cambodia, Algeria, Réunion and Liberia. Several of those are bands
and countries that are thin today.

The class reaches past those thin bands. A 1975 dissertation that types 1,291 donors for
nineteen specificities produced twenty-one checked rows from a sixty-four-page book, and
the HLA group alone has sixty-four such books.
