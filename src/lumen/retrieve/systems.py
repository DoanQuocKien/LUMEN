"""Build retrieval systems and write TREC runs. S7 also writes per-query latency in .ms.json.

Usage: python -m lumen.retrieve.systems --system S1 --queries data/eval/queries_pilot.tsv
Corpus: data/processed/docs.jsonl if it exists, else the title-only listing index (W1 fallback).
"""
import argparse
import csv
import datetime as dt
import json
import time
from contextlib import ExitStack
from itertools import count
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from lumen.index.bm25 import BM25F
from lumen.index.boolean import BooleanIndex
from lumen.index.dense import Dense
from lumen.index.lsi import LSI
from lumen.retrieve.fusion import rrf
from lumen.text import abbrev


def load_docs(cfg) -> list[dict]:
    p = cfg["paths"]
    if Path(p["docs"]).exists():
        with open(p["docs"], encoding="utf-8") as f:
            docs = [json.loads(line) for line in f]
        for d in docs:
            d["attachment"] = " ".join(a.get("text") or "" for a in d.get("attachments", []))
        return docs
    with open(p["listing_index"], encoding="utf-8", newline="") as f:
        return [{"doc_id": urlsplit(r["url"]).path.strip("/"), "title": r["title"],
                 "date": r["date"], "body": ""} for r in csv.DictReader(f)]


def load_queries(path) -> list[tuple[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return [(r["qid"], r["query"]) for r in csv.DictReader(f, delimiter="\t")]


def boost_params(cfg) -> dict:
    """cfg['boost'] with `today` parsed: a fixed date keeps recency (and every frozen result) independent of the run date."""
    b = dict(cfg.get("boost", {}))
    if b.get("today"):
        b["today"] = dt.date.fromisoformat(str(b["today"]))
    else:
        b.pop("today", None)
    return b


def build(system: str, docs, cfg):
    """Return search(query, k) -> list of (doc_id, score)."""
    if system in ("S0", "S0s"):
        idx = BooleanIndex(docs)
        stop = system == "S0s"
        return lambda q, k: [(d, float(k - i)) for i, d in enumerate(idx.search(q, stop=stop, k=k))]
    c = cfg["bm25"]
    if system == "S1":
        idx = BM25F(docs, {"title": 1.0, "body": 1.0}, c["k1"], c["b"])
    elif system == "S2":
        idx = BM25F(docs, c["field_boost"], c["k1"], c["b"])
    elif system == "S3":
        c3 = cfg["lsi"]
        idx = LSI(docs, c3["n_components"], title_weight=c3.get("title_weight", 1), attachment=c3.get("attachment", True))
    elif system == "S4":
        c4 = cfg["dense"]
        idx = Dense(docs, c4["model"], c4["batch_size"], title_prefix=c4.get("title_prefix", False))
    elif system == "S5":
        s2, s4 = build("S2", docs, cfg), build("S4", docs, cfg)
        f = cfg["fusion"]
        return lambda q, k: rrf([s2(q, 100), s4(q, 100)], f["rrf_k"], top=k)
    elif system == "S6":
        from lumen.retrieve.rerank import Reranker, effective
        s5, r = build("S5", docs, cfg), effective(cfg)
        rr = Reranker(docs, r["model"], r["depth"], r["max_len"], r["chars"], r["short_body"])
        if r.get("mode", "replace") == "rrf":  # keep the first-stage rank in the vote: a weak reranker cannot demote it alone
            def search(q, k):
                base = s5(q, max(k, r["depth"]))
                return rrf([base, rr.rerank(q, base)], cfg["fusion"]["rrf_k"], top=k)
            return search
        return lambda q, k: rr.rerank(q, s5(q, max(k, r["depth"])))[:k]
    elif system == "S7":
        from lumen.classify.intent import IntentClassifier, intent_boost, weak_label

        s6, by_id = build("S6", docs, cfg), {d["doc_id"]: d for d in docs}
        head = s6_scored_head(cfg)
        params = cfg.get("intent", {})
        classifier = IntentClassifier([d["title"] for d in docs]) if params.get("w", 0) else None
        if classifier is not None:
            labels = {d["doc_id"]: weak_label(d["title"]) for d in docs}

        def search_with_intent(q, k):
            ranked = boost_ranked(s6(q, max(k, 100)), by_id, q, boost_params(cfg), head)
            if classifier is not None:
                # Only scored candidates compete for the cutoff. Keep S6's placeholder tail intact.
                ranked[:head] = intent_boost(ranked[:head], labels, *classifier.predict(q), **params)
            return ranked[:k]

        return search_with_intent
    else:
        raise ValueError(f"{system} is not implemented yet")
    return idx.search


def s6_scored_head(cfg) -> int | None:
    """How many leading S6 results carry real scores. In replace mode the tail below `depth` has artificial
    placeholder scores (rerank.py), which must not enter min-max normalisation; RRF and depth zero retain scores for all items."""
    from lumen.retrieve.rerank import effective
    r = effective(cfg)
    return None if r.get("mode", "replace") == "rrf" or r["depth"] == 0 else r["depth"]


def boost_ranked(ranked, by_id, query, params: dict, head: int | None = None):
    """Metadata boost on the first `head` items (all when None); the rest keep their order below every boosted score."""
    from lumen.retrieve.boost import apply_metadata_boost
    if head is None or head >= len(ranked):
        return apply_metadata_boost(ranked, by_id, query, **params)
    top = apply_metadata_boost(ranked[:head], by_id, query, **params)
    floor = (top[-1][1] if top else 0.0) - 1.0
    return top + [(d, floor - i) for i, (d, _) in enumerate(ranked[head:])]


def effective_rerank(cfg):
    from lumen.retrieve.rerank import effective
    return effective(cfg)


def write_trec(path, results: dict[str, list[tuple[str, float]]], run_id: str) -> None:
    with ExitStack() as cleanup:
        with Path(path).open("x", encoding="utf-8", newline="\n") as f:
            cleanup.callback(Path(path).unlink, missing_ok=True)
            for qid, hits in results.items():
                for rank, (doc, score) in enumerate(hits, start=1):
                    f.write(f"{qid} Q0 {doc} {rank} {score:.6f} {run_id}\n")
        cleanup.pop_all()


def save_run(folder, stem, results, settings, timings):
    """Claim a new basename exclusively, including when two runs start in the same second."""
    folder.mkdir(parents=True, exist_ok=True)
    for index in count():
        run_id = f"{stem}-{index}" if index else stem
        out = folder / f"{run_id}.trec"
        with ExitStack() as cleanup:
            try:
                # Publish the TREC file last. Never remove a file owned by a previous run.
                for suffix, data in ((".json", settings), (".ms.json", timings)):
                    if data is None:
                        continue
                    path = out.with_suffix(suffix)
                    with path.open("x", encoding="utf-8") as stream:
                        cleanup.callback(path.unlink, missing_ok=True)
                        json.dump(data, stream, indent=1, allow_nan=False)
                write_trec(out, results, run_id)
            except FileExistsError:
                continue
            cleanup.pop_all()
            return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True, choices=["S0", "S0s", "S1", "S2", "S3", "S4", "S5", "S6", "S7"])
    ap.add_argument("--queries", default="data/eval/queries_pilot.tsv")
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("-k", type=int, default=100)
    ap.add_argument("--set", action="append", default=[], metavar="a.b=value",
                    help="override a config value, e.g. dense.model=BAAI/bge-m3 (YAML syntax for the value)")
    ap.add_argument("--tag", default="", help="suffix for the run id, e.g. S4_title")
    ap.add_argument("--expand-abbrev", action="store_true", help="append corpus-learned abbreviation expansions to queries")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    for kv in a.set:
        key, _, val = kv.partition("=")
        node = cfg
        for part in key.split(".")[:-1]:
            node = node[part]
        node[key.split(".")[-1]] = yaml.safe_load(val)
    queries = load_queries(a.queries)
    seen = set()
    for qid, _ in queries:
        if not qid or qid.split() != [qid] or qid in seen:
            ap.error(f"invalid or duplicate query ID: {qid!r}")
        seen.add(qid)
    if not queries:
        ap.error("empty query set")
    docs = load_docs(cfg)
    search = build(a.system, docs, cfg)
    table = abbrev.learn(docs) if a.expand_abbrev else {}
    stem = f"{a.system}{'-' + a.tag if a.tag else ''}_{time.strftime('%Y%m%d-%H%M%S')}"
    results = {}
    timings = {} if a.system == "S7" else None
    for qid, q in queries:
        if timings is not None:
            start = time.perf_counter()
        hits = search(abbrev.expand(q, table) if table else q, a.k)
        if timings is not None:
            timings[qid] = (time.perf_counter() - start) * 1000
        results[qid] = hits
    extra = {"rerank": effective_rerank(cfg), "k": a.k}
    if a.system == "S7":
        extra["boost"] = {**cfg.get("boost", {}), "today": str(boost_params(cfg).get("today") or dt.date.today())}
        extra["intent"] = cfg.get("intent", {})
    settings = {"system": a.system, "queries": a.queries, **extra,
                "bm25": cfg["bm25"], "lsi": cfg["lsi"], "dense": cfg["dense"], "fusion": cfg["fusion"],
                "tag": a.tag, "overrides": a.set, "expand_abbrev": a.expand_abbrev}
    out = save_run(Path(cfg["paths"]["runs"]), stem, results, settings, timings)
    print(out)


if __name__ == "__main__":
    main()
