"""Blind judging pool: union of the top-n of several runs, shuffled, with no system or rank shown. [W2-B2]

    python -m lumen.eval.pool --runs experiments/runs/S0_*.trec experiments/runs/S2_*.trec --queries data/eval/queries_dev.tsv --n 10 --out experiments/pools/dev

Writes <out>.sheet.tsv (qid, query, doc_id, url, title, snippet, grade, note: fill grade 0/1/2) and
<out>.origin.tsv (qid, doc_id, systems: which runs contributed it; keep it away from the judges).
The order is a seeded shuffle per query, so reruns give the same sheet. Student IDs (8 digits) are masked
in snippets.
"""
import argparse
import csv
import json
import random
import re
from pathlib import Path

from lumen.eval.run import read_qrels, read_run

MSSV = re.compile(r"(?<!\d)\d{8}(?!\d)")


def build_pool(runs: dict[str, dict[str, list[str]]], n: int = 10, seed: int = 0) -> dict[str, dict[str, list[str]]]:
    """runs: system -> qid -> ranked doc ids. Returns qid -> doc_id -> [systems] in shuffled order."""
    qids = sorted({q for r in runs.values() for q in r})
    out = {}
    for q in qids:
        origin: dict[str, list[str]] = {}
        for sysname in sorted(runs):
            for d in runs[sysname].get(q, [])[:n]:
                origin.setdefault(d, []).append(sysname)
        ids = sorted(origin)
        random.Random(f"{seed}:{q}").shuffle(ids)
        out[q] = {d: origin[d] for d in ids}
    return out


def snippet(doc: dict, width: int = 300) -> str:
    text = " ".join([doc.get("body") or ""] + [a.get("text") or "" for a in doc.get("attachments", [])])
    return MSSV.sub("[MSSV]", " ".join(text.split())[:width])


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--queries", required=True)
    ap.add_argument("--docs", default="data/processed/docs.jsonl")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--out", required=True)
    ap.add_argument("--exclude-qrels", help="Only export pairs absent from this previous judging round")
    a = ap.parse_args(argv)
    runs = {Path(p).stem.split("_")[0]: read_run(p) for p in a.runs}
    if len(runs) != len(a.runs):
        raise SystemExit("two runs share a system name (file name before the first underscore)")
    docs = {}
    with open(a.docs, encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            docs[d["doc_id"]] = d
    with open(a.queries, encoding="utf-8", newline="") as f:
        queries = {r["qid"]: r["query"] for r in csv.DictReader(f, delimiter="\t")}
    pool = build_pool(runs, a.n)
    if set(pool) - set(queries):
        raise SystemExit("Run contains query IDs outside the supplied query inventory")
    if a.exclude_qrels:
        judged = read_qrels(a.exclude_qrels)
        for qid, pairs in pool.items():
            for doc_id in judged.get(qid, {}):
                pairs.pop(doc_id, None)
    unknown = sorted({d for p in pool.values() for d in p} - set(docs))
    if unknown:
        raise SystemExit(f"{len(unknown)} pooled docs are not in {a.docs}, e.g. {unknown[0]}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out + ".sheet.tsv", "w", encoding="utf-8", newline="") as fs, \
            open(a.out + ".origin.tsv", "w", encoding="utf-8", newline="") as fo:
        ws, wo = csv.writer(fs, delimiter="\t"), csv.writer(fo, delimiter="\t")
        ws.writerow(["qid", "query", "doc_id", "url", "title", "snippet", "grade", "note"])
        wo.writerow(["qid", "doc_id", "systems"])
        for q, p in pool.items():
            for d, systems in p.items():
                ws.writerow([q, queries.get(q, ""), d, docs[d]["url"], docs[d]["title"], snippet(docs[d]), "", ""])
                wo.writerow([q, d, ",".join(systems)])
    print(f"{sum(len(p) for p in pool.values())} pairs for {len(pool)} queries -> {a.out}.sheet.tsv")


if __name__ == "__main__":
    main()
