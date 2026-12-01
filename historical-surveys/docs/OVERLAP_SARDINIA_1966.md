# Siniscalco 1966, Sardinia: what the atlas already holds

**Source:** M. Siniscalco, L. Bernini, G. Filippi, B. Latte, P. Meera Khan, S. Piomelli and M. Rattazzi,
"Population genetics of haemoglobin variants, thalassaemia and glucose-6-phosphate dehydrogenase deficiency,
with particular reference to the malaria hypothesis", *Bulletin of the World Health Organization*
1966;34(3):379-393. WHO IRIS handle `10665/262935`, PDF `PMC2475975`.

**Rows:** `data/siniscalco_1966_sardinia.csv`, 97 rows from Table 1 on page 383. 52 G6PD deficiency rows and
45 beta-thalassaemia trait rows across 52 Sardinian villages.

**The atlas layer checked:** `data/raw/map_g6pd_surveys.csv` in the genomeOS repo, 1,749 rows. It carries
`number_males` and `number_males_deficient`, so it holds counts where the 1966 table prints percentages.

---

## 1. The phenotype column is right

Table 1 has two traits side by side, Gd(-) and TH(+). The audit re-reads the PDF and checks every row against
the column its `row_id` claims.

**97 rows checked, 0 mismatched.** Every G6PD row carries the Gd(-) count and percentage, every thalassaemia
row carries the TH(+) pair, and no row is labelled with the other column.

## 2. Percentage against count, and the rounding the paper uses

Table 1 prints a denominator and a percentage and never a count of deficient people. The atlas has counts, so
the printed percentage can be checked against them: `round(pct x n / 100)` should equal the atlas's own
`number_males_deficient`.

**43 of the 52 G6PD rows land in an (n, implied count) bucket that the atlas holds.** The largest gap between
a printed percentage and the ratio its count implies is **0.33 points**, at Ottana: the table prints 8.0%,
and 6 deficient of 72 males is 8.33%. The paper rounds coarsely on some rows, to the nearest half or whole
point, and the implied count still lands on the atlas count.

**The practical rule this produces:** compare implied counts, never printed percentages. A 0.3-point
difference between two sources can be the paper's rounding and nothing else.

## 3. What is already in the atlas

**Every atlas row that cites Siniscalco 1966 is accounted for by Table 1: 43 rows, 0 left over.** There is no
atlas row from this paper that the extraction missed.

**9 of the 52 G6PD rows are not in the atlas.** Seven have no (n, implied count) bucket at all:

| village | n | printed | altitude |
|---|---:|---:|---:|
| Tortoli | 50 | 16.0% | 15 m |
| Gergei | 92 | 18.5% | 374 m |
| Monastir | 94 | 23.4% | 83 m |
| Marrubiu | 98 | 32.6% | 7 m |
| Lanusei | 100 | 4.0% | 595 m |
| Tonara | 148 | 4.0% | 935 m |
| Desulo | 313 | 3.0% | 891 m |

Two more, Sedilo (n 100, 22.0%) and Siliqua (n 100, 26.0%), fall in buckets the atlas already fills twice, so
the atlas cannot separate them from the villages it already holds at the same n and count. **Settling those
two needs coordinates, and the atlas has them; the villages need geocoding before either can be claimed.**

## 4. The verdict on each half

**The G6PD half is mostly a re-derivation.** The atlas was built from this paper; 43 of 52 villages are in it,
with counts this extraction does not have. Presenting those as new data would be re-deriving the atlas, which
`OVERLAP_CHECK.md` already names as the failure to avoid.

**The thalassaemia half is not in any atlas layer and cannot be.** There is no thalassaemia entity, so the 45
rows are new to the atlas by construction. They are frequency-only rows: the table prints percentages and
denominators and no counts, which is a weaker evidence state than a counted row and must stay labelled that
way.

**Scale worth noting:** 45 villages at one paper. The atlas's G6PD layer took 43 rows from this same paper. A
thalassaemia layer built the same way has a large pre-digital literature waiting for it, and this paper is the
proof that the extraction works at village resolution.
