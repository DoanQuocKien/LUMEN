# Data stats measured on the crawl cache (A, 28/11/2026)

Source: `lumen_crawl_cache.zip` from Kiên (ctsv `data/raw/html`, daa `data/raw/daa/html`). Scripts: `03_parse.py`, `05_build_corpus.py`, detector, `ocr_bakeoff.py`. Numbers are evidence for decisions 1 and 2, not the decisions.

| Item | Value |
|---|---|
| Listed posts / fetched with status 200 | ctsv 2,502 / 622; daa 1,234 / 235 (rest outside the narrow window or failed) |
| Parsed posts | 857 (3 almost empty = PDF-only) |
| Posts with attachments | 440 (51%) |
| Attachments by type (unique) | pdf 538, png 35, doc 31, docx 19, jpg 14, xlsx 10 |
| PDFs in cache / not cached | 530 / 8 (1 PDF has a corrupt page tree) |
| PDF routing (detector) | ocr 411, mixed 18, text 101 -> **~81% need OCR** |
| Pages | 4,163 total, 2,534 scanned |
| Corpus build without OCR | 857 docs, 6 duplicates, 7,935 passages; PDF text only for 54 docs |
| Docs with MSSV-like 8-digit ids | 31 (mask before any report/slide) |
| Tesseract `vie` (tessdata_best), 15 scanned first pages, 300 dpi | 7.6 s/page, mean conf ~89 (84-94) -> ~5.3 h for 2,534 pages on 1 process |
| Bake-off, 15 scanned first pages, 3 with hand references (CER also counts reading-order differences, equal for all engines) | tessdata_best: CER 0.102, WER 0.173, 8.1 s/page; tessdata_fast: CER 0.101, WER 0.161, 5.6 s/page; Paddle/VietOCR not run |
| Tesseract tessdata_fast vs best (rough, text-layer pages rendered and compared with their layer, n=8) | 4.1 vs 5.9 s/page, median CER 0.299 vs 0.300 (noisy: layers differ from the page) |
| Metadata coverage (regex, not yet hand-checked; 857 docs, no OCR yet) | doc_type != "khac" 663; doc_number 340; notice_seq 3 (only "Thông báo số N" titles); batch_seq 155 ("đợt/lần N"); academic_year 284; semester 245; doc_date 39 (issue date from document text only; web posts use the post date) |
| doc_date vs post date (38 docs with both, 30-day window) | 74%: small sample, rises once scanned PDFs are OCRed; the real check is the 50 hand-checked docs |
| MSSV | 25 docs had student-list rows; after `scrub_student_rows` (ID masked, names removed) 0 docs contain an MSSV |

Not covered by the OCR path yet: 49 image attachments (png/jpg) and 60 doc/docx/xlsx files (no text extraction).
PaddleOCR / VietOCR not run (not installable in the build sandbox): run them locally with `scripts/ocr_bakeoff.py run --engines tesseract paddleocr vietocr` after hand-transcribing the 3 reference pages.

## Ids and duplicates
`doc_id = sha1(url)[:12]`, fixed from now on; key qrels on `url` (or on this id) and never on the URL path. Duplicates stay in `docs.jsonl` but are not indexed: `dup_map.json` maps each duplicate id to its canonical id, so map retrieved ids and judged-relevant ids through it before scoring.
Posts listed by the crawler but missing from the cache are written to `data/interim/posts_missing.txt` by `03_parse.py` (`--strict` fails instead); today 2,879, outside the narrow crawl window or non-200.
