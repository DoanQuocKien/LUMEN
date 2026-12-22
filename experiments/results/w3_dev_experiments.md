# W3 dev experiments: S6 rerank, metadata boost, intent boost (2026-12-09)

Same setup as `w2_dev_table.md`: 50 dev queries, Bảo's `qrels_dev.txt`, 857-post corpus (older build: no merged OCR text,
no extracted metadata). Baseline S5 nDCG@10 = 0.5436. Paired randomization test against S5. Dev only, test untouched.

| Variant | nDCG@10 | vs S5 | p |
|---|---:|---:|---:|
| S6 replace, depth 50, 1500 chars (default) | 0.4558 | -0.088 | 0.100 |
| S6 replace, depth 20 | 0.4797 | -0.064 | 0.211 |
| S6 replace, 500 chars | 0.3933 | -0.150 | 0.003 |
| S6 replace, 2500 chars | 0.4623 | -0.081 | 0.117 |
| S6 RRF(S5, rerank), depth 50, 1500 chars | 0.5454 | +0.002 | 0.965 |
| S6 RRF(S5, rerank), 500 chars | 0.5020 | -0.042 | 0.272 |

Boost weight grid (recency, series number, year, half-life; 108 settings, base S5): the best setting is all weights 0
(= S5, 0.5436). On this corpus `meta` is empty, so only recency was exercised; redo on Hoàng's corpus with metadata.
Intent boost on S5 (weak topic labels, classifier trained on titles): best 0.5471 at w=0.002 (+0.004), inside noise.
Classifier: 5-fold CV macro-F1 0.87 against its own weak labels (circular); on the 39 dev queries with relevant docs the
predicted topic equals the majority topic of the relevant docs for 54%, mostly queries whose answers fall under the
regulations/forms rule and are predicted as "khac".

Provisional reading: S5 is kept as the demo configuration, not declared the best system (the paired S5 vs S2 test on these exact
rankings is pending, see `w2_dev_table.md`). In these runs no S6 variant showed a gain over S5. The boost sweeps used S5 as base and
empty metadata, so they say nothing about S7 with metadata or intent; that is #60. Run and input hashes were not recorded. Not explored: reranking
on passages (best MaxP passage instead of the post start), fine-tuning the reranker (W3-STR), re-pooling before concluding.
Caveat as before: qrels come from an earlier pool, so systems outside that pool are disadvantaged.
