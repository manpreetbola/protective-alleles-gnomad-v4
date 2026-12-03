# The 2000-2010 band: reachability map

**Produced 2026-12-01** by a seven-lane sweep. Each lane carried the same evidence rules and a different
source category: WHO offices, national programmes, journal literature, federations, theses and grey
literature, databases, and regional surveys. Nothing here was extracted. This is the map that decides what
gets extracted next, which is the campaign's rule: map first, extract second.

**The rules every lane ran under.** A URL counts only if it was actually fetched or came back in search results
with a real title. "Opens" is yes only when a fetch returned content; a 403, a paywall or an empty shell is a
no with the reason named. No number without the sentence it sits in. Primary over compilation.

**What I spot-checked myself, rather than trusting a lane.** Four load-bearing URLs, all confirmed at the byte
size the lane reported: the Oman EMHJ paper (301,354 bytes, HTTP 200), the WHO-TIF 2008 report bitstream
(2,079,193 bytes), the Madan full text (123,405 bytes) and the Iran EMHJ 2005 paper (262,700 bytes). One
content check: Madan's own text prints both 5,682 and 5,684 for the Mumbai denominator, which the lane flagged
and which is real, and its 2.68 and 5.47 per cent figures are in the abstract exactly as reported.

---

## The work list, in the order the band should be extracted

| # | source | what it gives | route |
|---|---|---|---|
| 1 | **Madan et al. 2010**, *Indian J Hum Genet* 16:16-25, `PMC2927789` | beta-thalassaemia trait in 5,682 Mumbai and 5,408 Delhi schoolchildren, 2.68% and 5.47%, with Delhi broken down by school zone, state of origin and caste/religion | open XML: `europepmc/webservices/rest/PMC2927789/fullTextXML` |
| 2 | **Balgir 2010**, *J Community Genet* 1:117-123, `PMC3185996` | village-wise beta-thalassaemia trait and G6PD deficiency in four Kharia villages, Sundargarh, Orissa: 48/767 and 187/767, with per-village rows | PMC HTML; Europe PMC XML returns 500 for this id |
| 3 | **Al-Riyami et al. 2001**, *EMHJ* 7(6):1004-1011 | national Oman prevalence from 6,342 children in 6,103 households, plus a GCC comparison table: Oman 5.8 HbS / 2.2 beta-thal / 18.8 G6PD, UAE 1.9 / 1.7 / 8.7, Saudi 1.2 / 2.4 / 6.2 | image-only PDF, plain fetch gets HTTP 406; download with curl and render pages |
| 4 | **WHO-TIF, Management of Haemoglobin Disorders, 2008**, `10665/43969` | 92-page report with country chapters and a printed South-East Asia carrier table on p.76: Malaysia 16/4.5/0.8-3.4, Thailand 20-30/3.9/10.5, Indonesia 6-16/3.1/1.25, Singapore 2.92/0.93/0.64, Viet Nam 2.5/1.5, China Guangxi 15/5 | IRIS REST bitstream, not the handle page |
| 5 | **EMHJ Iraq: Basra 2003 and Dohuk 2010**, `10665/119242` and `10665/117880` | beta-thalassaemia minor, HbS trait and G6PD deficiency by residence and region in Basra; beta-thalassaemia and sickle trait by six districts in Dohuk | IRIS PDFs; Basra is image-only, Dohuk has a text layer |
| 6 | **Ghotbi and Tsukatani 2005**, *EMHJ* 11(3):308-318 | national Iranian carrier estimate 4-5%, the ten highest-prevalence provinces named, and a Fars 1997-98 school survey of 24,485 boys at 6.88% | open PDF with text layer |
| 7 | **IthaMaps**, `ithanet.eu/db/ithamaps` | 997 named sources of beta-thalassaemia carrier prevalence by country, each with sample size, ethnic groups and area | web only, no API and no export; walk query URLs or ask the curators |

Rows 1, 2 and 6 are open and need nothing but a read. Row 3 and 5 are scans that need rendering, which is the
route the campaign already uses. Row 4 is the best country coverage available in the band and the table is a
slide, so it must be read as an image. Row 7 is an index, not a row source, and its value is that it names its
studies.

## What the sweep found that changes the plan

**The Iranian province-level table does not exist publicly.** The 2004 BMJ paper says "figures by province are
on bmj.com". The supplement was never archived and PMC serves its own copy behind a proof-of-work page, so the
promise cannot be collected. A province-level table does exist in *Hemoglobin* 2013, which is paywalled and
outside the band. The Iranian numbers reachable in band are national estimates and one Fars school survey.

**Two of the best programme evaluations are abstract-only.** Cao et al. 2008 on Sardinian school screening and
Canatan et al. 2006 on the Turkish programme are both Karger, both 403 behind Cloudflare, and neither has an
archive copy. Its abstracts carry the aggregates; the per-province tables do not.

**The database lane is thinner than expected.** AFND has no HBB or G6PD at all. gnomAD gives sequencing
frequencies with no surveys behind them. HbVar is a variant index whose frequency fields were empty in the two
records pulled. The Malaria Atlas G6PD surface is modelled and carries none of the 1,734 site records that fed
it. IthaMaps and FINDbase are the only two that hold study-level frequencies with sources named, and FINDbase's
public site never rendered.

**Theses are reachable but only one way.** Shodhganga is walled by a proof-of-work challenge, and its archived
copies open only when a Wayback raw capture is requested with the `id_` suffix; without it you get the wrapper.
OpenAlex `type:dissertation` finds the records by title and EADD (Greece) lists 50 thalassaemia dissertations,
but its full text needs free registration. Pakistan's HEC repository times out and the one archived page under
the relevant path is a different thesis.

## Routes that a later session should not rediscover

| route | what works |
|---|---|
| **WHO IRIS** | the handle page and `/bitstream/handle/` return a DSpace shell. Resolve with `/server/api/discover/search/objects`, then `/core/items/<uuid>/bundles`, then the bitstream `/content` URL |
| **EMHJ** (`applications.emro.who.int`) | answers HTTP 406 to a normal fetch; download with curl and a user agent, then render pages. Many issues are image-only |
| **Europe PMC full text** | `…/rest/PMC<id>/fullTextXML` is the cleanest route for open papers, but returns HTTP 500 on some older ids; the PMC HTML page then works |
| **Shodhganga** | live host is an Anubis proof-of-work page. Wayback captures open as HTML; raw chapter PDFs need the `id_` suffix on the capture URL |
| **Karger, SAGE, Nature, Taylor & Francis** | 403 or login wall to scripted fetches; abstracts only through Europe PMC |
| **gnomAD, MAP** | both need bulk routes, not pages: gnomAD through its S3 bucket, MAP through `malariaAtlas::getRaster` |

## Dead ends, recorded so they are not retried

AFND for haemoglobinopathies; gnomAD for survey rows; Shodhganga live; HEC Pakistan; IRANDOC Ganj from this
network; OpenGrey; NDLI; the bmj.com 2004 supplement; the `chime.ucl.ac.uk` country-estimate link from the 2008
Bulletin review, which is dead although `modell-almanac.net` survives.

## What this means for the band

The band is not a corpus waiting to be OCR'd. It is a handful of open papers with real tables, one image-only
report with the best country coverage, and a long tail of paywalled programme evaluations. Seven sources above
could yield rows. That is a smaller band than 2000-2010 sounds, and it is the honest size of it.

## The WHO-TIF 2008 report: what was taken and what was left

Extracted to `data/who_tif_2008_se_asia.csv`, 21 rows:

- **Viet Nam**, printed page 75: a 12,928-person ethnic-group survey, HbE from 44.7 per cent in the S'Tieng to
  0 in the Dao, beta-thalassaemia from 9.3 per cent in the Dao to 0 in the Rac Lay. The lowland Kinh carry HbE
  at 4.0 per cent where highland groups carry it at 25 to 45, which is the contrast a national average
  destroys.
- **Hong Kong SAR**, page 75: alpha-zero 2.2, alpha-plus 2.3, beta 3.5 per cent.
- **Singapore**, page 76: 1,635 unrelated individuals, alpha 2.92, beta 0.93, HbE 0.64 per cent.

**Not extracted, and why.** Page 76 carries a country table headed "Thalassaemia in Southeast Asia and South
China" with ranges for alpha, beta, HbE and HbS by country: Cambodia, Guangxi 15/5, Hong Kong 2.2/3.6, Taiwan
4/1.3, Indonesia 6-16/3-10/1-25, Laos, Malaysia 16/4.5/0.8-3.4, Myanmar 0.5-3.4/6-48, the Philippines,
Singapore 2.92/0.93/0.64, Thailand 20-30/3.9/10-50, Viet Nam 2.5/1.5. It is the presenter's compilation of other
papers' figures with no denominators and no sources, so it is an index of what to chase rather than data. The
countries in it that the band has not yet covered are Indonesia, Malaysia, Myanmar, the Philippines, Cambodia,
Laos, Taiwan and Guangxi.

**One disagreement inside the report:** page 75 gives Hong Kong beta-thalassaemia at 3.5 per cent and page 76
gives 3.6. Both are recorded where they appear; the report does not say which slide is later or what study
each comes from.

## Closing the band, 2026-12-02

Five of the seven sources yielded rows: Madan 2010 (73), Al-Riyami Oman 2001 (38), Balgir 2010 (26), WHO-TIF
2008 (21), Al-Allawi Dohuk 2010 (14) and Hassan Basra 2003 (12). That is 184 rows from six papers.

**Iran 2005 yielded nothing to record and that is a result.** Ghotbi and Tsukatani give a national carrier
estimate of 4-5 per cent, which is derived from other studies, and a Fars school survey of 24,485 boys at 6.88
per cent which they cite from another paper. Neither is this paper's own measurement, so neither is a row. The
paper is a door: it names the ten most afflicted provinces and points at the screening programme's own
publications.

**IthaMaps is an index, not a source.** It names 997 studies with sample sizes and regions and offers no export
and no API. Its use is to name the next twenty papers, which is a later job.

**Two loops are still open and they are named so nobody guesses:** the two Basra figure boxes whose leader
lines do not resolve, and whether the 1974 Tsoneva Bulgarian sample sits inside Tzoneva's 9,962.

The dataset analysis is generated by `scripts/analyse_dataset.py` into `docs/BAND_ANALYSIS.md`.
