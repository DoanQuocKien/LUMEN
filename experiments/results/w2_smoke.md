# W2 smoke check (30/11): S0-S5 and variants

**This is not a result.** 5 pilot queries (P01, P03, P11, P13, P40), graded by Claude alone, from titles only (not a team member, not
the judging protocol); pool = top 5 of S0-S5, grades 0/1/2 per
`docs/judging_guidelines.md`. Not in `qrels_dev.txt`. Scored at depth 5 because only top-5 documents were pooled;
a few top-5 documents of the variant runs were graded afterwards (all but one 0). The real numbers need the
team judging round (W2-B2); use `python -m lumen.eval.pool` to build the blind sheets and include every run below
in the pool, otherwise documents only the new runs retrieve count as non-relevant.

| run | what changed | nDCG@5 | P@5 | MRR |
|---|---|---|---|---|
| S0 | site replica | 0.28 | 0.28 | 0.30 |
| S1 | BM25 title+body | 0.64 | 0.56 | 0.87 |
| S2 | BM25F | 0.75 | 0.68 | 0.77 |
| S3 | LSI k=200 | 0.21 | 0.32 | 0.60 |
| S3 k=100 / k=856 | k sweep | 0.19 / 0.18 | 0.28 / 0.28 | 0.60 / 0.57 |
| S3 title x3, no attachment | document text | 0.24 | 0.36 | 0.70 |
| S3 same, k=100 | | 0.27 | 0.36 | 0.70 |
| S4 | bge-m3, no title prefix | 0.53 | 0.52 | 0.80 |
| S4 title prefix | title + ". " before each body window | 0.56 | 0.56 | 0.80 |
| S4 AITeamVN/Vietnamese_Embedding | model swap | 0.38 (lower bound, 6 ungraded) | 0.40 | 0.80 |
| S2 + abbreviation expansion | 96 corpus-learned abbreviations | 0.71 | 0.56 | 0.80 |
| S4 + abbreviation expansion | | 0.53 | 0.52 | 0.80 |
| **S5** | RRF(S2, S4), k=60 | **0.81** | **0.72** | **0.90** |

Readings (weak evidence, 5 queries):
- Fusion (S5) beats both of its inputs; keep RRF k=60, do not tune weights without qrels.
- LSI: removing truncation (k=856, nearly plain TF-IDF) does not help, so truncation is not the cause. Weighting the title and
  dropping attachment text helps a little. Report S3 as a negative result and keep it out of fusion.
- Title prefix for dense passages: small gain; abbreviation expansion: no gain for S4, a loss for S2 on these queries (not adopted).
- The Vietnamese fine-tune is clearly worse than bge-m3 here, matching VN-MTEB (34.18 vs 39.84 retrieval average).
- Not done: cross-encoder rerank of the S5 top 30-50 (bge-reranker-v2-m3). Next experiment once dev qrels exist.
