# Issue #515 audited against genomeOS's own rules

Written 2026-12-05, after reading `AGENTS.md`, `CONTRIBUTING.md`,
`docs/literature-evidence-curation.md`, issues #180, #116, #47, #515 and PR #498 on
`genomeOS/genomeOS`. Every number here is printed by `scripts/promotable_counts.py`.

## Verdict

#515 follows the filing rules and should not be withdrawn. It asks a question the
repository already answers, and its only worked example is written in the contract that
gets refused. Both are fixable in a comment.

## Compliance with AGENTS.md and CONTRIBUTING.md

| Requirement | State |
|---|---|
| Issue first, no unrequested feature PR | met: no PR attached |
| Four required statements: objective, measurable output, component, assumptions and refusal conditions | met |
| Refusal is a valid output | met: three refusal conditions stated |
| State which design sections are implemented | partly: §7.1 and §8 named |
| Apply the four label families, or say you cannot | met: says it cannot |
| Read #3 before touching data ingestion | **not met**: #3 never cited |
| Every literature row has exactly 19 field-evidence decisions | **not met**: never mentioned, and the pilot is not in that shape |
| Geography only from an exact P0 alias | met, and stated correctly |
| No defaulted coordinate, radius, sampling design or date | met |
| Data goes to the data store, not git | consistent, nothing claimed otherwise |

## The ruling #515 asks for already exists

`docs/literature-evidence-curation.md` fixes `count_basis` to exactly `reported`,
`genotype_derived` or `frequency_reconstructed`, and the promotion column says
`frequency_reconstructed` is refused. Promotion also requires `ac_lower == ac_upper`. The
only allowlisted count derivation is `counts_from_explicit_integer_fraction`, which a
printed percentage is not.

So `round(rate/100 * n)` cannot promote. That is decided, not open. What is still open,
and narrower, is whether such rows may stage as non-promotable evidence.

The Saudi pilot prints no carrier count in any of its 26 rows, so every one of them is
`frequency_reconstructed`. **The pilot demonstrates zero promotable rows.**

## What is actually promotable

A row can promote without any derivation only when the source prints both a denominator
and a count whose percentage recomputes from them.

| bucket | rows | denominator | printed count | **promotable** | rate only |
|---|---:|---:|---:|---:|---:|
| thalassaemia | 321 | 270 | 172 | **142** | 98 |
| G6PD deficiency | 202 | 191 | 135 | **88** | 56 |
| no phenotype column | 110 | 16 | 0 | 0 | 16 |
| HbS and sickle-cell | 102 | 91 | 50 | **33** | 41 |
| HbE | 81 | 74 | 39 | **13** | 35 |
| HbD | 32 | 32 | 9 | **9** | 23 |
| HbCS | 22 | 22 | 11 | 0 | 11 |
| HPFH | 7 | 7 | 7 | **7** | 0 |
| mixed or none detected | 2 | 1 | 0 | 0 | 1 |
| **total** | **879** | **704** | **423** | **292** | **281** |

Two numbers matter for genomeOS:

- **292 rows can promote with no derivation ruling at all**, across every phenotype.
- **121 of those map to an artifact that already exists**: HbS 33 and G6PD 88. That is the
  part that needs no new entity and no new decision, and it is smaller than the 282 the
  issue says, because 282 counted denominators and never checked for a printed count.

The 281 rate-only rows are not wasted. They are staging evidence, and the question of
whether they may stage belongs on the issue, not in a data row.

## The three issues #515 should cite

**#116** is the strongest anchor and is absent. It admitted `phenotype:[a-z0-9-]+` to
`VARIANT_ID_PATTERN` so `phenotype:g6pd-deficiency` could exist, called that a patch rather
than a decision, and asked: *"Is this the only case? Thalassaemia and many pharmacogenes
have the same shape. If so, the composite is a category the design should name rather than
a G6PD exception."* #515 answers a live open question in the maintainer's own tracker.

**#47** is golden test 3 itself: assigned to `dwgoblue`, `priority:high`, three comments
from this account, and **PR #498** carrying the CFTR truth rows, open since 2026-10-25 with
no review. That is the house pattern for this exact contribution.

**PR #498** also settles a design point for #515: it files truth rows as
`automated_proposal` / `pending` under the literature-evidence contract, adds a loader with
closed vocabularies and 14 tests, and asks for a ruling on a missing `sampling_design`
value rather than assuming one. #515 should be shaped the same way.

## The contradiction to answer, not avoid

#180's matrix lists β-thalassaemia under **"Does not currently qualify"**, on the grounds
that it is mapped by country or patient proportions and comprises hundreds of causal
alleles. #515 leans on golden test 3 requiring β-thalassaemia and never mentions this.

The answer is a distinction, and it is defensible: #180's eligibility standard governs
whether a source can support a **fitted surface**. #515's ask is whether screening
programmes supply **validation truth** for a carrier-frequency parity test. Different bar.
The "hundreds of alleles" objection also does not apply to a screening phenotype measured
by HbA2 and HPLC, which is a coherent class by construction.

## What is left in the ledger that genomeOS does not cover

The dissertation source class is not in the issue and belongs on **#3**, the ingestion and
source-terms ledger. The literature contract already admits `thesis:<repository>:<id>` as a
`citation_id`, and its own worked example cites this repository as
`repo:github.com/manpreetbola/protective-alleles-gnomad-v4@<sha>:data/...`. Tzschoppe 1975,
Mustakallio 1937 and Bienzle 1985 are ready-made thesis citations.

HLA, ABO and the Liberia reciprocity finding stay out. HLA is not a disease allele for
#180's audit and P6-P12 are out of scope for v1.

## Where each part of the research belongs

Not everything belongs in #515, and one thing belongs somewhere it has not been sent.

| research | home in genomeOS | state |
|---|---|---|
| β-thalassaemia, 321 rows, 142 promotable | #515, then #180 and #47 | filed 2026-12-05, awaiting triage |
| G6PD, 202 rows, 88 promotable | **#150** "G6PD literature ingestion with X-linked denominator parity", `priority:high`, no comments | **not sent anywhere yet** |
| HbS, 102 rows, 33 promotable | no issue needed: the HbS layer exists (#26 closed completed) | fine as it stands |
| HLA, Tzschoppe 1975 plus 64 theses | nothing in v1 | out of scope |
| ABO and blood groups, Mustakallio 1937 plus 107 theses | nothing in v1 | out of scope |
| Liberia reciprocity, p<0.05 | not data; it is a science claim | stays in this repository |
| the dissertation source class | #3, the ingestion and source-terms ledger | not sent |

**#150 is the biggest miss.** It exists, it is labelled `priority:high`, it has no comments,
and its body already states the rule that decides our rows: *"A percent/decimal frequency is
not an exact allele count even when multiplication happens to yield an integer."* The 88
promotable G6PD rows are exactly what it asks for, and they map to an artifact
(`phenotype:g6pd-deficiency`) that already exists.

**HLA and blood groups are correctly absent from genomeOS.** Neither is a disease-associated
allele for #180's audit, neither has an artifact in the catalogue, and `AGENTS.md` puts P6-P12
out of scope for v1. They serve target 1 of this campaign, the open substitute for the
restricted Mourant compilation, and they stay here.

## No new issue

Everything belongs in #515, #47 and #3. A new issue would be noise and would break the rule
that an issue with no home is a signal.

## When the PR

Not now, and not until #515 is triaged. The sequence:

1. Post the correction comment on #515 (`pilot/genomeos/ISSUE_515_COMMENT.md`). Public
   action, Mannu's go required.
2. Point #47 at the β-thalassaemia screening truth, since that is where the consumer sits.
3. Comment on #3 with the dissertation source class and the thesis citation form.
4. Wait for triage of #515.
5. Then the first PR carries **literature-evidence rows in the 37-column shape with the 19
   field-evidence decisions**, modelled on #498, starting with the rows that already have a
   printed count. Not the 16-column carrier CSV.

PR #498 is the precedent and it is still unreviewed. Until it clears, a second data PR of
the same kind risks the same queue, which is why the comment comes before any branch.
