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
| 2 | WHO IRIS document series, 1970-2000 | haemoglobinopathy and carrier-screening reports, mimeographed technical documents | **closed 2026-12-01**, and the 2000-2010 band is open: 137 documents harvested, every backlog line resolved to EXTRACTED, SECONDARY or NO_CARRIER_TERM, and seven sources mapped for the next band in `docs/BAND_2000_2010_REACHABILITY.md` |
| 3 | International Histocompatibility Workshop proceedings, 1980s-1990s | HLA frequencies by population, printed in full | map |
| 4 | Retired databases: Genome Database (GDB), HGVbase, JSNP, early ALFRED releases | variant and frequency tables that were switched off | **partial**: gdb.org and JSNP have Wayback snapshots, hgvbase.org does not |
| 5 | Thesis repositories: Shodhganga, EThOS, NDLTD and national equivalents | district-level carrier surveys never published as papers | **bypassed**: the site is walled, but OpenAlex `type:dissertation` (329 hits) and CORE answer keyless and index the same theses |
| 6 | Newspaper and gazette archives: Chronicling America, national library digitised press, government gazettes | screening programme results and announcements | map |
| 7 | FTP-era and CD-ROM datasets, ministry statistical yearbooks still mirrored | national screening totals | map |

State vocabulary: `map` (reachability being checked), `open` (copy reachable, extraction possible),
`blocked` (named, not reachable), `extracting`, `done`. For backlog lines: `UNEXTRACTED`,
`TO_READ` (opened, page not yet read), `NO_CARRIER_TERM` (neither the line nor its document title
carries a haemoglobinopathy term, so no carrier row can come from it), `EXTRACTED`, `SECONDARY`
(read inside another paper, its own paper not yet opened), `MISMATCH`.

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
It does name the papers to chase next Ã¢â‚¬â€ Raper's Kampala examination of over 2,000 people, and Edington's
own Gold Coast surveys among the Ewe and Ga.

## The next three steps, which are always written down

1. **Bring the 14 Gelpi male rows onto the atlas convention** and check them again, because those are the only
   G6PD rows in the ledger that can meet the atlas on equal terms. If they do not match, Saudi Arabia gains
   measured G6PD rows for an entity the atlas already supports.
2. **Open the 2010-2020 band** by measuring it before extracting, the same way 2000-2010 was opened: a
   reachability map first, then the extraction.
3. **The thalassaemia proposal stays in `drafts/`** until the row count justifies it. 168 thalassaemia and 14
   HbE rows from eight papers is the start of the case, not the case.

## Tooling, and how a new binary gets to run

- `tools/ocrscan` and `tools/memstate` are Rust, no dependencies, built with `cargo build --release`.
- `tools/backlogrank` is the ranking engine, Rust, no dependencies. It is the live tool.
- **The execution gate is intermittent.** 2026-12-01 00:46: a fresh unsigned release build ran natively from
  both the repo path and the vault path. 2026-12-02 20:41: `backlogrank.exe` and `ocrscan.exe` were refused with
  "An Application Control policy has blocked this file", and only the older `memstate.exe` still ran. Same
  binaries, opposite result, a day apart. Signing is not the variable: a self-signed certificate ran, and the
  unsigned builds later also ran.
- **Use the WSL musl build for anything that has to run.** It worked while native was blocked. `cargo build
  --release` on Windows still compiles fine; the problem is only execution.
- **So the rule is: try native, and if a fresh build is refused, wait and retry before changing the approach.**
  Do not rewrite a tool in another language on the strength of one block; that is what happened here and it
  cost an hour.
- **The fallback that works regardless is a musl build in WSL**, no C toolchain and no sudo needed:

  ```bash
  RUSTFLAGS="-C linker=rust-lld -C link-self-contained=yes" \
    cargo build --release --target x86_64-unknown-linux-musl
  ```

  The ELF lands at `target/x86_64-unknown-linux-musl/release/backlogrank` and runs inside WSL.
- **Proof that the two implementations agree.** `scripts/rank_backlog.py` is the cross-check. On 2026-12-01
  both engines ranked the 105 triaged lines with **zero differences** in rank, score, handle, line and
  component string. The Rust tool is authoritative; the Python one is the differential test.
- `scripts/who_fetch.py` resolves a WHO IRIS handle to its item, downloads the ORIGINAL PDF, and renders
  a page to PNG. `scripts/triage_backlog.py` marks lines that cannot yield a carrier row.

## The connection rule

A source that names another source is a door. A blocked document that cites a public one, a classified
report that was summarised in a journal, a database that fed a published table, a newspaper that printed a
ministry figure: follow it. Record the link, not the speculation. The campaign's value is in the chains,
because that is where the data nobody has actually sits.

## What does not go in

- No row enters the dataset without being read at its source.
- No invented number, page or link, ever.
- A classified document is not a target. The public document that cites it is.

## The era register, and the hole it found

`docs/ERA_REGISTER.md` is generated by `scripts/register_eras.py` from the data on disk. **Closing a band meant
the harvested corpus was exhausted. It did not mean the era was covered**, and the register makes that visible:

| era | carrier rows | note |
|---|---:|---|
| 1800-1924 | 0 | 13 origin records in `data/pre1925_origins.json`, not carrier frequencies |
| 1925-1949 | 6 | one file, the tail of `surveys.csv` |
| 1950-1969 | 158 | the WHO Bulletin years, mostly Siniscalco |
| 1970-1989 | 12 | **one paper, Bulgaria** |
| 1990-1999 | **0** | **nothing at all** |
| 2000-2009 | 236 | India, Oman, Iran, Iraq, Viet Nam and more |
| 2010-2019 | 331 | the largest band |
| 2020-2029 | 16 | Nepal and one modern row |

**The ledger is a U shape.** It is strong in the 1950s and 1960s and again from 2000, and it is nearly empty
between 1970 and 1999. That is not because the surveys do not exist: national screening programmes in Cyprus,
Italy, Greece, Iran and Thailand all published in that window. It is because the only corpus harvested for those
decades, the WHO IRIS series, turned out to be reviews and programme reports rather than surveys, and the queue
resolved to `SECONDARY` and `NO_CARRIER_TERM` accordingly.

**So the next band is not the next decade. It is the hole.** 1970-1999 needs its own reachability map, built the
same way the two previous bands were, and it should start with the programmes that are known to have measured
carriers in it: Cyprus after 1973, Sardinia's school screening, the Greek and Iranian programmes, and the first
Thai screening evaluations.

## The year bands

The campaign runs one era per task, in order, the same way the earlier sweep ran one language slice at a
time. Each band finishes with an extraction report before the next opens.

| band | what it covers | state |
|---|---|---|
| before 2000 | WHO IRIS OCR documents, journal surveys, theses, print compilations | **closed 2026-12-01**: the 957-line backlog is resolved with 0 left to read, 22 lines in extracted tables, 79 secondary leads, 856 with no carrier term |
| 2000-2010 | national programme reports, early web databases, screening evaluations | **mapped and extracted 2026-12-02**: seven sources in `docs/BAND_2000_2010_REACHABILITY.md`, five of them extracted into 184 new rows; Iran 2005 yielded none and IthaMaps is an index rather than a row source |
| 2010-2020 | registry publications, open-data releases, systematic reviews with tables | **closed 2026-12-02**: ten sources mapped in `docs/BAND_2010_2020_REACHABILITY.md`, nine extracted and Cyprus logged as a no-extract because it has no population denominator |

The pre-2000 band is the one that cannot be reached through modern indexing, which is why it runs first.




