# The pre-digital compilations: what opens and what does not

**Probed 2026-12-02** by six lanes and then by hand. This is the route map for the largest body of human
variation data that no genomic database ever ingested: the classical serology surveys, roughly 1920 to 1970.

---

## The bad news, verified rather than assumed

**Mourant, Kopec and Domaniewska-Sobczak cannot be mined.** Both archive.org scans are the 1954 first edition,
not the 1976 second, and both are access-restricted. Archive.org's full-text backend does answer for them, and
that is the only way to read inside: the endpoint is
`https://archive.org/services/search/beta/page_production/?hits_per_page=5&service_backend=fts&user_query=identifier:<ID> AND <terms>`,
which returns `fields.page_num` and `highlight.text[]`.

Three properties make it unusable as a data route:

1. **`page_num` is always 1.** A restricted item is indexed as one whole-book OCR blob, so there are no page
   numbers anywhere in the response.
2. **The highlight is keyword-in-context**, about five fragments of ten to twenty tokens per query, not a
   contiguous table.
3. **One hit per book per query.** Rebuilding a 462-page tabular book would take thousands of hand-built
   queries and still never yield a whole table.

The 1976 second edition and the 1958 *ABO Blood Groups: Comprehensive Tables and Maps of World Distribution* are
not on archive.org at all. Open Library gives the 1976 as OCLC 2195813 / ISBN 0192641670 with no `ia` identifier.

**So option 1 in the plan is closed, and it is closed for a structural reason, not for want of trying.**

## The good news, also verified

**The same material sits in open uploads.** The compilers were not the only people who tabulated these surveys.
A HathiTrust-style book of British population genetics, uploaded openly, contains exactly the kind of table
Mourant is made of:

- Identifier `genetic-variation-in-britain-1973`, unrestricted.
- `Genetic Variation in Britain (1973)_djvu.txt`, **540,127 bytes**, downloaded and greppable.
- **64 table captions**, among them "TABLE 1. ABO gene frequencies for various British and other European
  populations", on printed page 118.
- Rows as printed: `Iceland (Donegani, et al., 1950) 878 19.15 7.03 73.82`, and onward through Denmark and
  the rest.

The OCR renders decimals as hyphens or colons in places, so the transcription rule is the one this campaign
already uses everywhere: the page image is the authority, the text is for finding the page.

**Two DTIC volumes were also pulled and they are a different shape.** `DTIC_AD0662074` (1966, *Selected
Contributions to the Literature of Blood Groups and Immunology, Vol. 1, The ABO System*, 319,069 bytes) and
`DTIC_AD0697144` (1969, 133,271 bytes) are bound collections of individual papers, not tabular compilations. Four
and three table captions respectively. Each paper inside them may hold a table, but the volume is not a table.

## What this means for the layer

The classical-marker layer is buildable, but not by mining one famous book. It is built by:

1. **Harvesting open compilation books** of the same period, each of which carries dozens to hundreds of
   population rows. `genetic-variation-in-britain-1973` is the proof and the first one.
2. **Reading the original journals** for the surveys themselves, which is the same method the campaign already
   uses for every other era.
3. **Using the modern databases for what they actually hold**, which is the genomic-era populations and not
   the missing ones: ALFRED's bulk export, BGMUT's `bgmut_alleles.txt`, and Erythrogene's JSON, which does carry
   ABO allele frequencies by super-population.

**What this is not:** a quick bulk pull. The scale of the pre-1960 serology literature is tens of thousands of
samples, and none of it is in a machine-readable file anywhere. It has to be read, table by table, which is
exactly what the last two days of work established this campaign can do reliably.
