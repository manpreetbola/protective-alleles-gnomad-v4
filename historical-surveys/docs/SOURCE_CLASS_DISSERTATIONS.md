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

## The harvest plan

1. Pull `_djvu.txt` for the 64 HLA, 31 thalassaemia, 23 sickle, 4 favism and 106 malaria
   items into `research/corpus/theses/`. The texts average 70-130 KB, so the whole set is
   under 30 MB.
2. Run `ocrscan` over the corpus to rank items by measurement-line density. A thesis with
   no numbers in it costs one download and nothing else.
3. Read the ranked items' tables from page images, two decimals and a denominator per
   row, and record each one with its own `extract_*.py` and its own arithmetic checks.

Step 2 is the part that exists already and is why this fits the tools in this repository.

## What this changes about the campaign

The 1970-1989 band carries 38 rows across six countries and 1990-1999 carries 4. The
haemoglobinopathy theses inside this corpus are dated 1952, 1954, 1956, 1957, 1958, 1962,
1964, 1967, 1968, 1969, 1970, 1971 and 1985, and the places named in their titles include
North Africa, Morocco, Cambodia, Algeria, Réunion and Liberia. Several of those are bands
and countries that are thin today.

The class reaches past those thin bands. A 1975 dissertation that types 1,291 donors for
nineteen specificities produced twenty-one checked rows from a sixty-four-page book, and
the HLA group alone has sixty-four such books.
