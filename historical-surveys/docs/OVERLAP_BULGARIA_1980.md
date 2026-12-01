# Tzoneva 1980, Bulgaria: overlap with the atlas

**Source:** Tzoneva M, Bulanov DI, Moutafova E, Lalchev L, Toncheva M, Tzonev M. "Frequency of
glucose-6-phosphate dehydrogenase deficiency in relation to altitude: a malaria hypothesis." *Bulletin of the
World Health Organization* 1980;58(4):659-662. WHO IRIS handle `10665/262019`, PDF `PMC2395929`.

**Rows:** `data/tzoneva_1980_bulgaria.csv`, 12 rows from Tables 1 and 2 on page 660. 9,962 individuals tested
for G6PD deficiency across five Bulgarian areas in three altitude bands, and 1,496 of them also tested for
the beta-thalassaemia trait.

---

## The atlas holds one Bulgarian row, and it is a different paper

`data/raw/map_g6pd_surveys.csv` carries **one** row for Bulgaria: id 62, coordinates 42.708 / 23.331 near
Sofia, 1,793 males with 49 deficient, citing `Tsoneva, M., N. Proinova, et al. (1974)`.

**No atlas row cites the 1980 paper.** The sample-size and count signature of every one of the 12 rows here is
absent from the layer. So the extraction is new data for a phenotype the atlas already supports, which is a
cleaner contribution than the Sardinian G6PD half, where the atlas had already taken the same paper.

The two papers are almost certainly the same research programme: Tsoneva 1974 and Tzoneva 1980 share a first
author, a country and a subject. Whether the 1974 row is a subset of the 1980 sample cannot be settled from
the atlas row alone, because the citation gives no altitude band. **That is the one check left before this
goes anywhere: read the 1974 paper's abstract and see whether its 1,793 males are inside the 9,962.** If they
are, the atlas row and Table 1 overlap and adding Table 1 would double count Bulgaria.

## What the arithmetic shows

Every printed percentage recomputes from its own counts. The three bands sum to 9,962 tested and 344
deficient, exactly the printed totals. Table 2's double carriers sum to 6 of 1,496, and the printed share of
G6PD-deficient people who also carry the trait is 2.63, 33.33 and 0 per cent by band, which is 1/38, 5/15 and
0/1.

## What this paper does not give

A beta-thalassaemia carrier frequency. The 6 in Table 2 are double carriers, and the total number of
thalassaemia carriers in the sample is never printed. Anyone reading 6 out of 1,496 as a carrier frequency
would be wrong by whatever the single-trait count is, and the paper does not say.

## The one interesting number

G6PD deficiency is 3.57 per cent below 200 m and 1.08 per cent above 1,000 m, in a country where malaria was
once endemic in the lowlands. The double-carrier rate is 33.33 per cent of G6PD-deficient people in the middle
band against 2.63 per cent in the lowland band, which the authors explain with favism and fava beans grown
only below 1,000 m. That is an interpretation, labelled as theirs.
