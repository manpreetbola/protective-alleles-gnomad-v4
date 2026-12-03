# The 2010-2020 band: reachability map

**Produced 2026-12-02** by a five-lane sweep: national programmes, open-access journal literature, registries and
surveillance, open-data releases, and sub-national surveys. Same evidence rules as the previous band. Nothing
extracted; this decides what is extracted.

**Spot-checked by hand, four URLs:** the Iran 2013 province PDF (HTTP 200, 376,742 bytes), the Saudi 2017
regional screening paper (200, 174,611), the India six-city study (200, 203,669), and the Nepal G6PD full text,
**which returned HTTP 500 on re-check** even though the lane reported it open. That is the known Europe PMC
failure on some ids; the PMC HTML copy is the route. Every other lane claim below is theirs, not mine.

---

## The work list, in the order the band should be extracted

| # | source | what it gives | access |
|---|---|---|---|
| 1 | **Iran, national and provincial programme evaluation 2001-2006**, *Hemoglobin* 2013 | the **30-province** carrier and birth table the 2000-2010 band could not reach, because the BMJ supplement was never archived | PDF on a Tehran medical university host, 200 |
| 2 | **Saudi premarital screening 2011-2015**, *J Epidemiol Glob Health* 2017, `PMC7386442` | beta-thalassaemia trait and sickle rates by **13 administrative regions** with screened denominators | PMC HTML and PDF |
| 3 | **Cyprus carrier registry 1995-2015**, *Sci Rep* 2016, `PMC4873807` | carriers per **district**: Nicosia, Limassol, Larnaca/Famagusta, Paphos | PMC |
| 4 | **Malaysian Thalassaemia Registry, Annual Report 2019** | patients by state, 2015-2019, with state populations; Sabah and Sarawak by district | Internet Archive copy; the ministry host returns 403 behind Akamai |
| 5 | **India, ICMR six-city survey**, `PMC3537975` | 56,780 students and pregnant women across Mumbai, Vadodara, Bangalore, Kolkata, Dibrugarh, Ludhiana, with caste and ethnic breakdowns | PMC |
| 6 | **Guangdong 21-city baseline 2012**, `PMC4161880` | 28,479 pregnant women and husbands, tested and carrier counts per city, alpha/beta split | PMC |
| 7 | **Nepal G6PD by district**, *Malar J* 2020, `PMC7425560` | deficient and normal counts for **12 districts**, plus an ethnic split | PMC HTML; the full-text XML 500s |
| 8 | **Ethiopia G6PD by woreda**, *Malar J* 2018, `PMC6071387` | phenotypic deficiency as n/N per **woreda** and sex, plus SNP columns | Europe PMC XML |
| 9 | **Lao PDR G6PD Viangchan by village**, *Malar J* 2019, `PMC6416863` | each village with male and female totals and allele frequencies, 7 districts, 15 villages | Europe PMC XML |
| 10 | **Thailand-Myanmar border screening 2012-2016**, `PMC5686509` | 13,520 pregnant women, G6PD and haemoglobinopathy traits by **ethnicity** across three clinics | PMC |

## What this band has that the last one did not

The 2000-2010 band was mostly paywalled programme evaluations and compilations, and it yielded 184 rows from six
papers at real cost. This band is mostly open access, and it carries **sub-national tables**: Iranian provinces,
Saudi regions, Cypriot districts, Malaysian states, Indian cities, Chinese cities, Nepali districts, Ethiopian
woredas, Lao villages. That is the resolution the atlas needs and the previous band could not supply.

**And the Iran gap closes.** The 2000-2010 map recorded the Iranian province table as unreachable: the BMJ
supplement was never archived and the 2013 *Hemoglobin* paper was paywalled. It is not paywalled at the Tehran
university host. That table is the first thing to extract in this band.

## Routes a later session should not rediscover

| route | what works |
|---|---|
| Europe PMC full-text XML | works for most open papers but returns **HTTP 500** on a subset, including `PMC7425560`; the PMC HTML page then works |
| Europe PMC rapid queries | 503 rate limits after a few; space calls by a few seconds |
| europepmc.org article HTML | 403 from this environment; use the REST endpoint or the PMC page |
| Nature, Karger, SAGE, Taylor & Francis | login or Cloudflare wall to scripted fetches; the PMC copy is the way in |
| Malaysian Ministry of Health | 403 behind Akamai; the Internet Archive copy opens |
| `applications.emro.who.int` | answers 406 to a browser-style fetch; download directly |

## Search strings that worked, for reuse

All with `OPEN_ACCESS:y` and a 2010-2020 date range: `(G6PD OR "glucose-6-phosphate dehydrogenase") AND
deficiency AND prevalence AND district` returned 343 hits and is where the per-place tables live;
`G6PD deficiency AND (prevalence OR frequency) AND (woreda OR district OR region) AND (Ethiopia OR Sudan OR
Mozambique OR Zambia OR Gambia)` returned 291 and is the African route. Adding woreda and region synonyms is what
surfaced them. **Central Asia is dry on this route**: a five-country thalassaemia query returned 142 hits, none a
district table, so it needs registry or print sources instead.

## Dead ends recorded

Saudi MOH Statistical Yearbook 2018 has no haemoglobinopathy tables. WHO SEARO SEA-CAH-23 names programmes and
carries no carrier tables. The TIF Global Review is 2021, outside the band. Turkey's 500-page haemoglobinopathy
volume is congress proceedings. gnomAD and HbVar carry no place counts at all. FINDbase's site is JavaScript-only
and its about page 404s.
