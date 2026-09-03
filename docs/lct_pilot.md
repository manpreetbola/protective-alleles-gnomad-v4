# LCT/MCM6 rs4988235 — Literature-Derived Georeferenced Observations (Pilot)

Status: PILOT DATASET, built 2026-09-03. Data analyst lane, not clinical genetics. Corrections welcome.

## What this is
Curated allele-frequency observations for the lactase persistence variant rs4988235 (-13910 C>T, LCT/MCM6), compiled from the published literature. Every row: population, place, coordinates, chromosome count (an), allele count (ac), frequency, and the source paper. Built to the shape of the genomeOS observations philosophy: counts not just frequencies, provenance on every row, no silent guessing.

## Files
- lct_rs4988235_observations.csv — 426 population observations across 88 countries, ~27,000 people
- lct_rs4988235_excluded.csv — 8 populations typed for other lactase alleles, excluded from this variant

## Source and provenance model
- Primary compilation: Liebert et al. 2017, Hum Genet 136:1445-1453, PMID 29063188 (open access), Supplementary Table 3, a world-wide compilation of lactase persistence allele frequencies with per-population coordinates and original-source references.
- Each row also carries the ORIGINAL paper reference (original_ref) and its PubMed ID (pmid). Rows marked source_type=present_paper come from Liebert's own genotyping (source = the compilation paper itself). source_type=thesis rows cite Mulcare 2006, a UCL PhD thesis (citable document, not in PubMed).
- Raw source files are NOT redistributed. This table contains only facts with citations, which is standard scientific practice.

## Columns
population, country, continent, lat, lon, an (chromosomes tested), ac (allele count), af_reported (frequency as published), source_type, pmid, original_ref, status_notes.

## Verification performed (2026-09-03)
1. Internal consistency of the source compilation: 434/434 rows pass the sum-of-alleles check and the phenotype check (1-(1-f)^2). Zero arithmetic mismatches.
2. Exact-ratio audit: frequencies that are exact fractions revealed genotyping no-calls. 8 rows corrected (e.g. Sami Sweden 17/58 not 18/60; Georgians 8/106; Swedes 56/72). Logged in the row notes.
3. Original-paper verification: 10 rows verified against Bersaglieri et al. 2004 (PMID 15114531), exact match on all 10 (e.g. Mozabite 60 chromosomes, 21.7%).
4. Independent panel cross-check vs gnomAD v4: Finland literature aggregate 0.5625 vs gnomAD Finnish 0.5775 (within 1.5 points). Worldwide frequency spectrum ordering matches known biology (NW Europe high, East Asia near zero, sub-Saharan Africa near zero).
5. PMID mapping: 426/426 rows trace to a resolved source (published paper PMID or documented thesis).

## Honest flags in status_notes
- approx_count: the original paper printed a rounded frequency; exact count needs the original table. ac = round(an x f), uncertainty +/-1.
- small_n: fewer than 20 chromosomes tested (weak observation, kept visible).
- Paywalled original papers are marked in the verification log as pending; no number was guessed to fill them.
- Some source papers report the SUM of all lactase alleles; this table tracks rs4988235 only (see verification log for the Hassan 2015 case).

## Relationship to genomeOS
This is the pilot for a publications adapter concept: turning published population-frequency tables into schema-ready observations for an open atlas of human genetic variation. Discussion lives in the genomeOS issue (link added when posted). If the pilot is useful, follow-on genes: HBB rs334 (445 candidate studies, feeds the sickle-cell golden test) and G6PD.
