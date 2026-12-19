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

## 2026-12-01 — a deficient count read from the wrong column

Gelpi 1967's Table 1 distributes DCPIP decolorization times across eight columns. The first read took the
**over 120 minutes** column as the deficient count and produced 35 of 329 males, 10.6 per cent. The paper
states 0.23 overall, 0.35 for oasis males, 0.44 for Qatif males and 0.07 for non-oasis males. None of them
reproduced. The methods give the reason: the upper limit of normal is **20 minutes**, so deficient is every
column above it. With that reading all four figures reproduce exactly.

**Changed:** a table's deficient count is whatever the paper's own methods define as abnormal, and the check
that the columns were read on the right axis is the paper's own summary figures. When a paper states a
frequency, arithmetic against it is free and it catches a wrong column immediately. Our own arithmetic was
self-consistent on the wrong column and would never have caught it alone.

## 2026-12-02 — a control test that could not fail

Testing whether archive.org search-inside is blocked by a lending restriction, the first control
items were picked with `NOT collection:(inlibrary)`, and the filter did not do what it looked like
it did: both controls came back `access-restricted-item: true`. Both returned 403, and those two
403s were briefly read as evidence. They were evidence of nothing, because the control shared the
property it was supposed to differ in.

**Changed:** before reading a control's result, check the control's own status field. A control is
only a control once the difference it is meant to carry has been confirmed on the control itself.
The re-run used a gutenberg item with no `access-restricted-item` and returned 200 with JSON, which
is what made the 403 on the restricted volumes mean something.

## 7. A script that did not run, and the number quoted from it anyway (2026-12-02)

`scripts/ascertainment_test.py` had two module-level strings before its `from __future__ import annotations`,
which Python rejects. The file had been syntactically load-bearing for weeks without ever executing, and the
eta-squared figures it produces (0.583 for sampling frame against 0.462 for country) were quoted in the proposal
and in conversation from an earlier run over 39 rows.

The script was repaired by deleting the stray first docstring. It then printed, on the current 35 rows:

    sampling_frame   eta2 = 0.551   p = 0.0008
    country          eta2 = 0.415   p = 0.0078

and on the thalassaemia rows alone, `country` at 0.729 against `frame` at 0.718, which is the opposite of the
claim the proposal makes.

**The rule this restores:** a number that cannot be reproduced by running something is a memory, not a
measurement, and a script nobody has executed in a while is a file, not a tool. `python -m py_compile` catches
this class in one second and had not been run on this directory.

## 2026-12-02 — a work queue that counted itself as data

The reading queue for the dissertation class was written to `data/thesis_candidates.csv`, and
`register_eras.py` walks every csv in `data/` and counts rows by era. It took the queue at face value:
1800-1924 went from 0 to 3, 1950-1969 from 158 to 189, 1970-1989 from 38 to 146, 1990-1999 from 4 to 8.
None of those rows are extracted data. One of them is a 1960 dissertation about seawater therapy.

**Changed:** a queue is not data. Candidate lists, harvest output and triage files go in `queues/`, and
only files that carry extracted rows with a `row_id` and a source belong in `data/`. `register_eras.py`
was right; the file was in the wrong place. Register recomputed after the move: 1970-1989 stands at 71
rows, which is the 38 plus the 21 Tzschoppe rows and the 12 Liberia rows.

## 2026-12-02 — a sideways table read as if it were upright

Mustakallio 1937 prints Tabelle XXXV rotated ninety degrees on the page. The first read was taken
from the page as rendered, and it produced an impossible table: A2 larger than the A total, a row of
counts that did not sum to its own total, and percentages that belonged to a different column than the
one they were read under. Every number in that first read looked like a number.

**Changed:** a table that is printed sideways is rotated before it is read, and the render is checked
against the row totals before any cell is recorded. Here the eight group columns sum to the row total
in all four rows, which is what proved the column order, because the printed header alone does not
distinguish A not subdivided from A2. A serological cross-check settled it: the A2 share of subtyped A
came out between 18 and 26 per cent, which is where ABO serology puts it.

The general form: a column order is part of the evidence, not part of the presentation. Fix it with
arithmetic against a printed total before reading values down it.

## 2026-12-04 - the geocoder: a name that resolves is not a place

Five different ways a gazetteer match went wrong on the 142 promotable thalassaemia rows, each caught by
reading the output rather than by a count.

1. **Round one resolved 12 of 132 places** because the query was the paper's whole place string
   (`Chaozhou, Guangdong Province, China`) and the answer was required to be in English when the gazetteer
   answered in Chinese. Fixed by trying shorter cores and accepting any script.
2. **A car rental in Carini, a car-repair shop in Dohuk, a substation, a motorway entrance outside
   Thessaloniki and an HP factory standing in for Malaysia** all passed as places. Now a place-type
   whitelist on the gazetteer's `category` and `type` refuses anything that is not a settlement or an
   administrative unit.
3. **An ethnic group resolved to a place.** `Mon` matched a district in Kalasin and `Poe Karen` a village
   in Myanmar. The Thailand-Myanmar study reports by ethnicity (Mon, Shan, Kachin, Sgaw Karen, ...), and
   those are people. All eleven are refused by name from the SMRU file.
4. **A rule meant for lists refused real villages.** `Bha Thong village, Pannanikom district, Sakon
   Nakhon province, northeast Thailand` has three commas, which the list rule read as "several places".
   The rule now fires only on a colon.
5. **Only the first Nominatim hit was looked at**, so Nawalparasi was refused because the top answer was a
   residential building. Now the first acceptable of five hits is taken.

**Changed:** `pilot/genomeos/geocode_promotable.py` and `geocode_promotable_other.py` carry the type gate,
the ethnicity refusal, the narrowed list rule and the five-hit lookup. Every refusal is written to the
audit CSV with its reason, so a count can be checked place by place.

## 2026-12-16 - the count was nine rows short because the parser could not read a middle dot

`scripts/promotable_counts.py` did `float(pct.replace("%", "").strip())`, and the percentage column in
`surveys.csv` writes decimals with a middle dot (`22·22`). The ValueError went into `except: pass`, so
**nine HbS rows disappeared without a sound** and the promotable set was reported as 292 (HbS 33). It is
301 (HbS 42).

**Changed:** the parse replaces the middle dot. `promotable_counts.py` now reports HbS 42 and the total 301.
The other counts were unaffected. A silent `except: pass` around a parser is how a right number becomes a
wrong one; the fix is to let it raise.

**Also corrected:** the 123-row evidence table validated only after `source_record_id` became required.
The 26-row pilot built before that change had stopped passing without saying so. Both builders carry a
unique `source_record_id` now.

## 2026-12-07 - a message that only its writer could read

A group message ended "four highlander frequencies work today". It meant four printed counts from Tibetan
and Andean samples. The next try, "four numbers", was still a category rather than a thing. What landed:
"four frequency estimates from Tibetan and Andean populations".

**Changed:** `identity/MANNU-VOICE.md`, "EVERY LINE HAS TO LAND" and "Name the thing. Never call it a
number". The noun has to carry the meaning; no shorthand invented inside the message; say "the paper
gives", not "the paper prints".

## 2026-12-16 - the variogram's own arithmetic, checked before it was sent

The first pass of `variogram_experiment.py` pointed at the wrong directory and, before that, used a
bounding-box order (south, north, west, east) that was not the one stored. Both were caught by asserting
the numbers against the source before filing #519. The lesson is the small one: a script that runs is not a
script that measured the right thing; print the inputs.
