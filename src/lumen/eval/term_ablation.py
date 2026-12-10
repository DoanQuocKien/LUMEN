"""W4-A2: term-selection ablation for BM25 (S1) and BM25F (S2) on the DEV qrels.

  python -m lumen.eval.term_ablation            # writes experiments/results/w4_term_ablation.{json,md}

Only the term changes (normalize.terms); corpus, k1, b and field boosts come from configs/default.yaml.
  A fold       syllables, diacritics removed (current default)
  B accent     syllables, diacritics kept
  C word       pyvi compound words, diacritics kept
  D word_fold  pyvi compound words, diacritics removed (extra, isolates segmentation from folding)
Main table: stop=False, which is what systems.build uses for S1/S2. stop=True is reported as a supplement.
qrels name pages by URL path while docs.jsonl uses hashed doc_ids; the mapping and duplicate collapsing below
follow lumen.eval.boost_dev (branch w3-a1-boost-dev, not on main), re-implemented here. Dev files only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import random
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from lumen.eval import metrics as M
from lumen.eval.run import read_qrels, read_styles
from lumen.index.bm25 import BM25F
from lumen.retrieve.systems import load_docs, load_queries
from lumen.text.normalize import terms

CONFIGS = {"A": "fold", "B": "accent", "C": "word", "D": "word_fold"}
SYSTEMS = ("S1", "S2")
METRIC_FNS = {
    "MAP": lambda r, q: M.average_precision(r, q),
    "nDCG@10": lambda r, q: M.ndcg_at_k(r, q, 10),
    "P@10": lambda r, q: M.precision_at_k(r, q, 10),
    "R@10": lambda r, q: M.recall_at_k(r, q, 10),
}
PAIRS = [("A", "B"), ("A", "C"), ("A", "D"), ("C", "D")]
SEED, N_BOOT = 20261209, 10000


def url_key(url: str) -> str:
    """qrels convention: path of the post; daa.uit.edu.vn pages get a 'daa/' prefix."""
    s = urlsplit(url)
    path = s.path.strip("/")
    return f"daa/{path}" if s.netloc.startswith("daa") else path


def canon_qrels(qrels, key2id, dup):
    out, missing = {}, []
    for qid, rows in qrels.items():
        cur = {}
        for u, g in rows.items():
            i = key2id.get(u)
            if i is None:
                missing.append(u)
                continue
            i = dup.get(i, i)
            cur[i] = max(g, cur.get(i, 0))
        out[qid] = cur
    return out, missing


def collapse(ranked, dup):
    seen, out = set(), []
    for d, _ in ranked:
        d = dup.get(d, d)
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def system_params(system, cfg):
    c = cfg["bm25"]
    boosts = {"title": 1.0, "body": 1.0} if system == "S1" else c["field_boost"]
    return boosts, c["k1"], c["b"]


def build_index(system, docs, cfg, term, stop, cold=False):
    boosts, k1, b = system_params(system, cfg)
    from lumen.text.normalize import _pyvi_words
    if cold:
        _pyvi_words.cache_clear()   # time pyvi segmentation once (C, stop=False); later word builds reuse it
    t0 = time.perf_counter()
    idx = BM25F(docs, boosts, k1, b, stop=stop, term=term)
    return idx, time.perf_counter() - t0


def index_stats(idx, n_docs):
    return {"vocab": len(idx.tf), "avg_terms_per_doc": sum(sum(v) for v in idx.len.values()) / n_docs}


def bootstrap_diff(d, n=N_BOOT, seed=SEED):
    rng = random.Random(seed)
    m = len(d)
    means = sorted(sum(rng.choices(d, k=m)) / m for _ in range(n))
    return means[int(n * 0.025)], means[int(n * 0.975) - 1]


def randomization_p(d, n=N_BOOT, seed=SEED):
    obs = abs(sum(d))
    rng = random.Random(seed)
    hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= obs - 1e-12 for _ in range(n))
    return (hits + 1) / (n + 1)


def wilcoxon_p(d):
    nz = [x for x in d if abs(x) > 1e-12]
    if len(nz) < 1:
        return 1.0
    from scipy.stats import wilcoxon
    return float(wilcoxon(nz).pvalue)


def compare(a, b):
    d = [x - y for x, y in zip(a, b)]
    lo, hi = bootstrap_diff(d)
    return {"mean_diff": sum(d) / len(d), "ci95": [lo, hi], "p_randomization": randomization_p(d),
            "p_wilcoxon": wilcoxon_p(d), "n_better": sum(x > 1e-12 for x in d), "n_worse": sum(x < -1e-12 for x in d),
            "n_tie": sum(abs(x) <= 1e-12 for x in d)}


def load_context(cfg, queries_path, qrels_path):
    docs = load_docs(cfg)
    dup = json.load(open(Path(cfg["paths"]["docs"]).parent / "dup_map.json", encoding="utf-8"))
    key2id = {url_key(d["url"]): d["doc_id"] for d in docs}
    raw = read_qrels(qrels_path)
    qrels, missing = canon_qrels(raw, key2id, dup)
    queries = {qid: q for qid, q in load_queries(queries_path)}
    judged = [q for q in queries if q in qrels]
    with_rel = [q for q in judged if any(g > 0 for g in qrels[q].values())]
    return docs, dup, qrels, queries, judged, with_rel, missing, sum(len(v) for v in raw.values())


def run_all(cfg, docs, dup, queries, qrels, with_rel):
    """-> results[(system, stop, cfg)] = {stats, build_s, runs{qid: [doc ids]}, per_query{metric: {qid: v}}}"""
    out = {}
    for stop in (False, True):
        for system in SYSTEMS:
            for name, term in CONFIGS.items():
                idx, secs = build_index(system, docs, cfg, term, stop, cold=(name == 'C' and not stop))
                runs = {q: collapse(idx.search(queries[q], 100), dup) for q in with_rel}
                per = {m: {q: fn(runs[q], qrels[q]) for q in with_rel} for m, fn in METRIC_FNS.items()}
                out[(system, stop, name)] = {"term": term, **index_stats(idx, len(docs)), "build_s": secs, "runs": runs, "per_query": per}
                print(f"{system} stop={stop} {name}/{term}: vocab={out[(system, stop, name)]['vocab']} "
                      f"build={secs:.1f}s nDCG@10={sum(per['nDCG@10'].values()) / len(with_rel):.4f}", flush=True)
    return out


def first_rel_rank(run, qrel):
    for i, d in enumerate(run, 1):
        if qrel.get(d, 0) >= 1:
            return i
    return None



def setup(queries_path="data/eval/queries_dev.tsv", qrels_path="data/eval/qrels_dev.txt"):
    cfg = yaml.safe_load(open("configs/default.yaml", encoding="utf-8"))
    return cfg, load_context(cfg, queries_path, qrels_path)


def rank_of(run, doc):
    return run.index(doc) + 1 if doc in run else None


def snippets(doc, folded_terms, width=5, limit=3):
    """Original-text windows around words whose folded form is in folded_terms (shows the real variant)."""
    import re
    from lumen.text.normalize import fold
    text = " ".join(str(doc.get(f) or "") for f in ("title", "body", "attachment"))
    words = re.findall(r"\S+", text)
    out = []
    for i, w in enumerate(words):
        if any(fold(x.lower()) == t for x in re.findall(r"\w+", w) for t in folded_terms):
            out.append(" ".join(words[max(0, i - width): i + width + 1]))
            if len(out) == limit:
                break
    return out


def _ev(res, by, qid, queries, qrels, system="S1"):
    """Evidence block for one query: tokens per config, relevant docs and their rank per config."""
    runs = {c: res[(system, False, c)]["runs"][qid] for c in "ABCD"}
    rel = [d for d, g in qrels[qid].items() if g >= 1]
    return {"qid": qid, "query": queries[qid], "system": system,
            "tokens": {c: terms(queries[qid], CONFIGS[c]) for c in "ABC"},
            "relevant": [{"doc_id": d, "title": by[d]["title"], "url": by[d]["url"], "grade": qrels[qid][d],
                          "rank": {c: rank_of(runs[c], d) for c in "ABCD"}} for d in rel],
            "first_rel_rank": {c: first_rel_rank(runs[c], qrels[qid]) for c in "ABCD"}}


# Chosen by reading the per-query ranks of the A-D runs (dev only); see build_examples.
EX_FOLD = ("D023", ["phuc", "khao"])    # query typed without diacritics
EX_AMBIG = ("D014", "883836c3f827", ["tam", "quan", "dau"])   # (qid, wrong doc, folded terms to show)
EX_SEG = ["D033", "D016"]                                       # compound words help / hurt


def build_examples(res, docs, queries, qrels):
    by = {d["doc_id"]: d for d in docs}
    ex = {}
    q, fts = EX_FOLD
    e = _ev(res, by, q, queries, qrels)
    top = res[("S1", False, "A")]["runs"][q][0]
    e["top1_A"] = {"doc_id": top, "title": by[top]["title"], "relevant": qrels[q].get(top, 0) >= 1}
    best = max(r["grade"] for r in e["relevant"])
    for r in e["relevant"]:
        r["snippets"] = snippets(by[r["doc_id"]], fts, 4, 2) if r["grade"] == best else []
    ex["fold_helps"] = e
    q, wrong, fts = EX_AMBIG
    e = _ev(res, by, q, queries, qrels)
    e["wrong_doc"] = {"doc_id": wrong, "title": by[wrong]["title"], "url": by[wrong]["url"],
                      "relevant": qrels[q].get(wrong, 0) >= 1,
                      "rank": {c: rank_of(res[("S1", False, c)]["runs"][q], wrong) for c in "ABCD"},
                      "snippets": {t: snippets(by[wrong], [t], 4, 2) for t in fts}}
    ex["fold_ambiguous"] = e
    ex["segmentation"] = [_ev(res, by, q, queries, qrels) for q in EX_SEG]
    s = "học bổng khuyến khích học tập"
    ex["segmentation_phrase"] = {"text": s, **{c: terms(s, CONFIGS[c]) for c in "ABCD"}}
    return ex


def subgroups(res, with_rel, queries, stop=False):
    """A-B on queries typed with vs without diacritics (a query without any diacritic has fold == accent)."""
    plain = [q for q in with_rel if terms(queries[q], "accent") == terms(queries[q], "fold")]
    marked = [q for q in with_rel if q not in plain]
    out = {}
    for system in SYSTEMS:
        for name, qs in (("khong_dau", plain), ("co_dau", marked)):
            x, y = res[(system, stop, "A")]["per_query"]["nDCG@10"], res[(system, stop, "B")]["per_query"]["nDCG@10"]
            d = [x[q] - y[q] for q in qs]
            lo, hi = bootstrap_diff(d)
            out[f"{system} {name}"] = {"n": len(qs), "mean_A": sum(x[q] for q in qs) / len(qs),
                                       "mean_B": sum(y[q] for q in qs) / len(qs), "mean_diff": sum(d) / len(d), "ci95": [lo, hi]}
    return out


def table_rows(res, with_rel, stop):
    rows = []
    for system in SYSTEMS:
        for c in "ABCD":
            r = res[(system, stop, c)]
            n = len(with_rel)
            rows.append({"system": system, "config": c, "term": r["term"],
                         **{m: sum(v.values()) / n for m, v in r["per_query"].items()},
                         "vocab": r["vocab"], "avg_terms_per_doc": r["avg_terms_per_doc"], "build_s": r["build_s"]})
    return rows


def stats(res, with_rel, stop):
    out = {}
    for system in SYSTEMS:
        for a, b in PAIRS:
            for m in ("nDCG@10", "MAP"):
                x, y = res[(system, stop, a)]["per_query"][m], res[(system, stop, b)]["per_query"][m]
                out[f"{system} {a}-{b} {m}"] = compare([x[q] for q in with_rel], [y[q] for q in with_rel])
    return out


def sig(c):
    return "co" if c["ci95"][0] > 0 or c["ci95"][1] < 0 else "khong"


def write_md(path, meta, rows, rows_stop, st, st_stop, sub, ex):
    L = []
    w = L.append
    w("# W4-A2: So sánh cách chọn term (BM25 / BM25F, tập dev)\n")
    w(f"Lệnh tái chạy: `{meta['command']}`\n")
    w("## Dữ liệu và thiết lập\n")
    for k, v in meta["data"].items():
        w(f"- {k}: {v}")
    w("- Chỉ đổi term; k1, b, trọng số trường lấy từ configs/default.yaml. S1 = title + body (boost 1); S2 = title 3, body 1, attachment 1.")
    w("- A = âm tiết bỏ dấu (mặc định), B = âm tiết giữ dấu, C = từ ghép pyvi giữ dấu, D = từ ghép pyvi bỏ dấu (thêm, để tách tác động của tách từ và bỏ dấu).")
    w(f"- Tính trên {meta['n_with_rel']} truy vấn có tài liệu liên quan (trong {meta['n_queries']} truy vấn dev, {meta['n_judged']} có qrels). qrels do pooling cũ nên thiên lệch về các hệ đã đóng góp vào pool.\n")
    for title, rr in (("Bảng chính (stop=False, giống systems.build)", rows), ("Phụ: stop=True (bỏ stopword đơn âm tiết)", rows_stop)):
        w(f"## {title}\n")
        w("| Hệ | Cấu hình | MAP | nDCG@10 | P@10 | R@10 | Từ điển | Term/doc | Build (s) |")
        w("|---|---|---|---|---|---|---|---|---|")
        for r in rr:
            w(f"| {r['system']} | {r['config']} {r['term']} | {r['MAP']:.4f} | {r['nDCG@10']:.4f} | {r['P@10']:.4f} | {r['R@10']:.4f} | {r['vocab']} | {r['avg_terms_per_doc']:.1f} | {r['build_s']:.1f} |")
        w("")
    w("Build (s) = thời gian dựng BM25F từ docs đã nạp (không gồm đọc docs.jsonl). Chi phí tách từ pyvi chỉ được tính ở dòng C stop=False (cache lạnh); D và các dòng stop=True dùng lại kết quả tách từ đã cache nên không gồm chi phí pyvi. S2 chậm hơn S1 nhiều vì pyvi phải tách cả văn bản đính kèm.\n")
    for title, ss in (("Ý nghĩa thống kê (stop=False)", st), ("Ý nghĩa thống kê (stop=True)", st_stop)):
        w(f"## {title}\n")
        w(f"Bootstrap theo truy vấn ({N_BOOT} lần, seed {SEED}) cho hiệu số trung bình (trước − sau) và khoảng tin cậy 95%; thêm kiểm định hoán vị dấu và Wilcoxon. Không hiệu chỉnh đa so sánh (nhiều cặp, hệ, metric), nên một kết quả lẻ có ý nghĩa chỉ là gợi ý.\n")
        w("| So sánh | Metric | Hiệu số TB | CI95 | p hoán vị | p Wilcoxon | hơn/kém/hòa | CI loại 0? |")
        w("|---|---|---|---|---|---|---|---|")
        for k, c in ss.items():
            sy, pr, m = k.split()
            w(f"| {sy} {pr} | {m} | {c['mean_diff']:+.4f} | [{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] | {c['p_randomization']:.3f} | {c['p_wilcoxon']:.3f} | {c['n_better']}/{c['n_worse']}/{c['n_tie']} | {sig(c)} |")
        w("")
    w("## Phân nhóm A so với B theo cách gõ truy vấn (nDCG@10, stop=False)\n")
    w("| Nhóm | n | A | B | A − B | CI95 |")
    w("|---|---|---|---|---|---|")
    for k, v in sub.items():
        w(f"| {k} | {v['n']} | {v['mean_A']:.4f} | {v['mean_B']:.4f} | {v['mean_diff']:+.4f} | [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] |")
    w("\nkhong_dau = truy vấn không chứa ký tự có dấu nào (gõ tắt/thiếu dấu); co_dau = còn lại. Phân nhóm này chọn sau khi xem kết quả tổng, nên chỉ mang tính mô tả.\n")
    w("## Ba ví dụ thật từ dev (S1, stop=False; rank tính từ 1, `-` = ngoài top 100)\n")
    rk = lambda d: " ".join(f"{c}={d[c] if d[c] else '-'}" for c in "ABCD")
    e = ex["fold_helps"]
    w(f"### 1. Bỏ dấu giúp khớp: {e['qid']} \"{e['query']}\" (gõ không dấu)\n")
    for c in "AB":
        w(f"- Token {c}: `{e['tokens'][c]}`")
    w(f"- Tài liệu top 1 của A: {e['top1_A']['title']} (liên quan: {e['top1_A']['relevant']})")
    for r in e["relevant"]:
        w(f"- Tài liệu liên quan (grade {r['grade']}): {r['title']} (`{r['url']}`), rank {rk(r['rank'])}")
        for s_ in r["snippets"]:
            w(f"  - văn bản gốc: \"...{s_}...\"")
    w("- Giải thích: B giữ dấu nên token `phuc`, `khao` của truy vấn không khớp với `Phúc`, `khảo` trong tài liệu; A bỏ dấu cả hai phía nên khớp.\n")
    e = ex["fold_ambiguous"]
    w(f"### 2. Bỏ dấu gây khớp nhầm: {e['qid']} \"{e['query']}\"\n")
    w(f"- Token A: `{e['tokens']['A']}`")
    w(f"- Token B: `{e['tokens']['B']}`")
    w(f"- Rank tài liệu liên quan đầu tiên: {rk(e['first_rel_rank'])}")
    wd = e["wrong_doc"]
    w(f"- Tài liệu khớp sai: {wd['title']} (`{wd['url']}`), liên quan: {wd['relevant']}, rank {rk(wd['rank'])}")
    for t, ss in wd["snippets"].items():
        for s_ in ss:
            w(f"  - gốc `{t}`: \"...{s_}...\"")
    w("- Giải thích: sau khi bỏ dấu, `tâm`/`tạm`, `cơ quan`/`quân sự`, `Dấu`/`đâu` trùng token với truy vấn và đẩy tài liệu không liên quan lên rank 2 ở A (rank 12 ở B).\n")
    w("### 3. Âm tiết so với từ ghép\n")
    p = ex["segmentation_phrase"]
    w(f"Cụm `{p['text']}` (cụm minh họa, không phải truy vấn dev):")
    for c in "ABCD":
        w(f"- {c}: `{p[c]}`")
    w("")
    for e in ex["segmentation"]:
        w(f"**{e['qid']} \"{e['query']}\"** — rank liên quan đầu tiên {rk(e['first_rel_rank'])}")
        for c in "AC":
            w(f"- Token {c}: `{e['tokens'][c]}`")
        for r in e["relevant"][:3]:
            w(f"- Liên quan: {r['title']} (`{r['url']}`) rank {rk(r['rank'])}")
        w("")
    w("D033: tách từ ghép giúp. Bài sinh hoạt đầu khoá văn bằng 2 khóa 2026 đi từ rank 12 (A) lên 1 (C), điểm chủ yếu từ hai token `sinh_hoạt` và `đầu`. (Rank liên quan đầu tiên 8 ở A là của một tài liệu khác.) Ví dụ này yếu: cả ba tài liệu liên quan chỉ ở grade 1, hai trong số đó là của năm 2025 dù truy vấn hỏi 2026.\n")
    w("D016: tách từ ghép gây hại. pyvi tạo token sai `học_phần_nào` nên không khớp `học_phần` trong tài liệu (rank 1 xuống 4).\n")
    w("## Kết luận có giới hạn\n")
    w(meta["conclusion"])
    pathlib.Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="experiments/results/w4_term_ablation")
    ap.add_argument("--cache", help="pickle of run_all results; reused if present (pyvi on S2 takes ~10 min)")
    a = ap.parse_args(argv)
    cfg, (docs, dup, qrels, queries, judged, with_rel, missing, nraw) = setup()
    import pickle
    if a.cache and Path(a.cache).exists():
        res = pickle.load(open(a.cache, "rb"))
    else:
        res = run_all(cfg, docs, dup, queries, qrels, with_rel)
        if a.cache:
            pickle.dump(res, open(a.cache, "wb"))
    rows, rows_stop = table_rows(res, with_rel, False), table_rows(res, with_rel, True)
    st, st_stop = stats(res, with_rel, False), stats(res, with_rel, True)
    ex = build_examples(res, docs, queries, qrels)
    sub = subgroups(res, with_rel, queries)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = {"command": "python -m lumen.eval.term_ablation",
            "n_queries": len(queries), "n_judged": len(judged), "n_with_rel": len(with_rel),
            "seed": SEED, "n_boot": N_BOOT, "missing_qrels_urls": len(missing),
            "data": {"docs.jsonl": f"{len(docs)} docs, sha256[:16]={sha(cfg['paths']['docs'])}",
                     "qrels_dev.txt": f"{nraw} rows, sha256[:16]={sha('data/eval/qrels_dev.txt')}",
                     "queries_dev.tsv": f"sha256[:16]={sha('data/eval/queries_dev.tsv')}",
                     "code commit (base)": commit, "pyvi": __import__("importlib.metadata").metadata.version("pyvi"),
                     "qrels urls not found in corpus": len(missing)},
            "conclusion": CONCLUSION}
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"meta": meta, "table": rows, "table_stop": rows_stop, "stats": st, "stats_stop": st_stop, "subgroups": sub,
               "examples": ex}, open(out.with_suffix(".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_md(out.with_suffix(".md"), meta, rows, rows_stop, st, st_stop, sub, ex)
    print("wrote", out.with_suffix(".md"))


CONCLUSION = """\
- Mặc định hiện tại (A: âm tiết + bỏ dấu) cao hơn B (giữ dấu) ở mọi metric của cả S1 và S2 (nDCG@10 +0,069 và +0,053), nhưng với stop=False khoảng tin cậy 95% đều chứa 0 trên 39 truy vấn: **không có chênh lệch có ý nghĩa**. Chỉ S1 với stop=True cho A hơn B có ý nghĩa (nDCG@10 +0,117, CI [+0,045, +0,197]); đó là 1 trong nhiều phép so sánh không hiệu chỉnh đa so sánh, chỉ là gợi ý.
- A so với C (từ ghép pyvi giữ dấu): **không có chênh lệch có ý nghĩa** (S1 nDCG@10 +0,077, CI [−0,028, +0,187]; S2 −0,0002). C lại đắt hơn: từ điển lớn hơn (S1 11.807 so với 7.272; S2 47.965 so với 35.397) và build chậm hơn nhiều (S1 11,6 s so với 0,7 s; S2 614,6 s so với 4,7 s; thời gian máy dao động giữa các lần chạy, do pyvi tách cả đính kèm).
- D (từ ghép + bỏ dấu) không phân biệt được với A (S1 −0,005, S2 +0,043 nghiêng về D nhưng CI chứa 0). Với từ ghép, bỏ dấu (D) tốt hơn giữ dấu (C) có ý nghĩa ở S1 (+0,082, CI [+0,024, +0,152]) nhưng không ở S2.
- Phân nhóm cho thấy lợi thế của A so với B đến gần như hoàn toàn từ 9 truy vấn gõ không dấu (A − B = +0,380 ở S1, CI [+0,250, +0,522]; +0,337 ở S2), vì B không thể khớp truy vấn không dấu với văn bản có dấu. Trên 30 truy vấn có dấu, A hơi kém B (−0,024 ở S1, −0,033 ở S2) và CI chứa 0: bỏ dấu không cải thiện, cũng không làm hại có ý nghĩa, khi người dùng gõ đủ dấu (ví dụ 2 là cơ chế khớp nhầm có thể gây hại).
- Vì vậy bằng chứng ủng hộ giữ bỏ dấu như một biện pháp an toàn cho truy vấn thiếu dấu, nhưng không đủ để khẳng định tách âm tiết tốt hơn tách từ ghép; lý do chọn âm tiết vững hơn là chi phí và độ ổn định (pyvi có lỗi tách như `học_phần_nào`, chạy chậm, từ điển lớn hơn), không phải độ chính xác.
- Giới hạn: chỉ 39 truy vấn có tài liệu liên quan; qrels là nhãn nháp từ pooling top 10 của S0/S1/S2 trên snapshot cũ nên thiên lệch có lợi cho các hệ từ vựng và chưa được gán nhãn kép; không hiệu chỉnh đa so sánh; ví dụ 2 và 3 chọn từ per-query sau khi xem kết quả (minh họa cơ chế, không phải bằng chứng thống kê); không có truy vấn test được dùng.
"""

if __name__ == "__main__":
    main()
