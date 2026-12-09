# W1-B2 pilot evaluation

Corpus: 795 posts, SHA-256 `d1f67c023bb4343e712fe84b7e3cf26ac4bd11e79f1498b637052bb43b8a1ec9`.
S0 and S1 used the default configuration and retrieval depth 100.
For P11, P13 and P40, the union of both top-10 lists was graded once per
query and document. Codex proposed the initial grades. Human review covered
all 44 query–document pairs: 12 for P11, 19 for P13 and 13 for P40. Grades 1 and 2
count as relevant for binary metrics. Documents outside the pool have no
judgment, so recall and MAP refer to the known relevant documents.

All 36 per-query scores (six metrics, three queries, two runs) matched
ranx at absolute tolerance 1e-8 using the TREC rank order and
`ndcg_burges@10` for exponential gain. The seven existing metric and
evaluation tests passed with `NUMBA_DISABLE_JIT=1`.

| Run | Queries | nDCG@10 | MRR@10 | P@5 | Recall@10 | Recall@100 | MAP |
|---|---:|---:|---:|---:|---:|---:|---:|
| S0 | 3 | 0.4300 | 0.5000 | 0.4667 | 0.5788 | 0.7788 | 0.3787 |
| S1 | 3 | 0.7877 | 1.0000 | 0.8667 | 0.9061 | 1.0000 | 0.9217 |

The paired randomization test on nDCG@10 gave a mean difference of +0.3578
and p = 0.2448. These three queries exercise the CLI and the K/T style
breakdown. They do not establish a general ranking advantage.

From the repository root with the project installed (or `PYTHONPATH=src`):

```text
python -m lumen.retrieve.systems --system S0 --queries data/eval/queries_pilot.tsv
python -m lumen.retrieve.systems --system S1 --queries data/eval/queries_pilot.tsv
python -m lumen.eval.run --run experiments/runs/S1_20261129-1623.trec --baseline experiments/runs/S0_20261129-1623.trec --qrels data/eval/qrels_pilot.txt --queries data/eval/queries_pilot.tsv
```

For newly generated runs, substitute the timestamped paths printed by the
first two commands.
