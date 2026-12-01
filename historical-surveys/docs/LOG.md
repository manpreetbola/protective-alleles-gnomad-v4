# Search log and chronology

Everything that was tried, in order, with the outcome. Written so a later session does not repeat a dead
end.

## 2026-11-30

### The first sweep, six language slices

Six search agents ran in parallel, one per slice: French West Africa, Belgian Congo, Portuguese Africa and
Brazil, the Mediterranean, South and South-East Asia, and the Middle East and North Africa. Each was asked
for pre-1965 papers that print a population, a place, a number examined and a number affected.

- **33 candidate rows** came back across the four productive slices.
- The Mediterranean slice produced the most: 21 rows from 11 papers, with quotes and pages.
- The Middle East and South-East Asia slices returned nothing. With Arabic, Persian, Turkish and
  Indonesian journals the searches need non-Latin scripts and national archives; that work was not done.
  Recorded as a gap, not as a null result.

### The unlock: Internet Archive serial scans

The Mediterranean agent found that the Lancet, the BMJ and the American Journal of Human Genetics are on
Internet Archive as `sim_` serial scans with OCR text. Verified independently afterwards:

- Full-text search for `sickle-cell trait and blood-groups in Greece` returns the Lancet 1953 volume
  index record.
- Full-text search for `Alithinou` returns 22 hits across all of Internet Archive, one of them the exact
  AJHG issue: `sim_american-journal-of-human-genetics_1951-03_3_1`.
- The OCR of that issue contains the Limassol table verbatim: "Grand Total 532 95 437 18", which is 532
  examined, 95 trait carriers, 18 percent. That row is confirmed at the source.

### Verification by page image

Two papers were read page by page on rendered images because their scans carry no text at all:

- **Sukumaran, Sanghvi and Vyas 1956**, *Current Science* 25(9):290-291, Table I. Nine rows, Gujarat
  tribes at 15·53 to 22·22 percent and four caste groups at zero. The paper states that 78 of the 94
  sickling samples were confirmed by paper electrophoresis as haemoglobin AS.
- **van den Berghe and Janssen 1950**, *Annales de la Société Belge de Médecine Tropicale* 30:1553-1566,
  page 1563. Bahutu of Astrida, 1,000 examined, 25 cases, 2.5 percent, split 415 men with 7 and 585 women
  with 18.

The same 1950 page prints a compilation of earlier surveys, which is a queue of primary sources:
Sarmento 1944 in Angola at 8.3 percent, Teixeira 1944 at 27.95 percent, Findlay 1948 at 12.1 percent,
Beet 1947 in Northern Rhodesia at 11.9 and 12.9 percent, Evans 1945 on Gambian soldiers at 28.3 percent,
and Parent on Katanga mine workers at 7 percent.

### The overlap check, which changed the plan

The atlas's survey layer is the Malaria Atlas Project `HbS_Data` layer: 1,287 rows, 110 countries, columns
`latitude, longitude, country, sample_size, hbaa, hbas, hbss, malaria_hypothesis, population_estimates,
area_type, source, citation`. No year column.

Every row was matched against it on sample size and citation:

- **10 rows are already there**: Sukumaran's seven Gujarat rows, van den Berghe's Astrida, Deliyannis's
  Sykia, and one Lake Copais row under another citation.
- **11 rows have the author in the layer with a different n**, which needs a look row by row.
- **12 rows are absent**, and eleven of those are thalassaemia, a phenotype the atlas has no entity for.

So the contribution is not more HbS rows. It is a thalassaemia-trait phenotype layer.

## Dead ends worth recording

| route | outcome |
|---|---|
| PMC HTML for 1949-1955 articles | page shell only, about 3,000 characters |
| Europe PMC full text for older PMC ids | HTTP 500 |
| Persée article HTML | viewer shell only |
| Europe PMC burst queries | 500/502/503 after a dozen calls |
| Guessed keys under `storage.googleapis.com/genomeos-atlas-data` | 404; bucket listing forbidden |
| Albania, 1925-1965 | zero records in any index searched |
| Sardinia, Carcassi, Ceppellini and Pitzus 1957 | not digitised anywhere reachable |
