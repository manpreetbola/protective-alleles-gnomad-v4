# What this ledger can offer genomeOS, measured

Written 2026-12-02. Every number here is printed by `scripts/genomeos_offer.py` on that
date, computed from the files in `data/`. Nothing is estimated, and the script asserts none
of it.

## The one-line answer

**Three hundred and four rows carry a phenotype the catalogue already knows, and two
hundred and eighty-two of them carry a printed denominator.** Three hundred and twenty-one
more rows are blocked on a single missing entity, thalassaemia. That is the whole
submission in one sentence, and the second half is the issue.

## What the ledger holds

| bucket | rows | rows with a denominator | files | years |
|---|---:|---:|---:|---|
| thalassaemia | **321** | 270 | 19 | 1949-2021 |
| G6PD deficiency | **202** | 191 | 15 | 1964-2020 |
| phenotypes the catalogue does not define (HLA, ABO, blood groups) | 110 | 16 | 7 | 1937-1985 |
| HbS and sickle-cell | **102** | 91 | 13 | 1950-2011 |
| HbE | 81 | 74 | 6 | 2000-2019 |
| HbD | 32 | 32 | 2 | 2000-2010 |
| HbCS | 22 | 22 | 1 | 2017 |
| HPFH | 7 | 7 | 1 | 2000 |
| mixed or none detected | 2 | 1 | 1 | 2001 |
| **total** | **879** | **704** | 35 distinct | 1937-2021 |

Lead, backlog and source lists are excluded from these counts.

## Which of those the catalogue can take today

The atlas carries `hbs-rs334` and `phenotype:g6pd-deficiency` among its thirty artifacts.
Thalassaemia is not in it, and neither are HbE, HbD, HbCS or HPFH.

| phenotype | artifact | rows | with a denominator | today |
|---|---|---:|---:|---|
| HbS and sickle-cell | `hbs-rs334` | 102 | 91 | accepted |
| G6PD deficiency | `phenotype:g6pd-deficiency` | 202 | 191 | accepted |
| thalassaemia | none | 321 | 270 | refused on the entity |
| HbE, HbD, HbCS, HPFH | none | 142 | 135 | refused on four entities |

So the pilot does not have to argue for anything new. Two hundred and eighty-two rows carry
a denominator and belong to an artifact already in the catalogue.

The thalassaemia ask is one entity. The other four phenotypes are a separate and later ask,
and mixing them into the first issue would turn a narrow, decidable request into a
catalogue-wide one.

## The sampling designs, against their seven

Their `CARRIER_OBSERVATIONS_SCHEMA` defines `population_random`, `healthy_reference`,
`clinical_case`, `clinical_control`, `newborn_screening`, `carrier_screening` and
`convenience`. Assigning our rows by the text in their own `population` and
`sampling_frame` columns gives:

| design | rows | example |
|---|---:|---|
| `carrier_screening` | 316 | Saudi premarital couples, India pregnant women, Iran prevention programme |
| `convenience` | 263 | hospital series with no stated sampling frame |
| `population_random` | 251 | Ethiopia woredas, Lao villages, Cyprus and Sardinia village surveys |
| `healthy_reference` | 43 | blood donors |
| `clinical_case` | 5 | case series |
| `newborn_screening` | 1 | Oran 1977 cord blood |

Six of their seven designs are in use. The 263 rows marked `convenience` are the ones whose
own text states no frame, and they are marked that way on purpose rather than promoted.

## The gap that matters more than the phenotype argument

**No file in `data/` carries a coordinate.** Not a latitude, longitude, radius or geohash
in thirty-five files. Places are recorded as names: `"Abobo woreda, Gambela Region"`,
`"Oran, maternity hospital"`, `"Assemini, Sardinia (altitude 6 m)"`.

Their contract refuses to default a coordinate, a radius, a sampling design or a date. A
name is not a coordinate. Every row we offer therefore needs one derivation step that has
not been done, and how it is done decides whether the rows are acceptable:

1. Resolve the place against a named gazetteer and record the gazetteer and the match in a
   `coordinate_source` column. A coordinate whose origin is not written down is a
   defaulted coordinate.
2. Mark the result as a proposal. Their rule says an automated value may not be presented
   as reported, and a gazetteer match is automated.
3. Refuse the row where the name does not resolve. `"Lake Copais"` and `"Mersin"` resolve
   cleanly. `"centre-sud de la République"` does not, and snapping it to the nearest city
   would fabricate a coordinate faster than any other mistake available here.

The refusal belongs in the issue as a stated condition, not in a workaround.

## What is in the repository, and what is not

**Pushed to the repository:** every CSV under `data/`, every `extract_*.py` that
reproduces them with its own arithmetic checks, both reading queues, the documents, the log
and the Rust tools.

**On this machine only:** `research/corpus/theses/` (120 OCR texts, 16.0 MB), the harvested
WHO corpus, and the downloaded PDFs and page images. Those are third-party scans. They are
not committed, they are re-derived by `scripts/harvest_theses.py` from identifiers that are
committed, and archive.org holds the originals. The one thing here that would hurt to lose
is `models/fastembed_cache`, which belongs to the vault and not to this campaign.

**Going to genomeOS:** only what their contract accepts. One table in their shape, its
provenance, and a stated refusal condition. Not the repository, not the corpus.

## The order of operations

**One. Issue, in `bschilder/genomeOS`, before any code.** Their `AGENTS.md` says to open an
issue and let it be triaged rather than arrive with an unrequested feature PR. The issue
states their four required things.

- **Objective.** Make historical carrier-frequency data landable. Two hundred and eighty-two
  rows with denominators belong to artifacts the catalogue already carries, and there is no
  schema in the tree that can express them.
- **Measurable output.** One table of 26 rows in `CARRIER_OBSERVATIONS_SCHEMA` shape, every
  row carrying a printed denominator, a printed percentage that recomputes from it, a date,
  a place, one sampling design and a `coordinate_source`. Success is that table validating
  under their checker with no field defaulted.
- **Component.** `genomeos/observations/schema.py`, where `CARRIER_OBSERVATIONS_SCHEMA` is
  defined, and whatever adapter consumes it. A thalassaemia entity would be a change in
  `data/store/artifacts/` and is a separate ask.
- **Assumptions and refusal conditions.** Coordinates come from a named gazetteer and are
  marked as proposals. Rows whose place does not resolve are refused rather than snapped.
  Rows without a printed denominator are refused. No value is LLM-derived: every row was
  read from a page image and its percentage recomputed against its own counts.

**Two. The pilot, attached to the issue as evidence.** Twenty-six Saudi rows, each with a
date, a denominator, a percentage that recomputes and one design, `carrier_screening`. The
file lives in `pilot/genomeos/` and never in `data/`, or the era register counts it as
ledger rows.

**Three. The PR, only after they say yes.** The body carries `Closes #<issue-number>`, so
the merge closes the issue and the issue keeps the argument. Every public action gets a
line through `python scripts/log_line.py "<what>" --target <n>`, and the repo action
through `python scripts/repo_log.py add --kind issue --number <n> --url <url>`.

**Four. Nothing is posted until Mannu says so.**
