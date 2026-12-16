"""W4-A3: S2 (BM25F) vs S4 (dense bge-m3) on dev, with step-by-step scores for three real queries.

Usage: PYTHONPATH=src python scripts/model_compare.py  -> experiments/results/w4_model_compare.{md,json}
       add --corpus main for the OCR corpus on main (hashed ids) -> w4_model_compare_main.{md,json}

Queries are chosen by a fixed rule on per-query nDCG@10 (largest S2 win, largest S4 win, lowest-scoring query
that has a judged relevant doc), never by how nice the example looks.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np

from lumen.config import load_config
from lumen.eval.corpus_map import collapse_ids, judged_share, load_dup, sha16, to_main_qrels
from lumen.eval.metrics import ndcg_at_k
from lumen.eval.run import read_qrels
from lumen.index.bm25 import BM25F
from lumen.index.dense import Dense
from lumen.retrieve.systems import load_docs
from lumen.text.normalize import tokens

OUT = Path("experiments/results")
mask = lambda s: re.sub(r"\b\d{8}\b", "<MSSV>", s)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=("quick", "main"), default="quick",
                    help="main: map the URL-path ids in the qrels to hashed doc_ids and collapse duplicate posts")
    on_main = ap.parse_args(argv).corpus == "main"
    cfg = load_config(); docs = load_docs(cfg); by_id = {d["doc_id"]: d for d in docs}
    qrels = read_qrels("data/eval/qrels_dev.txt")
    dup = {}
    if on_main:
        dup = load_dup(cfg["paths"]["docs"])
        qrels = to_main_qrels(qrels, docs, dup)
    import csv
    qs = [(r["qid"], r["query"], r["style"]) for r in csv.DictReader(open("data/eval/queries_dev.tsv", encoding="utf-8", newline=""), delimiter="\t")]
    c = cfg["bm25"]; s2 = BM25F(docs, c["field_boost"], c["k1"], c["b"])
    c4 = cfg["dense"]; s4 = Dense(docs, c4["model"], c4["batch_size"], title_prefix=c4.get("title_prefix", False))
    run2 = {q: collapse_ids([d for d, _ in s2.search(t, 100)], dup) for q, t, _ in qs}
    run4 = {q: collapse_ids([d for d, _ in s4.search(t, 100)], dup) for q, t, _ in qs}
    sc = {q: (ndcg_at_k(run2[q], qrels.get(q, {}), 10), ndcg_at_k(run4[q], qrels.get(q, {}), 10)) for q, _, _ in qs
          if any(g > 0 for g in qrels.get(q, {}).values())}
    n2 = sum(a for a, _ in sc.values()) / len(sc); n4 = sum(b for _, b in sc.values()) / len(sc)
    wins2 = sum(a > b for a, b in sc.values()); wins4 = sum(b > a for a, b in sc.values())
    pick = [("S2 wins most", max(sc, key=lambda q: (sc[q][0] - sc[q][1], q))),
            ("S4 wins most", max(sc, key=lambda q: (sc[q][1] - sc[q][0], q))),
            ("both weak", min(sc, key=lambda q: (sc[q][0] + sc[q][1], q)))]
    text = {q: (t, st) for q, t, st in qs}
    L = ["# W4-A3 model comparison: S2 BM25F vs S4 dense bge-m3 (dev)", "",
         f"{len(sc)} dev queries with at least one judged relevant post. Mean nDCG@10: S2 {n2:.4f}, S4 {n4:.4f}. S2 better on {wins2} queries, S4 on {wins4}, tied on {len(sc)-wins2-wins4}.",
         "Corpus: `%s`, sha256 %s: the quick corpus (URL-path doc ids, no OCR; builder in PR #20), the one the dev qrels' ids match, NOT the OCR corpus with hash ids on main. Rerun after mapping ids." % (cfg["paths"]["docs"], hashlib.sha256(Path(cfg["paths"]["docs"]).read_bytes()).hexdigest()[:16]),
         "Qrels were pooled from S0/S1/S2 (S4 contributed only later), so S2 is favoured. Caveat measured by Hoang: on this corpus 97% of the S2 top 10 is judged, on the main OCR corpus only 49%, and S2 nDCG@10 is 0.671 vs 0.508 there; on judged documents only, S2 and S4 are close (0.668 vs 0.675). Read the S2 vs S4 gap as partly a pooling effect.", "",
         "## Formulas", "",
         "- BM25F: pseudo-tf(t,d) = sum over fields f of w_f * tf_f / (1 - b + b * len_f/avglen_f); score = sum over query terms idf(t) * pseudo / (k1 + pseudo); idf = ln(1 + (N - df + 0.5)/(df + 0.5)). k1 = %.1f, b = %.2f, w = %s." % (c["k1"], c["b"], c["field_boost"]),
         "- Dense: passages (200-syllable windows, title as its own passage) and queries encoded by bge-m3, unit-normalised; passage score = cosine = dot product; post score = best passage (MaxP).", ""]
    if on_main:
        j2, j4 = judged_share(run2, qrels, list(sc)), judged_share(run4, qrels, list(sc))
        cond = lambda run: sum(ndcg_at_k([d for d in run[q] if d in qrels[q]], qrels[q], 10) for q in sc) / len(sc)
        c2, c4n = cond(run2), cond(run4)
        old = json.loads((OUT / "w4_model_compare.json").read_text("utf-8"))
        old_pick = {v["why"]: q for q, v in old["picked"].items()}
        L[3:5] = [
            "Corpus: `data/processed/docs.jsonl`, sha256 %s: the OCR corpus on main (%d posts, %d of them duplicates, counted once). Qrels: `data/eval/qrels_dev.txt`, sha256 %s, URL-path ids mapped to doc_ids." % (sha16(cfg["paths"]["docs"]), len(docs), len(dup), sha16("data/eval/qrels_dev.txt")),
            "Reproduce: `PYTHONPATH=src python scripts/model_compare.py --corpus main`.", "",
            "## Judged share and how far to trust the gap", "",
            "| system | nDCG@10 | judged share of top 10 | nDCG@10 on judged documents only |", "|---|---|---|---|",
            f"| S2 | {n2:.4f} | {j2:.1%} | {c2:.4f} |", f"| S4 | {n4:.4f} | {j4:.1%} | {c4n:.4f} |", "",
            "Unjudged documents count as not relevant. The qrels were pooled from S0/S1/S2 (S4 contributed only later), so the first column is a lower bound for both systems and more so for S4. The last column drops unjudged documents; it tends to favour the system with more of them, so it does not prove the opposite ranking either.", "",
            "## Compared with the quick corpus (`w4_model_compare.md`)", "",
            "| | quick | main |", "|---|---|---|",
            f"| S2 nDCG@10 | {old['ndcg_s2']:.4f} | {n2:.4f} |", f"| S4 nDCG@10 | {old['ndcg_s4']:.4f} | {n4:.4f} |",
            f"| S2 better / S4 better | {old['wins'][0]} / {old['wins'][1]} | {wins2} / {wins4} |",
            *[f"| example query: {why} | {old_pick.get(why)} | {q} |" for why, q in pick]]
    detail = {}
    for why, q in pick:
        qt, st = text[q]; rel = {d for d, g in qrels[q].items() if g > 0}
        r2, r4 = run2[q], run4[q]
        rk = lambda run: next((i + 1 for i, d in enumerate(run) if d in rel), None)
        L += [f"## {q} ({why}, style {st}): {qt}", "",
              f"nDCG@10 S2 {sc[q][0]:.3f}, S4 {sc[q][1]:.3f}. {len(rel)} relevant posts. First relevant rank: S2 {rk(r2)}, S4 {rk(r4)}.", "",
              f"Query tokens (folded syllables): `{' '.join(tokens(qt))}`", ""]
        target = next((d for d in r2 if d in rel), None) or next((d for d in r4 if d in rel), None) or sorted(rel)[0]
        d = by_id[target]; i = s2.ids.index(target)
        L += [f"### BM25F on relevant post `{target}` — {mask(d['title'])}", "",
              f"N = {len(docs)}, avglen: " + ", ".join(f"{f} {s2.avg[f]:.1f}" for f in s2._fields) + f"; this post: " + ", ".join(f"{f} {s2.len[f][i]}" for f in s2._fields), "",
              "| term | df | idf | tf title/body/attach | pseudo-tf | term score |", "|---|---|---|---|---|---|"]
        tot = 0.0
        for t in sorted(set(tokens(qt))):
            p = s2.tf.get(t, {}); tfs = p.get(i)
            if tfs is None:
                L.append(f"| {t} | {len(p)} | {s2.idf.get(t, 0):.2f} | not in post | 0 | 0 |"); continue
            pseudo = sum(s2.boosts[f] * tfs[j] / (1 - s2.b + s2.b * s2.len[f][i] / s2.avg[f]) for j, f in enumerate(s2._fields) if tfs[j])
            ts = s2.idf[t] * pseudo / (s2.k1 + pseudo); tot += ts
            L.append(f"| {t} | {len(p)} | {s2.idf[t]:.2f} | {'/'.join(map(str, tfs))} | {pseudo:.2f} | {ts:.3f} |")
        L += ["", f"Sum = {tot:.3f} (S2 score of this post: {dict(s2.search(qt, 1000)).get(target, 0):.3f}; S2 rank of it: {r2.index(target)+1 if target in r2 else '>100'}).", ""]
        qv = np.asarray(s4.enc([s4.q_pre + qt], 1), dtype=np.float32)[0]
        cos = s4.emb @ qv
        idx = [j for j, dd in enumerate(s4.ids) if dd == target]
        jb = max(idx, key=lambda j: cos[j])
        L += [f"### Dense on the same post", "",
              f"{len(idx)} passages; best passage cosine {cos[jb]:.3f}; S4 rank of the post: {r4.index(target)+1 if target in r4 else '>100'}. Top-1 S4 post: `{r4[0]}` ({mask(by_id[r4[0]]['title'])}), cosine {max(s4.search(qt,1)[0][1], 0):.3f}.",
              f"Top-1 S2 post: `{r2[0]}` ({mask(by_id[r2[0]]['title'])}), relevant: {r2[0] in rel}; top-1 S4 relevant: {r4[0] in rel}.", ""]
        detail[q] = {"why": why, "query": qt, "ndcg": sc[q], "target": target}
    OUT.mkdir(parents=True, exist_ok=True)
    name = "w4_model_compare_main" if on_main else "w4_model_compare"
    summary = {"ndcg_s2": n2, "ndcg_s4": n4, "wins": [wins2, wins4], "picked": detail}
    if on_main:
        summary.update(n_queries=len(sc), judged_top10={"s2": j2, "s4": j4}, condensed_ndcg10={"s2": c2, "s4": c4n},
                       docs_sha16=sha16(cfg["paths"]["docs"]), qrels_sha16=sha16("data/eval/qrels_dev.txt"))
    (OUT / f"{name}.md").write_text("\n".join(L) + "\n", "utf-8")
    (OUT / f"{name}.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), "utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
