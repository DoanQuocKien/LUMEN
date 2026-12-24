# W2 dev: effect of the BM25F title weight alone

S1 and S2 differ in two ways: S2 also indexes attachment text, and it weights the title 3 instead of 1. This table changes only the title weight. Both runs index title, body and attachment text (k1 = 1.2, b = 0.75).

| S2 title weight | nDCG@10 | Judged in top 10 |
|---|---:|---:|
| 1 | 0.4414 | 490/500 |
| 3 (default) | 0.4762 | 500/500 |

Difference **+0.0348**, 95% paired bootstrap CI [+0.0158, +0.0568], two-sided paired randomization p = 0.0005 (10,000 draws, seed 0, unadjusted). Weight 3 is better on 17 queries, worse on 4 and tied on 29. The 10 unjudged results in the weight-1 run count as non-relevant, so its score may be slightly low.

For comparison, S1 (title and body, no attachment text) scores 0.3789, so S2 − S1 = +0.0972 mixes both changes.

Inputs: 50 adjudicated dev queries and 1,135 judgments in `data/eval/w2_dev_adjudicated/`, W2 snapshot `docs.jsonl` (sha256 `2c22fdd0138e946c…`, 857 posts). Commands, with the title weight set to 1 and then 3:

```sh
python -m lumen.retrieve.systems --system S2 --tag t1 --queries data/eval/w2_dev_adjudicated/queries_dev.tsv --set paths.docs=PATH_TO_W2_DOCS --set bm25.field_boost.title=1
python -m lumen.eval.run --run S2-t3.trec --baseline S2-t1.trec --qrels data/eval/w2_dev_adjudicated/qrels_dev.txt
```

`lumen.eval.run` prints the difference and p. The interval is `lumen.eval.significance.bootstrap_ci` on the per-query differences.
