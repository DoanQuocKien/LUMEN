"""Shared input checks and matched-query summaries for frozen UIT experiments."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

from lumen.eval.run import METRICS, per_query
from lumen.eval.significance import bootstrap_ci, paired_randomization


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_pairs)


def rows(path, required):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not set(required.split()) <= set(header):
            raise ValueError(f"{path}: expected unique columns including {required}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{reader.line_num}: malformed TSV")
            yield row


def queries(path, mixed=False):
    result = {}
    for row in rows(path, "qid query style" + (" source" if mixed else "")):
        q = row["qid"]
        if not q or q.split() != [q] or q in result or not row["query"].strip():
            raise ValueError(f"invalid or duplicate query {q!r}")
        if row["style"] not in set("KQNTAX"):
            raise ValueError(f"{q}: unknown style")
        if mixed:
            source = row["source"].strip()
            group = "AI" if source.startswith("AI-") else source
            if group not in {"student post", "human proposed", "AI"} or row.get("group", group) != group:
                raise ValueError(f"{q}: inconsistent source group")
            row["group"] = group
        result[q] = row
    if not result:
        raise ValueError("empty query set")
    return result


def ranking(path, questions, parents=None):
    """Validate six-field TREC input. Collapse passage hits before applying depth."""
    ranked = defaultdict(dict)
    seen = set()
    tags = set()
    with Path(path).open(encoding="utf-8-sig") as stream:
        for i, line in enumerate(stream, 1):
            fields = line.split()
            if len(fields) != 6:
                raise ValueError(f"{path}:{i}: expected six fields")
            q, _, doc, rank, score, tag = fields
            rank = int(rank)
            tags.add(tag)
            if q not in questions or rank < 1 or not math.isfinite(float(score)) or len(tags) > 1:
                raise ValueError(f"{path}:{i}: invalid query, rank, score or system")
            if (q, doc) in seen or rank in ranked[q]:
                raise ValueError(f"{q}: duplicate document or rank")
            if parents is not None and doc not in parents:
                raise ValueError(f"{q}: unknown document {doc}")
            seen.add((q, doc))
            ranked[q][rank] = parents[doc] if parents is not None else doc
    result = {}
    for q, docs in ranked.items():
        if max(docs) != len(docs):
            raise ValueError(f"{q}: non-contiguous ranks")
        result[q] = list(dict.fromkeys(docs[i] for i in sorted(docs)))[:100]
    return result


def groups(questions, mixed=False):
    yield "All", list(questions)
    for key in (["style", "group"] if mixed else ["style"]):
        buckets = defaultdict(list)
        for q, row in questions.items():
            buckets[row[key]].append(q)
        for label, ids in sorted(buckets.items()):
            yield f"{key} {label}", ids


def paired(scores, baseline, other, ids):
    a, b = [[scores[name][q]["ndcg@10"] for q in ids] for name in (baseline, other)]
    delta = [y - x for x, y in zip(a, b)]
    lo, hi = bootstrap_ci(delta)
    return (f"{other} minus {baseline} | {mean(delta):+.5f} | [{lo:+.5f}, {hi:+.5f}] "
            f"| {paired_randomization(a, b):.5f}")


def summary(questions, runs, labels, mixed=False):
    scores = {name: per_query(run, labels) for name, run in runs.items()}
    lines = ["| Scope | n | System | " + " | ".join(METRICS) +
             " | judged@10 | judged@100 | direct@10 | no_answer |",
             "|" + "---|" * (7 + len(METRICS))]
    for scope, ids in groups(questions, mixed):
        direct = [q for q in ids if 2 in labels[q].values()]
        for name, run in runs.items():
            values = [f"{mean(scores[name][q][m] for q in ids):.4f}" for m in METRICS]
            for depth in (10, 100):
                hits = [d in labels[q] for q in ids for d in run.get(q, [])[:depth]]
                values.append(f"{sum(hits)}/{len(hits)}")
            found = sum(any(labels[q].get(d) == 2 for d in run.get(q, [])[:10]) for q in direct)
            values.extend([f"{found}/{len(direct)}", str(len(ids) - len(direct))])
            lines.append(f"| {scope} | {len(ids)} | {name} | " + " | ".join(values) + " |")
    lines += ["", "MAP uses depth 100. Unjudged hits score zero. Coverage counts judged / returned hits.",
              "Direct hits use queries with a known grade 2. no_answer counts pools without a grade 2.",
              "", "## Paired nDCG@10 across all queries", "",
              "Paired bootstrap and two-sided randomization use 10,000 draws with seed 0. P-values are unadjusted.",
              "", "| Comparison | Mean difference | 95% CI | p |", "|---|---|---|---|"]
    baseline = next(iter(runs))
    for name in list(runs)[1:]:
        lines.append("| " + paired(scores, baseline, name, list(questions)) + " |")
    return lines, scores
