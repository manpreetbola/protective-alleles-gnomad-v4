# LCT rs4988235 observations v3 changelog (2026-09-06)

v2 = commits fe5a7b0/8a033b3. v3 corrects 10 rows to the ORIGINAL
paper's genotype counts (Enattah 2007 Am J Hum Genet 81:615, PMC1950831,
Table 2: N + CC/CT/TT genotype counts for rs4988235, their SNP4 C/T-13910).
T-13910 copies = CT + 2*TT; AN = 2*N with CC+CT+TT=N verified per row.

| population | country | v2 an/ac | v3 an/ac | v3 freq | genotype CC/CT/TT | N |
|---|---|---|---|---|---|---|
| Moroccan | Morocco | 180/32 | 180/31 | 0.172222 | CC=62 CT=25 TT=3 | 90 |
| Baluch | Pakistan | 38/13 | 38/12 | 0.315789 | CC=10 CT=6 TT=3 | 19 |
| Hazara | Pakistan | 25/1 | 28/1 | 0.035714 | CC=13 CT=1 TT=0 | 14 |
| Daghestans mixed | Russia | 46/6 | 46/5 | 0.108696 | CC=19 CT=3 TT=1 | 23 |
| Nog | Russia | 40/3 | 40/5 | 0.125000 | CC=15 CT=5 TT=0 | 20 |
| Finns, eastern | Finns | 154/85 | 154/83 | 0.538961 | CC=18 CT=35 TT=24 | 77 |
| Finns, western | Finns | 308/191 | 308/190 | 0.616883 | CC=25 CT=68 TT=61 | 154 |
| South Italians | Italy | 200/10 | 200/11 | 0.055000 | CC=89 CT=11 TT=0 | 100 |
| Iranians | Iran | 40/4 | 42/4 | 0.095238 | CC=17 CT=4 TT=0 | 21 |

Citation-text fix: Moroccan (Morocco) row referenced the Enattah 2008 paper;
data (N=90) and PMID are Enattah 2007. Reference realigned.

Count inventory after v3: exact-derived 282 / frequency-reconstructed 110 / small-n 33.

Notes:
- Hazara and Iranians: v1/v2 'no-calls' corrections were unsupported;
  the original genotype rows are complete, so denominators are 2N.
- Ob-Ugric NOT auto-corrected: v2 uses Enattah Table 1 panel (N=20, AN=40);
  Table 2 panel is N=62 (AN=124). Needs human adjudication.
- French (France) NOT auto-corrected: Enattah Table 2 row is internally
  inconsistent (N=17 but CC+CT+TT=16; genotype counts imply T=11/34 while
  the printed C/T frequencies imply T=13/34). Needs human adjudication.
- Rows derived from other papers (Ranciaro, Macholdt, Breton, etc.) are not
  yet checked against their originals; that is corpus-ledger work.
- All 9 corrections verified against PMC1950831 Table 2 on 2026-09-06.
