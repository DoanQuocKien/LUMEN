# Judged coverage and S2 vs S4 on the main corpus (dev)

Corpus `data/processed/docs.jsonl` sha256 4c30bd38009fef59; qrels `data/eval/qrels_dev.txt` sha256 293a6d1abbf8988e; queries sha256 38f7a8aef53790bc.
Hashes are of the files as checked out on Windows (CRLF). 39 dev queries with at least one judged relevant post. URL-path ids in the qrels are mapped to doc_ids and duplicate posts counted once (`lumen.eval.term_ablation`).

S1 = BM25 on title + body, S2 = BM25F (both: folded syllables, stopwords kept); S4 = bge-m3, MaxP.

| system | nDCG@10 | judged share of top 10 | nDCG@10 on judged documents only |
|---|---|---|---|
| S1 | 0.5091 | 93.1% (363/390) | 0.5331 |
| S2 | 0.5079 | 49.0% (191/390) | 0.6680 |
| S4 | 0.4353 | 29.5% (115/390) | 0.7145 |

## S2 minus S4, nDCG@10

Mean difference +0.0726; 95% bootstrap CI of the per-query differences [-0.0236, +0.1723]; paired randomization p = 0.1634. S2 better on 20 queries, S4 on 13, tied on 6.
Computed with `bootstrap_ci` and `paired_randomization` from `lumen.eval.significance`, n = 10000, seed = 0.

Unjudged documents count as not relevant. The judged-only column drops them and tends to favour the system with more of them.

## Reproduce

Save the script below as `judged.py`, then run from the repository root with `PYTHONPATH=src python judged.py data/interim/dense` (the argument is the dense embedding cache; without a cache the passages are encoded first, which takes hours on CPU).

```python
import csv, hashlib, json, sys
from pathlib import Path
import yaml
from lumen.eval import metrics as M
from lumen.eval.run import read_qrels
from lumen.eval.significance import bootstrap_ci, paired_randomization
from lumen.eval.term_ablation import build_index, canon_qrels, collapse, url_key
from lumen.index.dense import Dense
from lumen.retrieve.systems import load_docs

dense_cache = sys.argv[1]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
cfg = yaml.safe_load(open("configs/default.yaml", encoding="utf-8"))
docs = load_docs(cfg)
dup = json.load(open("data/processed/dup_map.json", encoding="utf-8"))
qrels, missing = canon_qrels(read_qrels("data/eval/qrels_dev.txt"), {url_key(d["url"]): d["doc_id"] for d in docs}, dup)
assert not missing
queries = {r["qid"]: r["query"] for r in csv.DictReader(open("data/eval/queries_dev.tsv", encoding="utf-8", newline=""), delimiter="\t")}
qids = [q for q in queries if any(g > 0 for g in qrels.get(q, {}).values())]
s1, _ = build_index("S1", docs, cfg, "fold", False)
s2, _ = build_index("S2", docs, cfg, "fold", False)
c = cfg["dense"]
s4 = Dense(docs, c["model"], c["batch_size"], cache_dir=dense_cache, title_prefix=c.get("title_prefix", False))
res, per = {}, {}
for name, idx in (("S1", s1), ("S2", s2), ("S4", s4)):
    runs = {q: collapse(idx.search(queries[q], 100), dup) for q in qids}
    nd = [M.ndcg_at_k(runs[q], qrels[q], 10) for q in qids]
    cond = [M.ndcg_at_k([d for d in runs[q] if d in qrels[q]], qrels[q], 10) for q in qids]
    judged = sum(d in qrels[q] for q in qids for d in runs[q][:10])
    per[name] = dict(zip(qids, nd))
    res[name] = {"ndcg10": sum(nd) / len(nd), "judged_top10": judged / (10 * len(qids)), "judged_count": judged,
                 "condensed_ndcg10": sum(cond) / len(cond)}
a, b = [per["S2"][q] for q in qids], [per["S4"][q] for q in qids]
diff = [x - y for x, y in zip(a, b)]
lo, hi = bootstrap_ci(diff, n=10000, seed=0)
test = {"mean_diff": sum(diff) / len(diff), "ci95": [lo, hi], "p_randomization": paired_randomization(a, b, n=10000, seed=0),
        "s2_better": sum(x > y for x, y in zip(a, b)), "s4_better": sum(y > x for x, y in zip(a, b)),
        "tied": sum(x == y for x, y in zip(a, b)), "n": 10000, "seed": 0}
meta = {"docs_sha16": sha("data/processed/docs.jsonl"), "qrels_sha16": sha("data/eval/qrels_dev.txt"),
        "queries_sha16": sha("data/eval/queries_dev.tsv"), "n_queries": len(qids)}
print(json.dumps({**meta, "systems": res, "s2_minus_s4": test}, indent=1))
json.dump({**meta, "systems": res, "s2_minus_s4": test, "per_query_ndcg10": per},
          open("experiments/results/w4_judged_coverage.json", "w", encoding="utf-8", newline="\n"), indent=1)
```
