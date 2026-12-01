# The archive campaign: plan, state and next steps

This file is the durable plan. It is updated as work happens, and every update is committed. A session
that starts cold reads this file, then `docs/RESEARCH_LOG.md`, and knows exactly where the work stands.

## The premise

The indexed web begins around the mid-1990s and covers only what somebody chose to publish there. Health
ministries, WHO, universities and screening programmes produced measured data for decades in print,
mimeograph, thesis, microfilm and early digital formats that no search engine ever crawled. The rows we
already have come from the journal literature. The rows nobody has are in the archives.

## The rule for this campaign

Map first, extract second. For every target: is a usable copy reachable, in what format, and what would
extraction cost. A target that cannot be reached is recorded with the searches that were run, and the
campaign moves on.

## Targets, in order of expected yield

| # | target | what it holds | state |
|---|---|---|---|
| 1 | Mourant, Kopec and Domaniewska-Sobczak, *The Distribution of the Human Blood Groups and Other Polymorphisms*, 1954 / 1958 / 1976 | blood group frequencies tabulated by population worldwide, the largest pre-digital compilation in the field | **restricted**: two archive.org scans, OCR present, borrowing restricted; full-text snippets searchable |
| 2 | WHO IRIS document series, 1970-2000 | haemoglobinopathy and carrier-screening reports, mimeographed technical documents | **open, first tables extracted**: 137 documents harvested with OCR, and the 1985 working group report yields Tables 2A and 2B |
| 3 | International Histocompatibility Workshop proceedings, 1980s-1990s | HLA frequencies by population, printed in full | map |
| 4 | Retired databases: Genome Database (GDB), HGVbase, JSNP, early ALFRED releases | variant and frequency tables that were switched off | **partial**: gdb.org and JSNP have Wayback snapshots, hgvbase.org does not |
| 5 | Thesis repositories: Shodhganga, EThOS, NDLTD and national equivalents | district-level carrier surveys never published as papers | **bypassed**: the site is walled, but OpenAlex `type:dissertation` (329 hits) and CORE answer keyless and index the same theses |
| 6 | Newspaper and gazette archives: Chronicling America, national library digitised press, government gazettes | screening programme results and announcements | map |
| 7 | FTP-era and CD-ROM datasets, ministry statistical yearbooks still mirrored | national screening totals | map |

State vocabulary: `map` (reachability being checked), `open` (copy reachable, extraction possible),
`blocked` (named, not reachable), `extracting`, `done`.

## The log discipline

Every action appends one line to `docs/RESEARCH_LOG.md` **at the moment it happens**, with the tool that
did it:

```bash
python scripts/log_line.py "Mourant 1976: found a scan on archive.org, identifier X, OCR present"
python scripts/log_line.py "WHO IRIS: search returns scanned PDFs, no OCR" --push
```

The log is the receipt. A later session reads the log and the state table and continues. Nothing is
written from memory at the end of a session.

## First document read

Edington and Lehmann, "Sickle-cell Trait and Malaria in Africa", *Bulletin of the World Health
Organization* 1956, p. 837 (handle 10665/265748). Read in full from the WHO OCR text bundle, 19,024
characters. It is a discussion piece, not a survey: four numeric statements, no carrier-frequency table.
It does name the papers to chase next — Raper's Kampala examination of over 2,000 people, and Edington's
own Gold Coast surveys among the Ewe and Ga.

## The next three steps, which are always written down

1. Run the reachability map on targets 1 to 4 and record each result the moment it is known.
2. Open the first target that comes back `open` and describe its table structure before extracting.
3. Extract only after the structure is described, one table at a time, each row logged as it is read.

When a target finishes, the next unopened target becomes the work. When all seven are mapped, the map is
re-ranked by yield and the campaign continues down the list.

## The connection rule

A source that names another source is a door. A blocked document that cites a public one, a classified
report that was summarised in a journal, a database that fed a published table, a newspaper that printed a
ministry figure: follow it. Record the link, not the speculation. The campaign's value is in the chains,
because that is where the data nobody has actually sits.

## What does not go in

- No row enters the dataset without being read at its source.
- No invented number, page or link, ever.
- A classified document is not a target. The public document that cites it is.

## The year bands

The campaign runs one era per task, in order, the same way the earlier sweep ran one language slice at a
time. Each band finishes with an extraction report before the next opens.

| band | what it covers | state |
|---|---|---|
| before 2000 | WHO IRIS OCR documents, journal surveys, theses, print compilations | **extracting** |
| 2000-2010 | national programme reports, early web databases, screening evaluations | queued |
| 2010-2020 | registry publications, open-data releases, systematic reviews with tables | queued |

The pre-2000 band is the one that cannot be reached through modern indexing, which is why it runs first.
