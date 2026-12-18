"""Which parts of the author's CodaBench method (IR-Starting-Kit/BAO_CAO_PHUONG_PHAP.md) transfer to LUMEN? [W4]

Re-implements the source-independent parts with numpy/scipy, with the report's own parameters and no tuning here:
  A  BM25 (k1 1.2, b .75, saturated query tf 2q/(q+1))                      section 3.5, 4.3
  B  A + pseudo-relevance feedback (5 docs, 150 terms, 0.35/0.65, power 6)   section 4.4
  C  BM25 + Dirichlet LM (mu 1000), min-max summed                           sections 3.6, 4.3
  D  C + PRF (the report's 'combined score, expand, combined score again')
  E  D on neighbour-expanded documents (20 nearest, beta 1)                  section 3.4
Not ported (specific to the CodaBench file, English-only, or label-free structure LUMEN lacks): source blocks and priors,
case adjustment, id-locality smoothing, per-block idf, the static English embedding, query phrase list.
Runs on standard Cranfield (public qrels) and, with --uit, on the UIT dev set. Reports AP, interpolated AP-11, nDCG@10.
  python scripts/prf_experiment.py [--uit]
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import scipy.sparse as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lumen.eval.metrics import average_precision, interpolated_ap_11  # noqa: E402
from lumen.eval.run import METRICS  # noqa: E402
from lumen.text.normalize import tokens  # noqa: E402

K1, B, MU = 1.2, 0.75, 1000.0


def mm(x):
    lo, hi = x.min(), x.max()
    return (x - lo) / (hi - lo) if hi > lo else np.ones_like(x)


class Index:
    def __init__(self, texts, expand=0):
        toks = [tokens(t) for t in texts]
        self.vocab = {}
        rows, cols, vals = [], [], []
        for i, ts in enumerate(toks):
            for t, c in Counter(ts).items():
                rows.append(i), cols.append(self.vocab.setdefault(t, len(self.vocab))), vals.append(c)
        n, v = len(texts), len(self.vocab)
        tf = sp.csr_matrix((vals, (rows, cols)), shape=(n, v), dtype=np.float64)
        df = np.asarray((tf > 0).sum(0)).ravel()                                  # df on the original documents
        self.idf = np.log(1 + (n - df + 0.5) / (df + 0.5))
        if expand:
            x = tf.copy(); x.data = np.log1p(x.data); x = x @ sp.diags(self.idf)
            x = sp.diags(1 / np.maximum(np.sqrt(x.multiply(x).sum(1)).A1, 1e-12)) @ x
            sim = (x @ x.T).toarray(); np.fill_diagonal(sim, -1)
            g = np.zeros_like(sim)
            nn = np.argsort(-sim, axis=1)[:, :expand]
            for i in range(n):
                g[i, nn[i]] = np.maximum(sim[i, nn[i]], 0)
            g = g / np.maximum(g.sum(1, keepdims=True), 1e-12)
            tf = tf + sp.csr_matrix(g) @ tf
        self.tf = tf.tocsr()
        dl = np.asarray(self.tf.sum(1)).ravel()
        self.dl = dl
        w = self.tf.copy()
        rep = np.repeat(np.arange(n), np.diff(w.indptr))
        w.data = self.idf[w.indices] * w.data * (K1 + 1) / (w.data + K1 * (1 - B + B * dl[rep] / dl.mean()))
        self.W = w.tocsr()
        pc = np.asarray(self.tf.sum(0)).ravel() / dl.sum()
        m = self.tf.copy()
        m.data = np.log1p(m.data / (MU * pc[m.indices]))
        self.M = m.tocsr()
        self.lm_len = np.log(MU / (dl + MU))
        l2 = np.sqrt(self.W.multiply(self.W).sum(1)).A1
        self.Wu = sp.diags(1 / np.maximum(l2, 1e-12)) @ self.W

    def qvec(self, q):
        c = Counter(t for t in tokens(q) if t in self.vocab)
        v = np.zeros(len(self.vocab))
        for t, k in c.items():
            v[self.vocab[t]] = 2 * k / (k + 1)
        return v

    def scores(self, qv, lm):
        s = mm(self.W @ qv)
        if lm:
            s = s + mm(self.M @ qv + qv.sum() * self.lm_len)
        return s

    def prf(self, qv, s, docs=5, terms=150, mix=0.65, power=6):
        top = np.argsort(-s)[:docs]
        w = mm(s)[top] ** power
        c = np.asarray(self.Wu[top].T @ w).ravel()
        keep = np.argsort(-c)[:terms]
        cc = np.zeros_like(c); cc[keep] = c[keep]
        if cc.sum() == 0 or qv.sum() == 0:
            return qv
        return (1 - mix) * qv / qv.sum() + mix * cc / cc.sum()


def run(idx, queries, lm, feedback):
    out = {}
    for qid, q in queries.items():
        qv = idx.qvec(q)
        s = idx.scores(qv, lm)
        if feedback:
            s = idx.scores(idx.prf(qv, s), lm)
        order = np.argsort(-s, kind="stable")[:1000]
        out[qid] = order, s
    return out


def evaluate(res, ids, qrels):
    ap, ap11, nd = [], [], []
    for qid, (order, s) in res.items():
        if qid not in qrels or not any(g >= 1 for g in qrels[qid].values()):
            continue
        rk = [ids[i] for i in order]
        rel = {d: g for d, g in qrels[qid].items() if g >= 1}
        ap.append(average_precision(rk, rel)); ap11.append(interpolated_ap_11(rk, rel)); nd.append(METRICS["ndcg@10"](rk, rel))
    return len(ap), float(np.mean(ap)), float(np.mean(ap11)), float(np.mean(nd))


def collections(uit):
    from lumen.eval.cranfield import load_cranfield
    c = load_cranfield()
    yield "Cranfield (1400 docs, 225 queries)", [d["doc_id"] for d in c.docs], \
        [f"{d['title']} {d['title']} {d['body']}" for d in c.docs], c.queries, \
        {q: {d: (4 - g + 1 if g > 0 else 0) for d, g in r.items()} for q, r in c.qrels.items()}
    if uit:
        import yaml
        from lumen.eval.run import read_qrels
        from lumen.retrieve.systems import load_docs, load_queries
        cfg = yaml.safe_load(open("configs/default.yaml", encoding="utf-8"))
        docs = load_docs(cfg)
        qs = dict(load_queries("data/eval/queries_dev.tsv"))
        yield "UIT dev", [d["doc_id"] for d in docs], \
            [f"{d.get('title','')} {d.get('title','')} {d.get('body','')} {d.get('attachment','')}" for d in docs], qs, \
            read_qrels("data/eval/qrels_dev.txt")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--uit", action="store_true"); ap.add_argument("--out", default="experiments/results/w4_prf_experiment.json")
    a = ap.parse_args()
    table = {}
    for name, ids, texts, queries, qrels in collections(a.uit):
        print(f"\n{name}")
        for label, expand, lm, fb in [("A BM25", 0, False, False), ("B A+PRF", 0, False, True), ("C BM25+LM", 0, True, False),
                                      ("D C+PRF", 0, True, True), ("E D+doc expansion", 20, True, True)]:
            idx = Index(texts, expand)
            n, apv, ap11, nd = evaluate(run(idx, queries, lm, fb), ids, qrels)
            table.setdefault(name, {})[label] = {"queries": n, "ap": apv, "ap11": ap11, "ndcg@10": nd}
            print(f"  {label:20s} n={n:3d} AP={apv:.4f} AP11={ap11:.4f} nDCG@10={nd:.4f}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(table, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
