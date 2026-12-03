# What the ledger can and cannot claim

**Written 2026-12-02**, after the second band closed. 807 rows, **579 carrier frequencies**, 19 countries, every
one through `scripts/verify_ledger.py`. This is the interpret step: what the numbers are evidence for, stated
so that nobody has to guess and nobody can oversell.

---

## What it can claim

**1. Within-country variation is larger than any national average can carry.** This is the strongest claim the
ledger supports, because it is measured in the same source, same method, same paper:

| country | measure | low | high | ratio |
|---|---|---|---:|---:|
| India | HbE trait by city | Ludhiana 0.04% | Dibrugarh 23.9% | **600x** |
| Saudi Arabia | beta-thal trait by region | Najran 0.24% | Jazan 3.2% | 13x |
| Iran | beta-thal carrier by province | Azerbaijan Gharbi 1.0% | Kerman 9.5% | 9.5x |
| Viet Nam | HbE trait by ethnic group | Dao 0.0% | S'Tieng 44.7% | from zero |
| Oman | G6PD deficiency by region | South Sharqiyah 8.7% | Al Dakhiliyah 29.0% | 3.3x |
| Ethiopia | G6PD deficiency by woreda | four woredas 0% | Abobo 7.5% | from zero |
| China, Guangdong | carrier rate by area | Pearl River Delta 15.9% | Mountain 20.4% | modest |

A national figure for India, Saudi Arabia, Iran, Vietnam or Oman is an average over populations that differ by
one to two orders of magnitude. That is not an opinion; each row in it is a printed count with its own
denominator in `data/`.

**2. The atlas's G6PD layer has gaps the ledger fills, and they are specific.** Atlas rows against ledger rows:

| country | atlas rows | ledger G6PD rows |
|---|---:|---:|
| Nepal | **0** | 15 |
| Lao PDR | 1 | 36 |
| Thailand | 20 | 22 |
| Malaysia | 12 | 30 |
| Ethiopia | 6 | 21 |
| Oman | 3 | 12 |
| Bulgaria | 1 | 12 |

**Corrected 2026-12-02: an earlier version of this table said five of those countries had no atlas rows, which
was wrong.** The counts as printed above are the right ones and they come from the atlas file itself, 1,749 rows
across 100 countries. Only **Nepal** has none. For Laos, Thailand, Malaysia, Ethiopia, Oman and Bulgaria the
contribution is depth at finer resolution than the layer carries, not a first appearance.

That distinction matters for how the contribution is argued. A country with zero rows is a gap that can be
stated in one sentence. A country with twenty rows and no district structure is an argument about resolution,
which is the ledger's strongest evidence anyway.

**3. The method reproduces what the atlas already has, which validates it.** The Sardinian audit found 43 of 52
Siniscalco villages already in the layer, and every atlas row citing that paper accounted for by Table 1. A
method that can find what is already known before it claims what is new is the only kind worth trusting.

**4. Several published sources do not reconcile, and the ledger records where.** Nine defects found so far, all
the paper's rather than the extraction's, and all documented rather than smoothed: Madan's total row off by one
and its Delhi caste column missing 35 cases, Oman's G6PD column 27 short of its own total, Ethiopia's male
column six short, Khorasan's births figure with a lost digit, Bushehr's success rate printed as "7136". Each is
a row note a reader can act on.

## What it cannot claim

**1. National carrier frequencies.** The ledger's 579 rows come from schoolchildren in Mumbai, pregnant women in
Dibrugarh and on the Thai border, blood donors in Ibadan, premarital couples in Doha and Jazan, villagers in
Orissa, and patients in Sardinian villages. Those are different sampling frames and a mean over them is a mean
over nothing. Any national number has to be built frame by frame, not averaged.

**2. Allele counts for most of it.** 80 rows are a percentage with no denominator at all, and a further 345 carry
a denominator but no affected count. Only 212 rows in the whole ledger carry a denominator, a count and a
percentage, which is the combination an allele-frequency model can consume directly. The rest are evidence that
a place has a frequency, not what that frequency is made of.

**3. Anything thalassaemia in the atlas, yet.** 226 beta-thalassaemia trait rows, 55 HbE and 11 generic
thalassaemia rows have no atlas entity to land in. That is an entity question, not a data question, and it is
the maintainer's decision.

**4. G6PD novelty, straight away.** The atlas takes male denominators. Some ledger sources print male rows
(Gelpi, Laos, Ethiopia, Nepal national) and some print only both-sex totals (Oman, Bulgaria, Balgir). A row
without a male denominator cannot be presented as new until it is re-expressed, and for three sources it cannot
be re-expressed at all.

## The one thing to do next

Assemble the **male-denominator** G6PD rows, which are the only ones already on the atlas's own terms. That set
is built and written to `data/atlas_submission_g6pd_male.csv`: **38 rows**, from Laos (18), Ethiopia (10), Saudi
Arabia (5), India (4) and Nepal (1). It needs no new entity, no reinterpretation and no rework, and Nepal is the
one country in it with no atlas rows at all.

Everything else waits on the thalassaemia entity or on more papers, and both of those are decisions rather than
tasks.
