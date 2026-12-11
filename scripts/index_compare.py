"""W4-A4: positional vs inverted index, and brute-force vs HNSW/IVF on the real corpus.

Usage: PYTHONPATH=src python scripts/index_compare.py   (writes experiments/results/w4_index_compare.{md,json})
       add --corpus main for the OCR corpus on main (hashed ids) -> w4_index_compare_main.{md,json}
Needs data/processed/docs.jsonl and the cached bge-m3 embeddings; faiss-cpu for the dense part.
"""
import argparse
import csv
import hashlib
import json
import pickle
import statistics as st
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from lumen.config import load_config
from lumen.eval.corpus_map import collapse_ids, judged_share, load_dup, sha16, to_main_qrels
from lumen.eval.run import read_qrels
from lumen.index.bm25 import BM25F
from lumen.index.positional import PositionalIndex
from lumen.retrieve.systems import load_docs
from lumen.text.normalize import tokens

OUT = Path("experiments/results")
N_PHRASES = 15


def timed(f, reps=20):
    ts = []
    for _ in range(reps):
        t = time.perf_counter()
        f()
        ts.append((time.perf_counter() - t) * 1000)
    ts.sort()
    return st.median(ts), ts[int(0.95 * (len(ts) - 1))]


def dev_queries():
    with open("data/eval/queries_dev.tsv", encoding="utf-8", newline="") as f:
        return [(r["qid"], r["query"]) for r in csv.DictReader(f, delimiter="\t")]


def dev_rel():
    rel = defaultdict(set)
    for line in open("data/eval/qrels_dev.txt", encoding="utf-8"):
        q, _, d, g = line.split()
        if int(g) > 0:
            rel[q].add(d)
    return rel


def phrases(qs):
    """First N dev queries with at least 2 content syllables (stopwords removed); the phrase is their first 3.

    Fixed rule, not picked by result: no phrase is chosen because it matches."""
    out = []
    for qid, q in qs:
        ts = tokens(q, stop=True)
        if len(ts) >= 2:
            out.append((qid, " ".join(ts[:3])))
    return out[:N_PHRASES]


def positional_part(docs, qs, rel, dup=None, judged=None):
    """dup: count duplicate posts once. judged: qid -> judged ids, to report how much of each result is judged."""
    dup = dup or {}
    fields = ("title", "body", "attachment")
    t0 = time.perf_counter(); inv = BM25F(docs, {f: 1.0 for f in fields}); t_inv = time.perf_counter() - t0
    t0 = time.perf_counter(); pos = PositionalIndex(docs, fields); t_pos = time.perf_counter() - t0
    inv_postings = sum(len(p) for p in inv.tf.values())
    pos_positions = sum(len(v) for p in pos.pos.values() for v in p.values())
    sizes = {"inverted": len(pickle.dumps(dict(inv.tf))), "positional": len(pickle.dumps(dict(pos.pos)))}
    rows = []
    seen = {"and": [0, 0], "phrase": [0, 0], "near": [0, 0]}   # [judged, returned]
    for qid, ph in phrases(qs):
        a, p = collapse_ids(pos.and_docs(ph), dup), collapse_ids(pos.phrase(ph), dup)
        n3 = collapse_ids(pos.near(ph, 3 * len(ph.split())), dup)
        if judged is not None:
            for k, got in (("and", a), ("phrase", p), ("near", n3)):
                seen[k][0] += len(set(got) & judged.get(qid, set())); seen[k][1] += len(got)
        r = rel[qid]
        prec = lambda s: (len(set(s) & r) / len(s)) if s else None
        rows.append({"qid": qid, "phrase": ph, "and": len(a), "phrase_n": len(p), "near": len(n3),
                     "and_prec": prec(a), "phrase_prec": prec(p), "near_prec": prec(n3), "rel": len(r),
                     "and_rec": len(set(a) & r) / len(r) if r else None,
                     "phrase_rec": len(set(p) & r) / len(r) if r else None,
                     "share_and_is_phrase": len(p) / len(a) if a else None})
    q_and = timed(lambda: [pos.and_docs(ph) for _, ph in phrases(qs)])
    q_phr = timed(lambda: [pos.phrase(ph) for _, ph in phrases(qs)])
    q_near = timed(lambda: [pos.near(ph, 3 * len(ph.split())) for _, ph in phrases(qs)])
    q_bm = timed(lambda: [inv.search(ph, 10) for _, ph in phrases(qs)])
    extra = {} if judged is None else {"judged_of_returned": seen}
    return {**extra, "rows": rows, "build_s": {"inverted": t_inv, "positional": t_pos},
            "entries": {"inverted_postings": inv_postings, "positional_positions": pos_positions},
            "pickle_bytes": sizes,
            "query_ms_per_batch": {"and": q_and, "phrase": q_phr, "near": q_near, "bm25f_top10": q_bm}}


def dense_part(docs, qs, rel):
    import faiss
    from lumen.index.dense import Dense
    cfg = load_config(); c4 = cfg["dense"]
    d = Dense(docs, c4["model"], c4["batch_size"], title_prefix=c4.get("title_prefix", False))
    xb = np.ascontiguousarray(d.emb, dtype=np.float32)
    xq = np.ascontiguousarray(np.asarray(d.enc([d.q_pre + q for _, q in qs], 8), dtype=np.float32))
    dim, n = xb.shape[1], len(xb)
    flat = faiss.IndexFlatIP(dim); flat.add(xb)
    _, truth = flat.search(xq, 10)
    def recall(I): return float(np.mean([len(set(a) & set(b)) / 10 for a, b in zip(I, truth)]))
    def run(index):
        t, _ = timed(lambda: [index.search(xq[i:i + 1], 10) for i in range(len(xq))], 5)
        return t / len(xq)
    res = [{"index": "flat (brute force)", "build_s": 0.0, "recall@10": 1.0, "ms_per_query": run(flat)}]
    for M, efc in ((16, 100), (32, 200)):
        t0 = time.perf_counter(); h = faiss.IndexHNSWFlat(dim, M, faiss.METRIC_INNER_PRODUCT)
        h.hnsw.efConstruction = efc; h.add(xb); bt = time.perf_counter() - t0
        for ef in (16, 64, 128):
            h.hnsw.efSearch = ef
            res.append({"index": f"HNSW M={M} efC={efc} efSearch={ef}", "build_s": bt,
                        "recall@10": recall(h.search(xq, 10)[1]), "ms_per_query": run(h)})
    nlist = int(4 * n ** 0.5)
    q = faiss.IndexFlatIP(dim); ivf = faiss.IndexIVFFlat(q, dim, nlist, faiss.METRIC_INNER_PRODUCT)
    t0 = time.perf_counter(); ivf.train(xb); ivf.add(xb); bt = time.perf_counter() - t0
    for npb in (1, 8, 32):
        ivf.nprobe = npb
        res.append({"index": f"IVF nlist={nlist} nprobe={npb}", "build_s": bt,
                    "recall@10": recall(ivf.search(xq, 10)[1]), "ms_per_query": run(ivf)})
    return {"passages": n, "dim": dim, "queries": len(xq), "faiss": faiss.__version__, "rows": res}


def corpus_line(cfg):
    f = Path(cfg["paths"]["docs"])
    return (f"Corpus: `{f}`, sha256 {hashlib.sha256(f.read_bytes()).hexdigest()[:16]}. This is the quick corpus "
            "(URL-path doc ids, no OCR; builder in PR #20), the one the dev qrels' ids match, NOT the OCR corpus with hash ids "
            "on main. Numbers must be rerun after the ids are mapped to the main corpus.")


def fmt(x, p=3):
    return "-" if x is None else f"{x:.{p}f}"


def paired(rows):
    both = [r for r in rows if r["phrase_prec"] is not None and r["and_prec"] is not None]
    wins = sum(r["phrase_prec"] > r["and_prec"] for r in both); loss = sum(r["phrase_prec"] < r["and_prec"] for r in both)
    ma = sum(r["and_prec"] for r in both) / max(len(both), 1); mp = sum(r["phrase_prec"] for r in both) / max(len(both), 1)
    return len(both), wins, loss, ma, mp


def main_corpus_section(cfg, docs, qs, qrels, dup, pp, dp):
    """Header, judged share and comparison with the committed quick-corpus results."""
    rel_q = [q for q, _ in qs if any(g > 0 for g in qrels.get(q, {}).values())]
    c = cfg["bm25"]; s2 = BM25F(docs, c["field_boost"], c["k1"], c["b"])
    runs = {q: collapse_ids([d for d, _ in s2.search(t, 100)], dup) for q, t in qs}
    share = judged_share(runs, qrels, rel_q)
    old = json.loads((OUT / "w4_index_compare.json").read_text("utf-8"))
    head = ["Corpus: `data/processed/docs.jsonl`, sha256 %s: the OCR corpus on main (%d posts, %d of them duplicates, counted once in the positional part). Qrels: `data/eval/qrels_dev.txt`, sha256 %s, URL-path ids mapped to doc_ids." % (sha16(cfg["paths"]["docs"]), len(docs), len(dup), sha16("data/eval/qrels_dev.txt")),
            "Reproduce: `PYTHONPATH=src python scripts/index_compare.py --corpus main`.",
            f"Judged share: BM25F (S2) top 10, mean over {len(rel_q)} dev queries, {share:.1%}. Of the documents returned for the phrases below: " +
            ", ".join(f"{k} {a}/{b} = {a / b:.1%}" for k, (a, b) in pp["judged_of_returned"].items() if b) +
            ". Unjudged documents count as not relevant, so the precision values are lower bounds."]
    o, n = paired(old["positional"]["rows"]), paired(pp["rows"])
    tail = ["", "## Compared with the quick corpus (`w4_index_compare.md`)", "",
            "| | quick | main |", "|---|---|---|",
            f"| phrases with a result | {o[0]} of {len(old['positional']['rows'])} | {n[0]} of {len(pp['rows'])} |",
            f"| phrase better / worse than AND | {o[1]} / {o[2]} | {n[1]} / {n[2]} |",
            f"| paired precision, AND vs phrase | {o[3]:.3f} vs {o[4]:.3f} | {n[3]:.3f} vs {n[4]:.3f} |",
            f"| stored positions | {old['positional']['entries']['positional_positions']} | {pp['entries']['positional_positions']} |"]
    if "rows" in dp and "rows" in old["dense"]:
        tail += [f"| passages | {old['dense']['passages']} | {dp['passages']} |", "",
                 "| index | recall@10 quick | recall@10 main | ms/query quick | ms/query main |", "|---|---|---|---|---|"]
        import re
        key = lambda name: re.sub(r"nlist=\d+ ", "", name)
        before = {key(r["index"]): r for r in old["dense"]["rows"]}
        for r in dp["rows"]:
            b = before[key(r["index"])]
            tail.append(f"| {key(r['index'])} | {b['recall@10']:.3f} | {r['recall@10']:.3f} | {b['ms_per_query']:.3f} | {r['ms_per_query']:.3f} |")
        tail += ["", "Timings come from different machines and runs, so compare them within one column only. The passage matrix on main includes the passages of duplicate posts; identical vectors tie, and a tie broken differently counts as a miss in recall."]
    return head, tail, {"judged_top10_s2": share, "docs_sha16": sha16(cfg["paths"]["docs"]), "qrels_sha16": sha16("data/eval/qrels_dev.txt")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=("quick", "main"), default="quick",
                    help="main: map the URL-path ids in the qrels to hashed doc_ids and collapse duplicate posts")
    on_main = ap.parse_args(argv).corpus == "main"
    cfg = load_config()
    docs, qs, rel = load_docs(cfg), dev_queries(), dev_rel()
    dup, judged = {}, None
    if on_main:
        dup = load_dup(cfg["paths"]["docs"])
        qrels = to_main_qrels(read_qrels("data/eval/qrels_dev.txt"), docs, dup)
        rel = defaultdict(set, {q: {d for d, g in v.items() if g > 0} for q, v in qrels.items()})
        judged = {q: set(v) for q, v in qrels.items()}
    pp = positional_part(docs, qs, rel, dup, judged)
    try:
        dp = dense_part(docs, qs, rel)
    except ImportError as e:
        dp = {"skipped": f"faiss not installed: {e}"}
    OUT.mkdir(parents=True, exist_ok=True)
    name = "w4_index_compare_main" if on_main else "w4_index_compare"
    head, tail, extra = main_corpus_section(cfg, docs, qs, qrels, dup, pp, dp) if on_main else ([corpus_line(cfg)], [], {})
    (OUT / f"{name}.json").write_text(json.dumps({**extra, "positional": pp, "dense": dp}, indent=1, ensure_ascii=False), "utf-8")
    L = ["# W4-A4 index comparison (dev queries, real corpus)", "",
         *head, "", f"{len(docs)} posts (title + body + attachment text). Phrases = the first 3 content syllables (stopwords removed, diacritics folded) of the first {N_PHRASES} dev queries.", "",
         "## Positional vs inverted", "",
         f"- Build time: inverted {fmt(pp['build_s']['inverted'])} s, positional {fmt(pp['build_s']['positional'])} s",
         f"- Entries: {pp['entries']['inverted_postings']} (term, doc) postings vs {pp['entries']['positional_positions']} stored positions",
         f"- Pickle size: inverted {pp['pickle_bytes']['inverted']/1e6:.2f} MB, positional {pp['pickle_bytes']['positional']/1e6:.2f} MB",
         "- Time for all %d phrases (median / p95 ms over 20 runs): " % len(pp["rows"]) +
         "; ".join(f"{k} {a:.2f} / {b:.2f}" for k, (a, b) in pp["query_ms_per_batch"].items()), "",
         "| qid | phrase | AND docs | phrase docs | near(3n) docs | AND prec | phrase prec | near prec | rel | AND rec | phrase rec | phrase/AND |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in pp["rows"]:
        L.append(f"| {r['qid']} | {r['phrase']} | {r['and']} | {r['phrase_n']} | {r['near']} | {fmt(r['and_prec'])} | {fmt(r['phrase_prec'])} | {fmt(r['near_prec'])} | {r['rel']} | {fmt(r['and_rec'])} | {fmt(r['phrase_rec'])} | {fmt(r['share_and_is_phrase'])} |")
    def mean(k):
        v = [r[k] for r in pp["rows"] if r[k] is not None]; return sum(v) / len(v) if v else None
    both = [r for r in pp["rows"] if r["phrase_prec"] is not None and r["and_prec"] is not None]
    wins = sum(r["phrase_prec"] > r["and_prec"] for r in both); loss = sum(r["phrase_prec"] < r["and_prec"] for r in both)
    ma = sum(r["and_prec"] for r in both) / max(len(both), 1); mp = sum(r["phrase_prec"] for r in both) / max(len(both), 1)
    L += ["", f"**Paired view** (same {len(both)} phrases where the phrase returns something): AND prec {fmt(ma)} vs phrase prec {fmt(mp)}; phrase better on {wins}, worse on {loss}, equal on {len(both)-wins-loss}. The unpaired means below cover different query sets (queries with no relevant doc, e.g. D002, are undefined for recall but still enter the AND precision mean) and are driven by a few queries.",
          f"Mean over phrases with a non-empty result: AND prec {fmt(mean('and_prec'))}, phrase prec {fmt(mean('phrase_prec'))}, near prec {fmt(mean('near_prec'))}; recall AND {fmt(mean('and_rec'))}, phrase {fmt(mean('phrase_rec'))}.",
          "Precision is measured against dev qrels (grade > 0); qrels were pooled from S0/S1/S2, so they favour the systems that built them. Empty phrase results count as undefined, not 0.", "",
          "## Dense: brute force vs HNSW vs IVF", ""]
    if "skipped" in dp:
        L.append(f"Skipped: {dp['skipped']}")
    else:
        L += [f"{dp['passages']} passages x {dp['dim']} dims, {dp['queries']} dev queries, faiss {dp['faiss']}, top-10 passages, recall vs exact search.", "",
              "| index | build s | recall@10 | ms/query |", "|---|---|---|---|"]
        L += [f"| {r['index']} | {fmt(r['build_s'], 2)} | {fmt(r['recall@10'])} | {fmt(r['ms_per_query'], 3)} |" for r in dp["rows"]]
    L += tail
    (OUT / f"{name}.md").write_text("\n".join(L) + "\n", "utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
