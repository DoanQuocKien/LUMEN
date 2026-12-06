# Data stats measured on the crawl cache (A, 06/12/2026)

Source: `lumen_crawl_cache.zip` from Kiên (ctsv `data/raw/html`, daa `data/raw/daa/html`). Scripts: `03_parse.py`, `04_ocr.py`, `04b_ocr_attachments.py`, `05_build_corpus.py`, `corpus_stats.py`, `ocr_bakeoff.py`. Numbers are evidence for decisions 1 and 2, not the decisions. All figures below come from the full OCR run (Tesseract `vie` = tessdata_fast, 300 dpi, 2 shards, 29/11/2026) and the corpus rebuilt on 06/12/2026.

## Corpus (W2 milestone table)

| Item | Value |
|---|---|
| Listed posts / fetched with status 200 | ctsv 2,502 / 622; daa 1,234 / 235 (rest outside the narrow window or failed) |
| Posts in corpus | **857** (27 duplicates, not indexed; 830 canonical) |
| Posts with a PDF attachment | **46.4%** (398 posts; 568 PDF links, 557 downloaded) |
| Scanned PDFs (OCR used) | **80.4%** of downloaded PDFs (route detector: ocr 411, mixed 18, text 101, 8 not cached) |
| content_source | html 428, both (html + attachment text) 429, pdf-only 0 |
| OCR pages (PDF) | **2,429** (4,163 pages in total; the others have a text layer), failed pages **0** |
| OCR pages (images) | 48 files (49 attachments, 1 identical pair) |
| OCR mean confidence (scanned PDFs) | **81.8** |
| OCR time | **0.87 h wall clock** (00:37 to 01:29 on 29/11, 2 processes in parallel); 1.82 h of summed per-page time (about 2.7 s/page) |
| Passages | **14,154** (duplicate docs are not indexed) |
| Docs with an MSSV-like id | **0** (31 before `scrub_student_rows`: ID masked, names removed) |

## Metadata coverage (regex, not yet hand-checked; 857 docs)

| Field | Docs | Note |
|---|---|---|
| doc_type != "khac" | 663 | |
| doc_number | 421 | |
| academic_year | 312 | |
| semester | 264 | |
| batch_seq / notice_seq | 155 / 4 | notice_seq only for titles "Thông báo số N" |
| doc_date | **763** (was 130) | `date_source`: text 139, post_date 624, empty 94 |

`doc_date` found in the document text covers only 139 docs: OCR garbles the day and month of the signature line ("ngày 3u tháng ` năm 2025") in 204 of the 266 PDF docs that had none, while the year stays readable. Fallback: the post date, labelled `date_source = "post_date"`, used only when the year printed on the document agrees with it. Many post dates are a bulk upload date (31 posts share 2025-10-28), so `post_date` is an approximation of the issue date. The earlier check (38 docs, 74% within 30 days) predates OCR and is superseded; the real check is the 50 hand-checked docs.

## Attachments other than PDF

| Type | Files | Result |
|---|---|---|
| png / jpg | 35 / 14 | OCR 49 files; 36 kept (mean conf >= 40), 13 dropped as low confidence (photos, decorative posters) |
| docx | 19 | 19 extracted (python-docx) |
| xlsx | 10 | 10 extracted (openpyxl): exam schedules, class lists (IDs and names scrubbed) |
| doc (binary) | 31 | **not supported**: 28 cached, 3 never downloaded; no converter on the build machine |

36 docs gained text from these files: +721 passages (xlsx), +41 (docx), +38 (images).

## OCR engine bake-off (15 scanned first pages, 300 dpi; **only 3 pages have hand references**, so CER/WER are indicative, not reliable)

| Engine | s/page | CER | WER |
|---|---|---|---|
| Tesseract `vie` | 1.87 | **0.104** | **0.166** |
| VietOCR (Tesseract line boxes) | 36.3 | 0.209 | 0.265 |
| PaddleOCR (vi) | 97.0 | 0.214 | 0.621 |

CER also counts reading-order differences, equal for all engines. References were typed from the page images and still need a human check.

## Known gaps
- 8 PDFs not cached: 6 on `ctsv.uel.edu.vn` (another university, outside the crawl scope) and 2 on `daa.uit.edu.vn` (not crawled). Not refetched: `crawl.user_agent` still holds the `<your-email>` placeholder.
- `stsvkhoa2018_0.pdf` (190 pages): MuPDF warns about the page tree, all pages are readable. Page 189 is A0 size and failed at 200/300 dpi ("Overly large image"); OCR at 40 dpi gave a low-confidence page (conf 52.7, a promotional poster).
- 28 cached binary `.doc` files have no text (no LibreOffice/Word on this machine).
- 13 low-confidence image OCRs dropped; posters and photos need a vision model if their text matters.
- `doc_date` is an approximation for 624 docs (post date). 94 docs have none (no post date, or the document's year contradicts it).
- Tesseract is the only engine with a long run; PaddleOCR and VietOCR were measured on 3 reference pages only.
- Posts listed by the crawler but missing from the cache are in `data/interim/posts_missing.txt` (2,879: outside the narrow crawl window or non-200).

## Ids and duplicates
`doc_id = sha1(url)[:12]`, fixed from now on; key qrels on `url` (or on this id) and never on the URL path. Duplicates stay in `docs.jsonl` but are not indexed: `dup_map.json` maps each duplicate id to its canonical id, so map retrieved ids and judged-relevant ids through it before scoring.
