# Method, and what does not work

## The problem this solves

The pre-1965 allele and phenotype frequency literature is not text. The scans in PubMed Central, the
institutional repositories and the journal archives are page images with no text layer. A search engine
cannot index them, so no modern compilation could have ingested them by text mining. That is why the same
populations are absent from gnomAD, the 1000 Genomes Project and AFND.

## The route that works

1. **Citation first.** PubMed's pre-1966 index (OLDMEDLINE) carries the records, with bracketed
   translated titles for the non-English papers. Query `sickling` for 1945-1960 alone returns 1,019
   records. E-utilities (`esearch`, `esummary`, `efetch`) give the journal, volume and pages.
2. **Find the scan.**
   - **Internet Archive `sim_` serial scans** are the single biggest unlock. The Lancet, the BMJ and the
     American Journal of Human Genetics have full runs with OCR text. Full-text search:
     `https://archive.org/services/search/beta/page_production/?user_query=<phrase>&page_type=search_results&service_backend=fts`
     and the OCR text at `https://archive.org/download/<identifier>/<identifier>_djvu.txt`.
     Example identifiers: `sim_american-journal-of-human-genetics_1951-03_3_1`,
     `sim_the-lancet_1953_2_index`.
   - **`lib.itg.be`** holds the *Annales de la Société Belge de Médecine Tropicale* with predictable PDF
     paths (for example `.../1950/1950asbm1553.pdf`).
   - **`kaowarsom.be`** holds the Belgian colonial memoirs (Kwango, Ruanda-Urundi).
   - **Persée** holds French anthropology and medicine. The article page is a viewer shell; fetch the PDF.
   - **`currentscience.ac.in`** holds its own archive as PDFs.
   - **Gallica, SciELO, `run.unl.pt`, `anaisihmt.com`** cover French, Brazilian and Portuguese colonial
     material.
3. **Render.** PyMuPDF (`fitz`) renders any page to PNG at 200 dpi. This is the step that makes an
   image-only scan readable.
4. **Read the table** from the page image or from clean OCR, then check the printed percentage against
   the printed counts. Disagreements are recorded in the row's notes, not silently corrected.
5. **Record** the page, the verbatim quote, the link, the archive, the access date and the reading route.

## What does not work, so it is not retried

| route | failure |
|---|---|
| PMC article HTML for 1949-1955 papers | a page shell of about 3,000 characters, no article text |
| Europe PMC `/fullTextXML` for older PMC ids | HTTP 500 |
| Persée article HTML | viewer shell, about 3,000 characters |
| Europe PMC burst queries | 500/502/503 after a dozen calls in a minute |
| Google Books for the Turkish journals | snippet view only |
| `storage.googleapis.com` guessed object keys | 404; the bucket forbids listing |

## The arithmetic check

Every row's printed percentage is compared with its printed counts. Where a paper prints a percentage to
one decimal of the ratio (1 in 8.1), the row records the printed value and the raw division in the notes.

## What the reading changes

The sampling frame is recorded per row because the papers themselves disagree by frame. Athens yields
49·1% from a hospital sample in 1952 and 0 from 110 unselected Greeks in 1953. Mersin yields 46·6% from
hospital outpatients and 0 from 240 unselected Turks in the same paper. The frame belongs in the data.

## Coordinates

No coordinates are assigned yet. Historical place names are kept as printed. Assigning them is a separate
step that needs a gazetteer and a radius decision, and the atlas's registry conventions apply.
