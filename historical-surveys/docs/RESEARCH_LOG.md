# Research log

One line per action, appended at the moment it happens. Newest last. A session that starts cold
reads the tail of this file to see what has been tried and what came back.

- `2026-11-30 23:20` **[campaign]** The archive campaign opens. Seven targets, map first, extract second. State table in PLAN.md.
- `2026-11-30 23:19` **[target-1 Mourant]** archive.org metadata search returns the compilation → bwb_S0-ELH-176 (1954); distributionofhu0000mour (1954)
- `2026-11-30 23:19` **[target-1 Mourant]** metadata for bwb_S0-ELH-176: OCR text exists=True, access-restricted=true, files=28
- `2026-11-30 23:19` **[target-2 WHO IRIS]** https://iris.who.int/server/api/discover/search/objects?query=thalassaemia&size=5 answers HTTP 200 → 65707 bytes
- `2026-11-30 23:19` **[target-2 WHO IRIS]** DSpace REST search works → thalassaemia hits: 766
- `2026-11-30 23:19` **[target-4 GDB]** wayback availability for gdb.org → 20261119233158 http://web.archive.org/web/20261119233158/http://www.gdb.org/
- `2026-11-30 23:20` **[target-4 HGVbase]** wayback availability for hgvbase.org → no snapshot
- `2026-11-30 23:20` **[target-4 JSNP]** wayback availability for snp.ims.u-tokyo.ac.jp → 20160224234016 http://web.archive.org/web/20160224234016/http://snp.ims.u-tokyo.ac.jp/
- `2026-11-30 23:20` **[target-5 Shodhganga]** no REST answer → HTTP 200
- `2026-11-30 23:20` **[target-2 WHO IRIS]** first page of thalassaemia records retrieved → totalElements=766, returned=10
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: The influence of malarial infection of the placenta on the incidence o → 1956-12-31 uuid=3a2ac039-cc46-4275-949b-1743f7837e20 handle=10665/265773
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Administrative and economic aspects of Spanish malaria control legisla → 1956-12-31 uuid=2e311e0c-c685-45a6-8524-78cc5cf109cf handle=10665/265765
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Sickle-cell trait and malaria in Africa → 1956-12-31 uuid=bed656e5-d63f-42bc-88c1-6864a613103f handle=10665/265748
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Allotments issued under regular funds as at 15 May 1962: report by the → 1962-12-31 uuid=def5ee0a-92b5-40dd-b2ac-305b1d11a188 handle=10665/136401
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Report of sub-committee B of the thirteenth session of the Regional Co → 1963-12-31 uuid=4adaf2b7-f21a-4d48-b939-ef0ffca5554c handle=10665/123881
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Observations on the resistance of HB.-Thalassaemia disease to induced → 1963-12-31 uuid=c3e5232e-99d7-4327-87a6-5590f4d53955 handle=10665/65086
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Minutes of the second meeting. Held at Palais des Nations, Geneva on W → 1963-12-31 uuid=e4b5c917-d0ac-4eac-b02e-e1fb8a052b14 handle=10665/123879
- `2026-11-30 23:20` **[target-2 WHO IRIS]** record: Report on the thirteenth session of the Regional Committee for the Eas → 1963-12-31 uuid=064ce6cd-2ae3-4232-91e6-44287b6b6db1 handle=10665/123896
- `2026-11-30 23:20` **[target-2 WHO IRIS]** item bundles inspected → ['ORIGINAL', 'TEXT', 'THUMBNAIL']
- `2026-11-30 23:20` **[target-2 WHO IRIS]** bitstream → PMC2538293.pdf 419516 bytes content=https://iris.who.int/server/api/core/bitstreams/6484162f-85fc-4497-8aab-084a7ca3dd92/content
- `2026-11-30 23:20` **[target-2 WHO IRIS]** ORIGINAL bundle: PMC2538267.pdf → 750453 bytes
- `2026-11-30 23:20` **[target-2 WHO IRIS]** TEXT bundle: PMC2538267.pdf.txt → 19024 bytes
- `2026-11-30 23:20` **[target-2 WHO IRIS]** read 19024 characters of OCR text from PMC2538267.pdf.txt
- `2026-11-30 23:20` **[target-2 WHO IRIS]** pattern 'sickle': 33 hits
- `2026-11-30 23:20` **[target-2 WHO IRIS]** pattern 'thalass': 23 hits
- `2026-11-30 23:20` **[target-2 WHO IRIS]** pattern '\\bper cent\\b': 0 hits
- `2026-11-30 23:20` **[target-2 WHO IRIS]** pattern '\\d{1,3}[.,]\\d': 3 hits
- `2026-11-30 23:20` **[target-2 WHO IRIS]** sickle-cell section located in the 1956 Bulletin text → 6000 characters, numeric tokens: 2
- `2026-11-30 23:20` **[target-2 WHO IRIS]** Edington and Lehmann 1956 read in full from the WHO TEXT bundle → 19024 characters, 4 numeric statements
- `2026-11-30 23:20` **[target-2 WHO IRIS]** explicit percentages in Edington and Lehmann 1956 → ['27.9 %', '45.7%', '20.3 %']
- `2026-11-30 23:20` **[target-2 WHO IRIS]** populations named in the article → ['Ewe', 'Ga', 'Gold Coast', 'Accra']
- `2026-11-30 23:25` **[tooling]** ocrscan built and installed in the repo → Rust 1.97, no dependencies, 220 KB release binary, compiles in under 10 seconds
- `2026-11-30 23:25` **[tooling]** first corpus scan → 18 files, 1,185,188 bytes, 103 candidate lines, under a second
- `2026-11-30 23:25` **[target-2 WHO IRIS]** the corpus scan surfaced an Israeli lead → handle 10665/123881: thalassaemia concentrated in a few oriental Jewish communities, with an Israeli survey of marriage systems and consanguinity
- `2026-11-30 23:25` **[campaign]** year bands set → before 2000 extracting, 2000-2010 and 2010-2020 queued
- `2026-11-30 23:29` **[campaign]** WHO harvest finished → 137 documents downloaded, 3 without a text bundle, 17.46 MB of OCR
- `2026-11-30 23:29` **[tooling]** full corpus scan → 137 files, 2,432 candidate lines
- `2026-11-30 23:29` **[target-2 WHO IRIS]** the 1985 working group report carries the global tables → HMG/WG/85.8, handle 10665/59294, Tables 2A and 2B on pages 16 and 17
- `2026-11-30 23:29` **[target-2 WHO IRIS]** Table 2A read from the page image → 178.2 million beta-haemoglobinopathy heterozygotes worldwide: S 75.6, C 10.3, beta-thal 58.6, E 33.7 (millions)
- `2026-11-30 23:29` **[target-2 WHO IRIS]** Table 2B read from the page image → 965 million alpha+ thalassaemia carriers, 22 per cent of the world population heterozygous
- `2026-11-30 23:34` **[target-2 WHO IRIS]** 1969 Thailand province table recovered → Table 1 p.460: 542 examined, 152 malaria-positive, Hb E 30 (5.5%), beta-thalassaemia 100 (18.5%), alpha-thalassaemia 69 (12.7%)
- `2026-11-30 23:34` **[target-2 WHO IRIS]** Thailand caveat recorded → the paper's summary gives thalassaemia at 3.2 to 10.6 per cent of the population against 18.5 in the table, so the rows are phenotype counts from a malaria-endemic survey and not carrier frequencies
- `2026-11-30 23:34` **[target-2 WHO IRIS]** 1966 survey document holds two leads → a survey of 700 with a thalassaemia trait frequency of 3.7 per cent, and a series of 1,100 individuals examined; both need the page read before any row
- `2026-11-30 23:35` **[target-5 Shodhganga]** three routes tried, all blocked → plain request, OAI-PMH and the JSON API each return the same 7,541-byte page titled 'Making sure you're not a bot!', a proof-of-work wall
- `2026-11-30 23:35` **[target-5 Shodhganga]** recorded as blocked for scripted access → alternatives for Indian theses: NDLTD, OpenAlex, and thesis titles indexed in PubMed
