"""Grid search on DEV qrels only (plan §10): S2 (k1, b, title boost) and the metadata-boost weights.

  python -m lumen.eval.tune --what s2    --queries data/eval/queries_dev.tsv --qrels data/eval/qrels_dev.txt
  python -m lumen.eval.tune --what boost --queries ... --qrels ...        (base list = S6 by default, as S7 uses; --base S5 is faster)

Prints every grid point (mean nDCG@10) best first, and writes them to --out. It only chooses; copy the winner
into configs/default.yaml by hand, then freeze it. Never point --qrels at the test qrels.
"""
from __future__ import annotations

import argparse
import copy
import csv
import itertools
import json
import math
import re
from pathlib import Path

import yaml

from lumen.eval.run import METRICS, mean, read_qrels
from lumen.retrieve.systems import boost_params, boost_ranked, build, load_docs, load_queries, s6_scored_head


def grid(space: dict[str, list], score) -> list[tuple[float, dict]]:
    """score(params) -> float for every combination of `space`, best first (ties keep grid order)."""
    keys = list(space)
    res = [(score(dict(zip(keys, vals))), dict(zip(keys, vals))) for vals in itertools.product(*space.values())]
    return sorted(res, key=lambda r: -r[0])


def mean_ndcg(search, queries, qrels, k=100) -> float:
    qs = [(qid, q) for qid, q in queries if qid in qrels]
    if not qs:
        raise SystemExit("no judged query: nothing to tune on")
    m = mean([METRICS["ndcg@10"]([d for d, _ in search(q, k)], qrels[qid]) for qid, q in qs])
    if not math.isfinite(m):
        raise SystemExit(f"non-finite nDCG@10 ({m}): check queries, qrels and corpus ids")
    return m


def check_inputs(queries, qrels, doc_ids) -> list:
    """Judged dev queries only; refuse test query ids, an empty overlap, and any judged doc id missing from the corpus."""
    judged = [(qid, q) for qid, q in queries if qid in qrels]
    if not judged:
        raise SystemExit("no query is both in --queries and --qrels: nothing to tune on")
    test = [qid for qid, _ in judged if re.match(r"^T\d", qid)]
    if test:
        raise SystemExit(f"refusing to tune on test query ids: {test[:5]}")
    missing = {qid: sorted(set(qrels[qid]) - doc_ids) for qid, _ in judged}
    missing = {qid: ids for qid, ids in missing.items() if ids}
    if missing:
        detail = "\n".join(f"  {qid}: {len(ids)} of {len(qrels[qid])} missing, e.g. {ids[0]}" for qid, ids in missing.items())
        raise SystemExit(f"judged doc ids not in the corpus for {len(missing)} queries; map the ids first (lumen.eval.corpus_map):\n{detail}")
    return judged


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", required=True, choices=["s2", "boost"])
    ap.add_argument("--queries", required=True)
    ap.add_argument("--qrels", required=True)
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("--base", default="S6", choices=["S5", "S6"], help="first-stage list the boost is tuned on")
    ap.add_argument("--out", default="experiments/results/tune.json")
    a = ap.parse_args(argv)
    if "test" in Path(a.qrels).name:
        raise SystemExit("refusing to tune on test qrels")
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    docs, queries, qrels = load_docs(cfg), load_queries(a.queries), read_qrels(a.qrels)
    queries = check_inputs(queries, qrels, {d["doc_id"] for d in docs})   # before any model is loaded
    if a.what == "s2":
        space = {"k1": [0.9, 1.2, 1.5, 2.0], "b": [0.5, 0.75, 0.9], "title": [1.0, 2.0, 3.0, 5.0]}

        def score(p):
            c = copy.deepcopy(cfg)
            c["bm25"].update(k1=p["k1"], b=p["b"])
            c["bm25"]["field_boost"]["title"] = p["title"]
            return mean_ndcg(build("S2", docs, c), queries, qrels)
    else:
        by_id, s5 = {d["doc_id"]: d for d in docs}, build(a.base, docs, cfg)
        serving = boost_params(cfg)   # date_field, today and the other settings exactly as S7 serves them; the grid overrides four keys
        head = s6_scored_head(cfg) if a.base == "S6" else None
        base = {qid: (q, s5(q, 100)) for qid, q in queries if qid in qrels}  # searched once, boost re-applied
        space = {"w_recency": [0, 0.05, 0.1, 0.2], "w_seq": [0, 0.15, 0.3], "w_year": [0, 0.15, 0.3],
                 "half_life_days": [180, 365, 730]}

        def score(p):
            m = mean([METRICS["ndcg@10"]([d for d, _ in boost_ranked(r, by_id, q, {**serving, **p}, head)], qrels[qid])
                      for qid, (q, r) in base.items()])
            if not math.isfinite(m):
                raise SystemExit(f"non-finite nDCG@10 for {p}")
            return m
    res = grid(space, score)
    for s, p in res[:15]:
        print(f"{s:.4f}  {p}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps([{"ndcg@10": s, **p} for s, p in res], indent=1, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
