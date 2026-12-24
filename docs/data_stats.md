# Data stats measured on the crawl cache (A, 06/12/2026)

Source: `lumen_crawl_cache.zip` from Kiên (ctsv `data/raw/html`, daa `data/raw/daa/html`). Scripts: `03_parse.py`, `04_ocr.py`, `04b_ocr_attachments.py`, `05_build_corpus.py`, `corpus_stats.py`, `ocr_bakeoff.py`. Numbers are evidence for decisions 1 and 2, not the decisions. All figures below come from the full OCR run (Tesseract `vie` = tessdata_fast, 300 dpi, 2 shards, 29/11/2026) and the corpus rebuilt on 06/12/2026.

## Corpus (W2 milestone table)

| Item | Value |
|---|---|
| Listed posts / fetched with status 200 | ctsv 2,502 / 622; daa 1,234 / 235 (rest outside the narrow window or failed) |
| Posts in corpus | **857** (27 duplicates, not split into passages; they stay in `docs.jsonl` and are merged when scoring; 830 canonical) |
| Posts with a PDF attachment | **46.4%** (398 posts; 568 PDF links, 557 downloaded) |
| Scanned PDFs (OCR used) | **80.4%** of downloaded PDF attachments (448 / 557, `corpus_stats.py`). Counted by unique URL the route detector gives 80.9% (ocr 411 + mixed 18 of 530; text 101; 8 more not cached) |
| content_source | html 428, both (html + attachment text) 429, pdf-only 0 |
| OCR pages (PDF) | **2,429** (4,163 pages in total; the others have a text layer), failed pages **0** |
| OCR pages (images) | 48 files (49 attachments, 1 identical pair) |
| OCR mean confidence (scanned PDFs) | **81.8** |
| OCR time | **0.87 h wall clock** (00:37 to 01:29 on 29/11, 2 processes in parallel); 1.82 h of summed per-page time (about 2.7 s/page) |
| Passages | **14,154** (duplicate docs are not split into passages) |
| Docs with an MSSV-like id | **0** (31 before `scrub_student_rows`: ID masked, names removed) |

## Metadata coverage (regex, 857 docs; after the W2-A2 fix and the v5 fixes, corpus rebuilt 06/12/2026)

| Field | Docs | Note |
|---|---|---|
| doc_type != "khac" | 663 | |
| doc_number | 329 (was 421) | fewer, on purpose: numbers cited by the document ("Căn cứ Quyết định số 134/2006/QĐ-TTg"), higher-authority numbers, event-series numbers, form codes and bundles of decisions no longer count |
| academic_year | 294 | only after "năm học" / NH / HKn or in the title; "ABET 2021-2022" no longer counts; not read from "Căn cứ ..." / "Thực hiện ..." / "theo ..." sentences, and a text-only year that ended over a year before the post is dropped |
| semester | 252 | also reads OCR "HKI"/"học kỳ I"; not "học kỳ 1 của năm nhất"; a text that names both HK1 and HK2 has no single `semester` (`semesters` keeps both) |
| batch_seq / notice_seq | 143 / 3 | "lần thứ N" of a contest is no longer a batch; a bare "thông báo 3." in a body is not a notice number |
| doc_date | **792** | `date_source`: file_name 306, post_date 457, text 29, empty 65 |

`doc_date` rules: only the issuing-place line of the document counts ("TP.HCM, ngày D tháng M năm Y"), and only if plausible (2005 to next year, not after the post date + 30 days, not more than a year before it). When OCR garbled the day or month, the date typed in the attachment file name ("1097_qd_dhcntt23_09_2024_scan.pdf") is used (`file_name`), else the post date (`post_date`, an approximation: many post dates are bulk upload dates). A post that attaches an older regulation of another kind is dated by the post.

### Hand check of metadata (50 docs per round, graded by Claude against title, body and PDF text; the user spot-checks)
| Sample | Code state | Correct | By date_source | Errors by field |
|---|---|---|---|---|
| v2 (earlier) | before the fix | 32/50 (64%) | text 7/17, post_date 22/29, none 3/4 | doc_number 13, doc_date 8, academic_year 1, batch_seq 1 |
| v3 (new, seed 20261207) | first round of fixes | 27/50 (54%) | text 10/17, post_date 17/29, none 0/4 | doc_date 16, doc_number 7 |
| **v4 (new, seed 20261208)** | after the second round | **48/50 (96%)** | text 9/9, file_name 9/9, post_date 26/28, none 4/4 | doc_number 1, notice_seq 1 |
| v5 (new, seed 20261209, 30 hard docs) | before the third round | 26/30 = 86.7% (1 more "not verifiable") | file_name 25/29 (+1 not verifiable), text 1/1 | doc_number 2, academic_year 1, semester 1 (+1 not verifiable) |
| v6 (new, seed 20261211, 30 hard docs) | after the third round | **26/30 = 86.7%** strict; **29/30** if only a wrong *filled* value counts | file_name 15/18, post_date 11/12 (strict) | doc_number 3 (2 empty, 1 wrong), batch_seq 1 (+1 not verifiable doc_number) |

v4 is the sample the target is claimed on (v3 was used to fix, v4 excludes v2 and v3). Both v4 errors were fixed afterwards (tests added) and not re-measured. Two v4 docs count as correct with an empty `doc_number` because the number is unreadable in the scan; counted as errors the score is 46/50 (92%). Grading is by one reader on 50 docs (about +-5 points), `academic_year`/`semester` were checked against the title and visible body only. Sheets: `data/interim/meta_check_50_v3_graded.csv`, `meta_check_50_v4_graded.csv`, `meta_check_30_v5_graded.csv`, `meta_check_30_v6_graded.csv` (local, not committed).

**How to read v5 and v6.** The W2-A2 criterion (>= 90% on 50 docs) is met **only on v4**. v4 is an easy sample (28 of 50 are `post_date`); v5 and v6 are hard samples (scanned decisions and plans with attachments, 30 docs each: v5 29 `file_name` + 1 `text`; v6 18 `file_name` + 12 `post_date`, no `text` doc was left in the pool), so the scores are not comparable with v4. With 30 docs the error is about +-10 points. v5 was graded, its 4 errors were fixed, and v6 is a new sample (it excludes v2 to v5), but **both were graded by the same reader (Claude), and the user has not spot-checked them**. "Strict" counts an empty field as an error when the title, body or file name carries the value (as for v4 #41 and v5 #28); the looser 29/30 counts only wrong filled values, so it also counts the one "not verifiable" doc (v6 #15) as not wrong. In the strict v5 and v6 scores a "not verifiable" doc (no evidence for a filled `academic_year`/`semester`/number) is never counted as correct. After the v5 fixes the only previously-correct row whose metadata changed is v4 #2, on purpose (its text names HK1 and HK2). The v6 errors were **not** fixed (decision: no fourth round); they are listed below.

### Known limitations of metadata extraction (known, not fixed)
- **KH numbers from the file name.** When the PDF of a plan (KH) has no readable number, the number is built from the attachment file-name prefix ("1426/KH-ĐHCNTT"). The prefix of a KH is not always its number (v5 #3: prefix 1276, header "Số: 479"; v6 #15 is unverifiable). The test for v4 #41 (441/KH) locks this behaviour. A readable header number wins.
- **Empty `doc_number`.** It stays empty when OCR lost the number and the file name has no clear one, or when the number appears only in a sentence of the post (v6 #14 `74_tb_ctsv...` with the header "Số:/1B-CTSV"; v6 #16, the decision number is only quoted in the body).
- **Old regulation attached to a post.** A notice that attaches an older regulation can get the number of that regulation (v6 #25: "196/QĐ-ĐHCNTT" of a 2023 regulation on a registration-schedule notice).
- **`batch_seq` with several rounds.** A notice that lists several rounds ("3 đợt") gets the first one (v6 #25: `batch_seq=1`).
- Also: the extractor reads only the first 3000 characters of each attachment; a number written without "Số" in a scan is not read; "Căn cứ" sentences are cut at the next ";" (up to 600 characters), so a year inside a very long citation block may be dropped.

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
- 8 PDFs not cached: 6 on `ctsv.uel.edu.vn` (another university, outside the crawl scope) and 2 on `daa.uit.edu.vn` (not crawled). Not refetched: the shared `crawl.user_agent` keeps a placeholder contact, and the crawler refuses to run until it is set (use an address without a student ID).
- `stsvkhoa2018_0.pdf` (190 pages): MuPDF warns about the page tree, all pages are readable. Page 189 is A0 size and failed at 200/300 dpi ("Overly large image"); OCR at 40 dpi gave a low-confidence page (conf 52.7, a promotional poster).
- 28 cached binary `.doc` files have no text (no LibreOffice/Word on this machine).
- 13 low-confidence image OCRs dropped; posters and photos need a vision model if their text matters.
- `doc_date` is an approximation for 457 docs (post date). 65 docs have none (no post date, or the document's year contradicts it).
- Tesseract is the only engine with a long run; PaddleOCR and VietOCR were measured on 3 reference pages only.
- Posts listed by the crawler but missing from the cache are in `data/interim/posts_missing.txt` (2,879: outside the narrow crawl window or non-200).

## Ids and duplicates
`doc_id = sha1(url)[:12]`, fixed from now on; key qrels on `url` (or on this id) and never on the URL path. Duplicates stay in `docs.jsonl` but are not split into passages: `dup_map.json` maps each duplicate id to its canonical id, so map retrieved ids and judged-relevant ids through it before scoring.
