# GenAI usage log

The course allows GenAI but forbids copying its output verbatim. Record every substantial use.

| Date | Member | Tool | Purpose | What was kept / changed |
|---|---|---|---|---|
| 2026-11-22 | Kiên | Claude | Feasibility review, implementation plan draft, repo skeleton | Plan reviewed and edited by the team |
| 2026-11-26 | Kiên | Claude | Transcribed the 2026-2027 training calendar image into `data/curated/kehoachnam_2026-2027.md` | Hoàng checked it against the image; 19 rows plus 2 notes corrected, kept as the curated source |
| 2026-11-27 | Hoàng | Claude | Checked the calendar transcription against the image (review on PR #5) | Findings applied by Kiên |
| 2026-11-25 | Kiên | Claude | Drafted pilot queries P11-P60 (W1-B1) from UIT terminology in official ctsv notices and common student shorthand; no real student posts were found online | Dev/pilot only, marked `llm-draft` in notes. Members must review, replace weak ones with real student questions, and verify the target posts after the crawl |
| 2026-11-27 | Huy (A) | Claude | W1-A5 text-layer detector (PyMuPDF) + offline tests | Reviewed and run locally; thresholds to be checked on real PDFs |
| 2026-11-27 | Huy (A) | Claude | W1-A3 HTML parser tuned to real ctsv post DOM, offline tests | Selectors checked by hand against one live post; reviewed and run locally |
| 2026-11-30 | Kiên | Claude | Implemented S3/S4/S5, pooling tool, abbreviation expansion; graded 5 pilot queries by title for a smoke check (`experiments/results/w2_smoke.md`) | Smoke grades are not qrels and are not used for the report; the real judging is human |
| 2026-11-27 | Huy (A) | Claude | W2-A2 metadata regexes, PII masking; also W2-A3 corpus builder and W3-A1 metadata boost (separate PRs) | Regexes checked against sample titles only; to be re-checked on 50 real docs |
| 2026-12-06 | Huy (A) | Claude | W2-A finish: doc_date diagnosis and post-date fallback, text from image/docx/xlsx attachments, corpus stats and docs, draft reviews of PR #37/#5/#35/#36 | Numbers recomputed from the local corpus; code covered by tests; reviews are drafts to be read and posted by Huy |
