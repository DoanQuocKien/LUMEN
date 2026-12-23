# W2 dev · S7 intent ablation

**Intent Boost raised mean nDCG@10 from 0.4764 to 0.4836.** The 95% paired interval includes zero (p = 0.18268). Four queries improved, one declined and 45 tied. Both runs retrieved a direct answer in the top ten for 23 of 26 queries with a known direct answer.

We ran the full S6 cross-encoder on the first 50 candidates for each of the 50 W2 dev queries. Both variants returned the same 100 candidates per query. We kept metadata scoring fixed and changed only the intent weight from 0 to 0.1 with a minimum margin of 0.3. See the [model hashes and timing protocol](../../../docs/paired_and_blind_evaluation.md#recorded-w2-run-on-2026-12-22).

## Which rankings changed?

The classifier trained on weak labels from all 857 titles. For 17 queries the predicted topic was specific enough to pass both gates and at least one candidate matched. All 17 changed order within the first 50. Nine changed the ordered top ten, including eight that changed its membership. Only five changed nDCG@10.

- D036 asked about the response deadline for a provisional scholarship list. The classifier predicted `hoc_bong`. A grade-2 answer moved from second to first. The gain of 0.32437 accounts for about 90% of the net gain across 50 queries.
- D007 asked how to request a transcript. With the predicted topic `quy_che`, the direct answer stayed first. A grade-1 hit fell from rank 6 to 21 and a different grade-1 hit entered the top ten at rank 8. nDCG@10 fell by 0.00823.

## Retrieval by query style

![Paired means](styles.png)

| Scope | n | System | ndcg@10 | mrr@10 | p@5 | recall@10 | recall@100 | map | judged@10 | judged@100 | direct@10 | no_answer |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| All | 50 | without intent | 0.4764 | 0.5933 | 0.3680 | 0.4924 | 0.8000 | 0.4129 | 334/500 | 1107/5000 | 23/26 | 24 |
| All | 50 | with intent | 0.4836 | 0.6033 | 0.3760 | 0.4974 | 0.8000 | 0.4234 | 332/500 | 1107/5000 | 23/26 | 24 |
| style A | 6 | without intent | 0.5455 | 0.8056 | 0.5000 | 0.6045 | 1.0000 | 0.5453 | 43/60 | 134/600 | 4/5 | 1 |
| style A | 6 | with intent | 0.5471 | 0.8056 | 0.5333 | 0.6045 | 1.0000 | 0.5539 | 42/60 | 134/600 | 4/5 | 1 |
| style K | 8 | without intent | 0.5385 | 0.7500 | 0.4750 | 0.4467 | 0.8750 | 0.4843 | 60/80 | 196/800 | 5/6 | 2 |
| style K | 8 | with intent | 0.5410 | 0.7500 | 0.4750 | 0.4467 | 0.8750 | 0.5134 | 57/80 | 196/800 | 5/6 | 2 |
| style N | 10 | without intent | 0.4699 | 0.5083 | 0.2600 | 0.6083 | 0.9000 | 0.3633 | 64/100 | 221/1000 | 3/3 | 7 |
| style N | 10 | with intent | 0.4699 | 0.5083 | 0.2600 | 0.6083 | 0.9000 | 0.3633 | 64/100 | 221/1000 | 3/3 | 7 |
| style Q | 10 | without intent | 0.5935 | 0.7583 | 0.5400 | 0.5344 | 1.0000 | 0.5177 | 66/100 | 215/1000 | 5/6 | 4 |
| style Q | 10 | with intent | 0.5941 | 0.7583 | 0.5400 | 0.5344 | 1.0000 | 0.5215 | 66/100 | 215/1000 | 5/6 | 4 |
| style T | 9 | without intent | 0.6227 | 0.6852 | 0.4000 | 0.6656 | 0.8889 | 0.5212 | 64/90 | 170/900 | 6/6 | 3 |
| style T | 9 | with intent | 0.6587 | 0.7407 | 0.4222 | 0.6934 | 0.8889 | 0.5433 | 66/90 | 170/900 | 6/6 | 3 |
| style X | 7 | without intent | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 37/70 | 171/700 | 0/0 | 7 |
| style X | 7 | with intent | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 37/70 | 171/700 | 0/0 | 7 |

MAP uses depth 100. Unjudged hits score zero. Coverage counts judged / returned hits.
Direct hits use queries with a known grade 2. no_answer counts pools without a grade 2.

## Paired nDCG@10 across all queries

Paired bootstrap and two-sided randomization use 10,000 draws with seed 0. P-values are unadjusted.

| Comparison | Mean difference | 95% CI | p |
|---|---|---|---|
| with intent minus without intent | +0.00722 | [-0.00009, +0.02101] | 0.18268 |

## Changes by scope

| Scope | ndcg@10 | mrr@10 | p@5 | recall@10 | recall@100 | map | Better | Tied | Worse |
|---|---|---|---|---|---|---|---|---|---|
| All | +0.00722 | +0.01000 | +0.00800 | +0.00500 | +0.00000 | +0.01044 | 4 | 45 | 1 |
| style A | +0.00165 | +0.00000 | +0.03333 | +0.00000 | +0.00000 | +0.00863 | 1 | 5 | 0 |
| style K | +0.00258 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | +0.02914 | 1 | 6 | 1 |
| style N | +0.00000 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | 0 | 10 | 0 |
| style Q | +0.00061 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | +0.00380 | 1 | 9 | 0 |
| style T | +0.03604 | +0.05556 | +0.02222 | +0.02778 | +0.00000 | +0.02214 | 1 | 8 | 0 |
| style X | +0.00000 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | 0 | 7 | 0 |

Counts use nDCG@10 with tie tolerance 1e-12.

## Latency in milliseconds

The median changed from 3,762.948 ms to 3,759.729 ms. Mean and nearest-rank p95 increased. The first query took 4,207.813 ms OFF and 5,990.369 ms ON. We kept both observations. One sequential run per setting without warm-up cannot isolate the cost of classification. See [all 50 paired timings](latency.tsv).

| Scope | Statistic | Off | On | On minus off |
|---|---|---|---|---|
| All | mean | 3765.353 | 3824.404 | +59.050 |
| All | p95 | 4003.711 | 4372.188 | +368.477 |
| style A | mean | 3733.964 | 3707.654 | -26.310 |
| style A | p95 | 3860.261 | 3792.092 | -68.169 |
| style K | mean | 3762.327 | 3966.622 | +204.294 |
| style K | p95 | 4207.813 | 5990.369 | +1782.556 |
| style N | mean | 3766.150 | 3862.369 | +96.219 |
| style N | p95 | 3889.762 | 4419.705 | +529.943 |
| style Q | mean | 3766.774 | 3744.574 | -22.200 |
| style Q | p95 | 3941.910 | 3966.121 | +24.211 |
| style T | mean | 3655.785 | 3784.609 | +128.824 |
| style T | p95 | 3912.138 | 4372.188 | +460.050 |
| style X | mean | 3933.423 | 3872.912 | -60.511 |
| style X | p95 | 4120.552 | 3949.424 | -171.128 |

## Queries ordered by nDCG@10 change

| QID | Style | Off | On | Change | Time change (ms) |
|---|---|---|---|---|---|
| D036 | T | 0.48410 | 0.80846 | +0.32437 | -55.715 |
| D004 | K | 0.59526 | 0.62411 | +0.02884 | -23.118 |
| D043 | A | 0.53693 | 0.54681 | +0.00988 | -118.250 |
| D018 | Q | 0.25306 | 0.25912 | +0.00606 | -44.288 |
| D001 | K | 0.39131 | 0.39131 | +0.00000 | +1782.556 |
| D002 | K | 0.00000 | 0.00000 | +0.00000 | +34.319 |
| D003 | K | 0.86568 | 0.86568 | +0.00000 | +127.693 |
| D005 | K | 0.00000 | 0.00000 | +0.00000 | -83.294 |
| D006 | K | 0.80605 | 0.80605 | +0.00000 | -114.378 |
| D008 | K | 0.97117 | 0.97117 | +0.00000 | -34.809 |
| D009 | Q | 0.84128 | 0.84128 | +0.00000 | +67.291 |
| D010 | Q | 0.37575 | 0.37575 | +0.00000 | +11.755 |
| D011 | Q | 0.75853 | 0.75853 | +0.00000 | -16.555 |
| D012 | Q | 0.91183 | 0.91183 | +0.00000 | -47.685 |
| D013 | Q | 0.82623 | 0.82623 | +0.00000 | -177.665 |
| D014 | Q | 0.58166 | 0.58166 | +0.00000 | -49.886 |
| D015 | Q | 0.38685 | 0.38685 | +0.00000 | -44.464 |
| D016 | Q | 0.37995 | 0.37995 | +0.00000 | -81.356 |
| D017 | Q | 0.62005 | 0.62005 | +0.00000 | +160.848 |
| D019 | N | 0.00000 | 0.00000 | +0.00000 | -98.210 |
| D020 | N | 0.81587 | 0.81587 | +0.00000 | +8.760 |
| D021 | N | 0.70035 | 0.70035 | +0.00000 | -5.658 |
| D022 | N | 0.00000 | 0.00000 | +0.00000 | -0.682 |
| D023 | N | 0.52130 | 0.52130 | +0.00000 | +7.877 |
| D024 | N | 0.47762 | 0.47762 | +0.00000 | +223.789 |
| D025 | N | 0.50181 | 0.50181 | +0.00000 | +52.449 |
| D026 | N | 0.55183 | 0.55183 | +0.00000 | +38.570 |
| D027 | N | 1.00000 | 1.00000 | +0.00000 | +59.452 |
| D028 | N | 0.13032 | 0.13032 | +0.00000 | +675.840 |
| D029 | T | 0.00000 | 0.00000 | +0.00000 | +675.462 |
| D030 | T | 0.85140 | 0.85140 | +0.00000 | +342.526 |
| D031 | T | 0.80017 | 0.80017 | +0.00000 | +108.015 |
| D032 | T | 0.24556 | 0.24556 | +0.00000 | -0.059 |
| D033 | T | 0.83578 | 0.83578 | +0.00000 | +83.513 |
| D034 | T | 0.50287 | 0.50287 | +0.00000 | +9.291 |
| D035 | T | 0.93278 | 0.93278 | +0.00000 | -20.153 |
| D037 | A | 0.72623 | 0.72623 | +0.00000 | +23.356 |
| D038 | A | 0.68849 | 0.68849 | +0.00000 | +3.619 |
| D039 | A | 0.54072 | 0.54072 | +0.00000 | -12.333 |
| D040_v2 | T | 0.95152 | 0.95152 | +0.00000 | +16.535 |
| D041 | A | 0.38560 | 0.38560 | +0.00000 | -51.702 |
| D042 | A | 0.39481 | 0.39481 | +0.00000 | -2.548 |
| D044 | X | 0.00000 | 0.00000 | +0.00000 | -25.601 |
| D045 | X | 0.00000 | 0.00000 | +0.00000 | -19.899 |
| D046 | X | 0.00000 | 0.00000 | +0.00000 | +10.865 |
| D047 | X | 0.00000 | 0.00000 | +0.00000 | +43.741 |
| D048_v3 | X | 0.00000 | 0.00000 | +0.00000 | -228.731 |
| D049 | X | 0.00000 | 0.00000 | +0.00000 | -122.743 |
| D050 | X | 0.00000 | 0.00000 | +0.00000 | -81.207 |
| D007 | K | 0.67823 | 0.67000 | -0.00823 | -54.614 |

## Inputs (SHA-256)

- off (S7-off_20261222-171018.trec) `250e05e0942da09d2e9b55dcc120b264745aab865462e688c171aa3e6f58f51b`
- on (S7-on_20261222-171416.trec) `6b6efd8fefe474275851c9f10acf8fbcbf888a557846d1d05ed7696b2e3a5bd8`
- off_ms (S7-off_20261222-171018.ms.json) `d7e2f86fc8ead55380aedc3193145b15a7b1a571aed5ae9b0e4e1a149bc31bdf`
- on_ms (S7-on_20261222-171416.ms.json) `327c00aee4d569d2a27f8bbcaa63555e5d8553f33e36db2addc1c40e2bda36ef`
- off config (S7-off_20261222-171018.json) `29b9534cc04cfc3b4d0d8030d26c26788069e3abe3022831be96c22bcba5fff8`
- on config (S7-on_20261222-171416.json) `cd80025bedbeffc79f3da0ce53093e6da116713e2dd87ebb201a6ff2e5d9edad`
- queries (queries_dev.tsv) `2520be49ccfd90d576409d80ce0d5c163c570761ca9a20ef42a4cf87290fa89d`
- qrels (qrels_dev.txt) `100de419067c5b97983bdca35e59f9b17b2de6ff83eb2e5e483d5fc4f5880663`
