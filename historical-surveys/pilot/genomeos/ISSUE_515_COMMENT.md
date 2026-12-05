POSTED to genomeOS/genomeOS issue #515 on 2026-12-04: https://github.com/genomeOS/genomeOS/issues/515#issuecomment-7430587634

This file is the text that was posted. Nothing here is pending.

---

Three corrections, all from reading your own documents after filing, and one of them
removes the question I opened with.

## 1. The derived-count question was already answered

`docs/literature-evidence-curation.md` fixes `count_basis` to `reported`,
`genotype_derived` or `frequency_reconstructed`, and the promotion column says
`frequency_reconstructed` is refused. Promotion also requires `ac_lower == ac_upper`, and
the only allowlisted count derivation is `counts_from_explicit_integer_fraction`, which a
printed percentage is not.

So `round(rate/100 * n)` cannot promote. I should have read that before asking. The pilot's
26 rows are all `frequency_reconstructed`, which means the pilot demonstrates the shape and
zero promotable rows.

The narrower question that survives is whether rate-only rows may stage as non-promotable
evidence. That is a staging decision, not a promotion one.

## 2. The real number is 292, and 121 of those need nothing from you

A row promotes with no derivation only when the source prints both a denominator and a
count whose percentage recomputes from them. Counting that, not just denominators:

| bucket | rows | denominator | printed count | promotable | rate only |
|---|---:|---:|---:|---:|---:|
| thalassaemia | 321 | 270 | 172 | **142** | 98 |
| G6PD deficiency | 202 | 191 | 135 | **88** | 56 |
| HbS and sickle-cell | 102 | 91 | 50 | **33** | 41 |
| HbE, HbD, HbCS, HPFH | 142 | 135 | 66 | **29** | 69 |
| HLA and ABO rows, no phenotype column | 110 | 16 | 0 | 0 | 16 |
| mixed or none detected | 2 | 1 | 0 | 0 | 1 |
| total | 879 | 704 | 423 | **292** | 281 |

Reproduce with `python scripts/promotable_counts.py` in the ledger repo.

So the 282 figure in the body was denominators plus an existing artifact, without checking
that a count is printed. **121 rows can promote today under artifacts that already exist**
(HbS 33, G6PD 88). **142 thalassaemia rows can promote as soon as the entity exists.** That
is a stronger position than the one I filed, and it does not depend on any ruling about
derived counts.

## 3. Two issues I should have cited, and one contradiction I should have answered

**#116** admitted `phenotype:[a-z0-9-]+` so `phenotype:g6pd-deficiency` could exist, and
called it a patch rather than a decision. It then asked whether thalassaemia has the same
shape and whether the composite should be a named category instead of a G6PD exception.
This issue is an answer to that question and should say so.

**#47** is golden test 3, and it already has the pattern: PR #498 carries CFTR truth rows as
`automated_proposal` / `pending` under the literature contract, with closed vocabularies,
a loader and 14 tests. If the entity is wanted anywhere, it is wanted there first.

**The contradiction.** #180's matrix lists β-thalassaemia under "Does not currently
qualify". I did not mention that and should have. The distinction I am relying on:
#180's eligibility standard governs whether a source can support a fitted surface. This
issue asks whether screening programmes can supply validation truth for a carrier-frequency
parity test. Different bar, and the "hundreds of causal alleles" objection does not apply to
a screening phenotype measured by HbA2 and HPLC, which is one class by construction.

## What I am asking for now

1. Whether β-thalassaemia belongs in golden test 3 as reference data under #47, rather than
   as a #180 surface candidate. That is the narrower ask and it does not require a surface.
2. The entity key, if it is wanted at all, so `variant_id` can be final.
3. Whether rate-only rows may stage as non-promotable evidence, given that promotion already
   refuses them.

No PR until this is triaged. When it is, the PR will carry literature-evidence rows in the
37-column shape with the 19 field-evidence decisions, modelled on #498, starting with the
142 thalassaemia rows that print a count.
