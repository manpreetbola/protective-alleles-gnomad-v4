# LCT rs4988235 observations v2 changelog (2026-09-06)

v1 = commit 7c2b1cc (audited by bschilder/genomeOS, docs/audits/lct-rs4988235-pilot.json). v2 = this commit. Changes are row-level, explicit, and reproducible via scripts/make_lct_v2_corrections.py.

## 1. Kalash (Pakistan) longitude non-breaking space
- lon cell started with a non-breaking space (\xa0 before 71.68). Fixed to `71.68`.

## 2. Continent label typo
- `AustalAsia` -> `AustralAsia` for Papuan / Papua New Guinea (only occurrence of the typo).

## 3. Duplicated Iranians cohort removed
- Two rows carried identical counts (4/40, table N=42 with no-calls) for Iran / Iranians,
  one citing Enattah et al. (2007) PMID 17701907 and one Enattah et al. (2008)
  PMID 18179885 (the source table lists both). Treated as the same recruited cohort
  re-reported; kept the earlier publication (PMID 17701907) as the canonical record and
  moved the PMID 18179885 row to data/lct_rs4988235_excluded.csv with the reason below.

## 4. Citation text realigned to the source table (7 rows)

| population | country | an | ac | pmid | v1 original_ref | v2 original_ref |
|---|---|---|---|---|---|---|
| Greeks | Greece | 200 | 18 | 19107920 | (see v1) | Anagnostou et al. (2009) Am J Hum Biol. 21, 217 |
| Erzya | Russia | 60 | 16 | 17701907 | (see v1) | Enattah et al. (2007) Am J Hum Genet. 81, 615 |
| Moksha | Russia | 60 | 17 | 17701907 | (see v1) | Enattah et al. (2007) Am J Hum Genet. 81, 615 |
| Spanish | Spain | 1718 | 663 | 20951014 | (see v1) | Agueda et al. (2010) Caclif Tissue Int. 87, 14 |
| Swedes | Sweden | 784 | 578 | 17327935 | (see v1) | Almon et al. (2007) Scand J Gastroenterol. 42, 165 |
| Urban Arabs | Israel | 162 | 0 | 17120047 | (see v1) | Ingram et al. (2007) Hum Genet. 120, 779 |

v1 stored `present paper` / `present paper, Mulcare (2006) PhD thesis, UCL` on these
rows while the PMID column kept the true source; the citation text now matches the
PMID. PMID-to-paper identity remains to be re-verified against PubMed during the
curation pass for rows whose source-table citation was ambiguous.

