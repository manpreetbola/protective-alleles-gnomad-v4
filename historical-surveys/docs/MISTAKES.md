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
