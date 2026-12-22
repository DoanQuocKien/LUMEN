# W2 milestone: S0–S5 on the dev set (50 queries, 2026-12-09)

Queries `data/eval/queries_dev.tsv`, qrels `data/eval/qrels_dev.txt` (Bảo). Corpus: 857 posts (older build, no merged OCR text of
scanned PDFs). Default parameters, no tuning. Bootstrap 95% CI on nDCG@10 (10,000 resamples).

| System | nDCG@10 | 95% CI | MRR@10 | P@5 | Recall@10 | Recall@100 | MAP |
|---|---:|---|---:|---:|---:|---:|---:|
| S0 site-style Boolean AND | 0.1150 | 0.054–0.185 | 0.1450 | 0.0760 | 0.1315 | 0.1575 | 0.0866 |
| S1 BM25 (title+body) | 0.4013 | 0.303–0.502 | 0.4626 | 0.2720 | 0.4896 | 0.5930 | 0.3491 |
| S2 BM25F | 0.5227 | 0.424–0.620 | 0.5674 | 0.3040 | 0.6659 | 0.7800 | 0.4729 |
| S3 LSI (k=200) | 0.2647 | 0.179–0.355 | 0.3499 | 0.1880 | 0.3523 | 0.7255 | 0.2622 |
| S4 dense bge-m3 (MaxP) | 0.3625 | 0.258–0.473 | 0.3950 | 0.2240 | 0.4307 | 0.6660 | 0.3288 |
| S5 RRF(S2, S4), k=60 | 0.5436 | 0.431–0.654 | 0.6056 | 0.3360 | 0.6117 | 0.7800 | 0.5286 |

S2 grid (k1 × b × title boost, 48 settings): best 0.5417 at k1 1.5, b 0.75, title 5; the default (1.2, 0.75, 3) gives 0.5227.
The 0.02 gap is inside the CI width (about 0.2), so the defaults stay. Full grid: `tune_s2_dev.json`.

Read with care:
- Provisional: S5 has the highest mean here, but no paired S5 vs S2 test has been run on these exact rankings, and overlapping
  marginal CIs do not answer that question. S5 is kept provisionally for the demo until the paired comparison and #60 are done.
- Run and input hashes were not recorded for this table. A later W2 reconstruction gave S2/S5 = 0.5281/0.5499 instead of
  0.5227/0.5436, so do not mix these numbers with the fixed W2 rankings (`docs/report_evaluation_section.md`).
- The qrels were judged from a pool of earlier runs; documents no judged run retrieved count as non-relevant, which can
  penalise S3/S4/S5 and any system not in the pool (a pooling bias). Re-pool with the S2–S5 runs before trusting the S4 vs S2 order.
- 7 of 50 queries are X (no answer in the corpus) and score 0 for every system by construction.
- The smoke note (`w2_smoke.md`, 5 hand-graded queries) ranked S4 above S1 and S5 best; this table has the same order of means (S5 > S2 > S1).
