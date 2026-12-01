# Plan

## Where this stands

33 rows, 14 papers, verified to the page image or the issue OCR. The overlap check against the atlas's
HbS layer is done: 10 rows are already in it, 12 are absent, 11 have the author present with a different
sample size. Eleven of the absent rows are thalassaemia trait, a phenotype the atlas has no entity for.

## Next, in order

1. **Verify the 18 lead rows.** `data/leads.csv` holds the Congolese, francophone and Portuguese rows that
   were reported by search agents but never read on a page image. About four minutes each: open the PDF,
   render the cited page, read the table, check the arithmetic, record the route.
2. **Settle the phenotype boundary per row.** Trait, disease, or microcytaemia. Banton's Alithinou row of
   31 includes three disease cases and cannot enter a trait layer unchanged. Silvestroni's microcytaemia
   is the trait.
3. **Resolve the 11 author-in-layer rows.** For each, decide whether the layer holds the same survey with
   a different sample size or a different survey by the same author. Either answer is worth recording.
4. **The two empty slices.** The Middle East and South-East Asia need non-Latin scripts, national library
   catalogues and possibly print-only journals. If they stay empty, they are recorded as gaps with the
   searches that were run.
5. **Coordinates and radii.** Assign a place and a radius to every row, following the atlas's registry
   conventions: a place small enough to map, a radius that states what the sample covers.
6. **Then the proposal to the community.** A phenotype entity `phenotype:thalassaemia-trait` keyed the way
   `phenotype:g6pd-deficiency` is, an adapter shaped like the AFND and MAP adapters, and the first data.
   Not before steps 1 to 5 are done.

## The argument to make, in one paragraph

The atlas maps where a variant is common and states how uncertain each estimate is. The literature that
first measured thalassaemia did exactly that, place by place, between 1925 and 1965, and recorded the
sampling frames that make the numbers interpretable. That literature has no text layer, so no compilation
carries it. The atlas has a phenotype entity already, so the shape exists. The data here is the first
piece of it, with the ascertainment evidence that any user of it will need.

## What is deliberately not in scope

- Pooling trait and disease into one number.
- Putting these rows into `measured.allele_observations` without a phenotype field.
- Claiming any of it is new until the overlap check for that row is done. Ten rows have already been
  shown to be in the atlas.
