# UIT W2 · S3, S5 and S6 on the adjudicated development set

We ran S3 (LSI), S5 (RRF of S2 and S4) and S6 (bge-reranker-v2-m3, replace mode at depth 50) on the same 857-post W2 snapshot (`docs.jsonl` before OCR merge), the same 50 adjudicated development queries (`D040_v2`, `D048_v3`) and the same 1,135 adjudicated judgments used for [S0, S1, S2 and S4](w4_dev_adjudicated.md) and [paired S7](w4_s7_intent/report.md).

None of S3, S5 or S6 contributed to the original top-ten judging pool (`S0, S1, S2, S4`). Unjudged documents score zero, so top-ten judged coverage (`judged@10`) is reported alongside every system.

## Overall metrics (50 queries)

| System | nDCG@10 (95% CI) | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) | Direct at 1 | Direct by 10 | Judged@10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S3 LSI | 0.3123 [0.2281, 0.4010] | 0.4954 | 0.2720 | 0.3516 | 0.7079 | 0.3120 | 7/26 | 14/26 | 242/500 |
| S5 RRF (Hybrid) | **0.5443** [0.4442, 0.6424] | **0.6340** | **0.4160** | **0.5928** | **0.8000** | **0.4979** | **15/26** | **24/26** | 410/500 |
| S6 Rerank (depth 50) | 0.4872 [0.3895, 0.5810] | 0.6052 | 0.3880 | 0.5043 | **0.8000** | 0.4396 | 13/26 | **24/26** | 328/500 |

For context on the same 50 queries and 1,135 judgments: S2 BM25F reached nDCG@10 0.4762 (Direct by 10: 25/26, judged@10: 500/500), S4 Dense reached 0.4486 (22/26, 500/500), S7 OFF reached 0.4764 (23/26, 334/500) and S7 ON reached 0.4836 (23/26, 332/500).

## Mean metrics by query style

| Style | n | System | nDCG@10 | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| K | 8 | S3 | 0.2481 | 0.3438 | 0.3250 | 0.2608 | 0.7321 | 0.2769 |
| K | 8 | S5 | 0.7673 | 0.8750 | 0.7500 | 0.7323 | 0.8750 | 0.7232 |
| K | 8 | S6 | 0.5389 | 0.7500 | 0.4750 | 0.4467 | 0.8750 | 0.4976 |
| Q | 10 | S3 | 0.3743 | 0.6833 | 0.3800 | 0.4133 | 0.8622 | 0.3872 |
| Q | 10 | S5 | 0.6624 | 0.8000 | 0.5800 | 0.7789 | 1.0000 | 0.6724 |
| Q | 10 | S6 | 0.6160 | 0.8033 | 0.5400 | 0.5633 | 1.0000 | 0.5611 |
| N | 10 | S3 | 0.2313 | 0.3643 | 0.1200 | 0.3267 | 0.7750 | 0.2166 |
| N | 10 | S5 | 0.3300 | 0.3869 | 0.1400 | 0.4767 | 0.9000 | 0.2897 |
| N | 10 | S6 | 0.4476 | 0.4917 | 0.2600 | 0.5633 | 0.9000 | 0.3641 |
| T | 9 | S3 | 0.5043 | 0.8056 | 0.4000 | 0.5451 | 0.8889 | 0.4899 |
| T | 9 | S5 | 0.6882 | 0.7593 | 0.4667 | 0.7648 | 0.8889 | 0.6092 |
| T | 9 | S6 | 0.6363 | 0.7196 | 0.4667 | 0.6656 | 0.8889 | 0.5652 |
| A | 6 | S3 | 0.5055 | 0.7153 | 0.4000 | 0.5311 | 0.8611 | 0.4896 |
| A | 6 | S5 | 0.8265 | 1.0000 | 0.5667 | 0.7237 | 1.0000 | 0.6677 |
| A | 6 | S6 | 0.6142 | 0.8056 | 0.5667 | 0.7308 | 1.0000 | 0.6103 |
| X | 7 | S3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| X | 7 | S5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| X | 7 | S6 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

## Paired nDCG@10 comparisons (10,000 draws, seed 0, unadjusted p)

| Comparison | Mean difference | 95% bootstrap CI | p |
|---|---:|---:|---:|
| S5 minus S2 | +0.06811 | [+0.00141, +0.13551] | 0.05639 |
| S5 minus S4 | +0.09566 | [+0.03751, +0.15609] | 0.00370 |
| S6 minus S5 | -0.05714 | [-0.12979, +0.01595] | 0.13669 |
| S7 OFF minus S6 | -0.01078 | [-0.02960, +0.00625] | 0.26827 |
| S7 ON minus S5 | -0.06070 | [-0.13227, +0.01024] | 0.10209 |
| S7 ON minus S2 | +0.00741 | [-0.05967, +0.07566] | 0.83292 |

S5 beats S4 significantly (`p = 0.00370`) and sits above S2 (`+0.06811`, `p = 0.05639`) despite lower top-ten judged coverage (`410/500` vs `500/500`). S6 drops below S5 (`-0.05714`, `p = 0.13669`) as its judged coverage falls from `410/500` to `328/500` when promoting unjudged candidates from ranks 11–50; note that S6 still raises informal queries (`N`) from `0.3300` to `0.4476`. Re-pooling top-ten hits of S5, S6 and S7 is required before concluding between them.

## Inputs and run hashes (SHA-256)

- W2 `docs.jsonl`: `2c22fdd0138e946c156bc4dc7bcd1acf981d64ab9e2f86faf0d04e8839b50f4b`
- `queries_dev.tsv`: `2520be49ccfd90d576409d80ce0d5c163c570761ca9a20ef42a4cf87290fa89d`
- `qrels_dev.txt`: `100de419067c5b97983bdca35e59f9b17b2de6ff83eb2e5e483d5fc4f5880663`
- S3 run (`S3-w2adj_20261224-093620.trec`, k=200): `2a60f72850adb0e9a16f7e5b2df02765979f2ddb2b9463395ce1e7a85b58df1f`
- S5 run (`S5-w2adj_20261224-093800.trec`, RRF k=60, BGE-M3 `5617a9f`): `00afe7ed947afd39ab8f6a9be83b4ac65a8c880b3a8cab04d022b193801fb286`
- S6 run (`S6-w2adj_20261224-093852.trec`, bge-reranker-v2-m3 `953dc6f`, depth 50, 1500 chars): `710a97d8aeb05529fe92df703aa84b72601ef3b513187fd7ad626a07c4cdd4bf`
