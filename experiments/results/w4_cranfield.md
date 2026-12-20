# W4-A1 · Standard Cranfield

[Cranfield](https://ir-datasets.com/cranfield.html) via ir_datasets 0.5.11. 1,400 documents, 225 queries, 1,837 judgments.

Run `python scripts/evaluate_cranfield.py` from the repository root after installing requirements.
All columns are arithmetic means over all queries. Grades 1–4 are relevant. Grade −1 and unjudged documents count as non-relevant. Empty denominators score zero. 0 queries have no positive judgment. F1 is computed per query before averaging.

## Full returned rankings

MAP, precision, recall and F1 use every returned document, with no cutoff or score filter.

| System | MAP | Precision | Recall | F1 | Mean returned | 11-point MAP | Mean scoring above zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | 0.274573 | 0.005269 | 0.995556 | 0.010451 | 1366.31 | 0.298426 | 1366.31 |
| S2 | 0.280406 | 0.005269 | 0.995556 | 0.010451 | 1366.31 | 0.304157 | 1366.31 |
| S3 | 0.326249 | 0.005117 | 1.000000 | 0.010154 | 1400.00 | 0.351120 | 1358.51 |
| S4 | 0.274680 | 0.005122 | 0.999739 | 0.010162 | 1398.00 | 0.293002 | 1398.00 |

## Supplementary thresholds and cutoffs

| System | Selection | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| S1 | score > 0 | 0.005269 | 0.995556 | 0.010451 |
| S1 | top10 | 0.226667 | 0.384234 | 0.258260 |
| S1 | top20 | 0.147778 | 0.478237 | 0.208990 |
| S1 | top50 | 0.078578 | 0.602372 | 0.132720 |
| S1 | top100 | 0.047200 | 0.696633 | 0.085974 |
| S2 | score > 0 | 0.005269 | 0.995556 | 0.010451 |
| S2 | top10 | 0.229333 | 0.391639 | 0.262202 |
| S2 | top20 | 0.152667 | 0.487497 | 0.215325 |
| S2 | top50 | 0.079289 | 0.606051 | 0.133875 |
| S2 | top100 | 0.047556 | 0.698492 | 0.086562 |
| S3 | score > 0 | 0.005292 | 0.998748 | 0.010496 |
| S3 | top10 | 0.255111 | 0.427509 | 0.289645 |
| S3 | top20 | 0.168667 | 0.534799 | 0.237496 |
| S3 | top50 | 0.088711 | 0.673338 | 0.149801 |
| S3 | top100 | 0.052267 | 0.768227 | 0.095177 |
| S4 | score > 0 | 0.005122 | 0.999739 | 0.010162 |
| S4 | top10 | 0.216000 | 0.361732 | 0.246060 |
| S4 | top20 | 0.151778 | 0.487478 | 0.214272 |
| S4 | top50 | 0.080178 | 0.616574 | 0.135327 |
| S4 | top100 | 0.048311 | 0.717285 | 0.087855 |

## Protocol and limitations

Each system receives the full corpus size as its depth. S1 and S2 return lexical matches only. S3 and S4 retain zero and negative scores for ranking. Ties use ascending string document ID. AP divides by all known relevant documents. Interpolated AP averages the best precision at or above each recall level from 0 to 1 in tenths, with zero for unreachable levels.

Positive-score sets use a strict threshold. Top-N sets take up to N results regardless of sign. Precision divides by the actual set size. Score scales differ across systems, so a positive cosine may select most of the corpus. These supplementary selections do not affect the full ranking metrics.

S1–S3 use LUMEN lowercase word tokens on English text without stopword removal. BM25F uses k1=1.2 and b=0.75 with title/body weights 1/1 (S1) and 3/1 (S2). S3 uses TF-IDF and 200 SVD components (seed 0). S4 uses the BGE-M3 tokenizer, a 512-token limit and maximum cosine over title and 200-word passages with 30-word overlap. Only title and abstract are indexed. See the JSON for versions and per-query scores.
