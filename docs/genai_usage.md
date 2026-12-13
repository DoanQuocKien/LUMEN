# GenAI usage log

The course allows GenAI but forbids copying its output verbatim. Record every substantial use.

| Date | Member | Tool | Purpose | What was kept / changed |
|---|---|---|---|---|
| 2026-11-22 | Kiên | Claude | Feasibility review, implementation plan draft, repo skeleton | Plan reviewed and edited by the team |
| 2026-11-25 | Kiên | Claude | Drafted pilot queries P11-P60 (W1-B1) from UIT terminology in official ctsv notices and common student shorthand; no real student posts were found online | Dev/pilot only, marked `llm-draft` in notes. Members must review, replace weak ones with real student questions, and verify the target posts after the crawl |
| 2026-11-27 | Huy (A) | Claude | W1-A5 text-layer detector (PyMuPDF) + offline tests | Reviewed and run locally; thresholds to be checked on real PDFs |
| 2026-11-27 | Huy (A) | Claude | W1-A3 HTML parser tuned to real ctsv post DOM, offline tests | Selectors checked by hand against one live post; reviewed and run locally |
| 2026-11-29 | bdgbao | Codex | Reviewed 90 pilot candidates; retained 60 and audited A/X evidence | Retained community and draft provenance, documented missing OCR. |
| 2026-11-29 | bdgbao | Codex | Proposed relevance grades for the pooled S0/S1 results and evaluated both runs on the 795-post snapshot. | Human review completed for all 44 proposed grades (P11: 12, P13: 19, P40: 13). Documents outside the pool remain unjudged. |
| 2026-11-30 | Kiên | Claude | Implemented S3/S4/S5, pooling tool, abbreviation expansion; graded 5 pilot queries by title for a smoke check (`experiments/results/w2_smoke.md`) | Smoke grades are not qrels and are not used for the report; the real judging is human |
| 2026-11-27 | Huy (A) | Claude | W2-A2 metadata regexes, PII masking; also W2-A3 corpus builder and W3-A1 metadata boost (separate PRs) | Regexes checked against sample titles only; to be re-checked on 50 real docs |
| 2026-12-06 | Huy (A) | Claude | W2-A finish: doc_date diagnosis and post-date fallback, text from image/docx/xlsx attachments, corpus stats and docs, draft reviews of PR #37/#5/#35/#36 | Numbers recomputed from the local corpus; code covered by tests; reviews are drafts to be read and posted by Huy |
| 2026-12-06 | bdgb | Codex | Drafted D001–D050 for dev and formatted one user-supplied test candidate. Reviewed dev queries against the 857-post W2 corpus, revised D044–D050, formatted 17 user-supplied test queries (T002–T018) and assigned provisional style labels. 
| 2026-12-07 | bdgb | Codex | Drafted 756 provisional relevance labels for 50 dev queries using the deduplicated top 10 of S0/S1/S2 on the W2 snapshot. All labels are reviewed by human, independent double judging and kappa are pending. |
| 2026-12-07 | Huy (A) | Claude | W2-A2 metadata fix: doc_number/doc_date/academic_year/batch_seq rules, regression tests, two new 50-doc samples (v3, v4) graded by Claude | Rules written from the 18 errors of the v2 hand check; measured on samples that exclude earlier ones; user to spot-check the graded sheets |
| 2026-12-09 | A | Claude | Third metadata round (4 v5 errors fixed in PR #39), hard hand-check samples v5/v6 graded by Claude, `boost.date_field` (PR #40), draft of the report Data section, known limitations | v6 not improved over v5 (26/30 strict); both samples graded by the same reader, not spot-checked by a person; no fourth round |
| 2026-12-10 | W4-A2 | Claude | Term ablation (issue #46): `terms()` modes and `BM25F(term=...)` option (default unchanged), `lumen.eval.term_ablation`, tests, results in experiments/results/w4_term_ablation.{md,json}, examples and limited conclusion written from the run output | All figures produced by running the script on the dev qrels (39 queries with relevant docs); pyvi installed locally for configs C/D; examples 2 and 3 picked by Claude from per-query ranks; not spot-checked by a person |
| 2026-12-10 | B | Codex | Implemented the shared standard Cranfield loader, export CLI and tests for #45 | Verified 1,400 documents, 225 queries and 1,837 judgments with ir_datasets 0.5.11. |
| 2026-12-12 | B | Codex | Implemented and tested the Cranfield metrics and ran S1 through S4 on all 225 queries for #45 | Verified the macro averages against the per-query JSON and the Markdown report. |
| 2026-12-14 | B | Codex | Checked the 26 attachment candidates for #62 against W2 and prepared evidence for #56. | Flagged a matching HTML answer for T120 and scope qualifications. Peer decisions remain pending. |
| 2026-12-12 | B | Codex | Prepared a peer review sheet with 133 synthetic candidates and 17 existing human or student questions. Some prompts were revised using W2 text. | Candidates only. Generated items are ineligible for the official test split under the current protocol. |
