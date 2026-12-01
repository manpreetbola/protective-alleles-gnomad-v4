# Mistakes, and what each one changed

Kept in public so the same error is not repeated in a later session.

## 2026-11-30 — PubMed before the corpus was exhausted

Siddoo 1956 and Chatterjea 1957 were chased through PubMed by author name while the 137 harvested WHO
documents still held **957 unextracted candidate lines**. The Siddoo citation was genuine (Blood
1956;11:197-210, PMID 13293196). The work was still out of order.

**Changed:** the campaign now measures the local backlog before opening any external index. The count is
in `research/corpus/era_backlog.csv`, every line state `UNEXTRACTED`. Nothing else starts while that number
is above zero, unless the backlog has no rows for the era being worked.

## 2026-11-30 — OCR of a table treated as data

The WHO 1985 Tables 2A and 2B come through the repository's TEXT bundle as a column dump. The OCR preserves
the numbers but not which row they belong to.

**Changed:** every table is read from a rendered page image. The OCR is used to find the table and nothing
more.

## 2026-11-30 — a review's citation recorded as a survey

Six Indian rows were read inside the 1966 WHO review and filed. They are second-hand.

**Changed:** a row read inside another paper is labelled `SECONDARY` and cannot enter the dataset until its
own paper is opened.

## 2026-12-01 — a harvest threshold reported as a backlog

The era's backlog was reported as **957 unextracted candidate lines**. That number was produced by the
harvest rule, which kept any line carrying a printed percentage and a capitalised token. Measured against a
carrier vocabulary, **105** of those lines carry a haemoglobinopathy term in the line or in their document's
own title. The other 852 are budget reports, staffing tables and general public-health text.

**Changed:** a count becomes a queue only after a relevance test. `scripts/triage_backlog.py` marks the
lines no carrier row can come from, and `scripts/rank_backlog.py` orders what is left by relevance first.
The 957 stays in the log as what was measured; the 105 is what the work is.

## 2026-12-01 — a defect reported with a true cause that hid the real one

The semantic index was reported as "the chunk limit stops before the WHO corpus". That was true and it
was not the mechanism. The build walked `sorted(paths)`, so `genomeos/` came before `research/` and the
2,500-chunk budget was spent there. The exclusion filter skipped `node_modules` and `.git` but not
`.venv`, so numpy's test-data CSVs inside a virtual environment supplied **1,266 of 2,500 chunks**. Three
byte-identical MAP HbS CSVs supplied another 1,266 at 422 chunks each. Measured: **every one of the 2,550
chunks came from `genomeos/`; research/, memory/ and the campaign repo had zero.**

The report named the symptom and stopped. It was accurate about the limit and silent about the poison,
which is worse than a wrong cause because it reads as a diagnosis.

**Changed:** a defect report has to say what is actually in the thing, per root and per file, before it
says why the thing is thin. `scripts/semantic_index.py stats` now prints chunks and files per root and the
ten heaviest files, and `build` prints files taken and duplicates skipped per root as it walks. The fix that
followed from measuring: priority order instead of alphabetical, `.venv`/`site-packages`/`node_modules`/
`.git`/`target`/`__pycache__` excluded, de-duplication by sha256 with the first copy winning, and a query
cap of `--per-file` chunks so no single document can fill the answer.
