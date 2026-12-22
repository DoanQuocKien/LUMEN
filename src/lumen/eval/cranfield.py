"""Shared loader for the standard Cranfield collection from ir_datasets."""
import math
from dataclasses import dataclass
from statistics import mean

from lumen.eval.metrics import average_precision, interpolated_ap_11, set_metrics

CUTOFFS = (10, 20, 50, 100)


@dataclass
class Collection:
    docs: list[dict]
    queries: dict[str, str]
    qrels: dict[str, dict[str, int]]


def load_cranfield() -> Collection:
    """Download once via ir_datasets and reuse its local cache on later runs."""
    import ir_datasets

    return from_dataset(ir_datasets.load("cranfield"))


def from_dataset(dataset) -> Collection:
    """Keep the query IDs and relevance scale assigned by the same provider."""
    docs = {}
    for doc in dataset.docs_iter():
        if doc.doc_id in docs:
            raise ValueError(f"Duplicate document {doc.doc_id}")
        docs[doc.doc_id] = {
            "doc_id": doc.doc_id,
            "title": doc.title,
            "body": doc.text,
            "author": doc.author,
            "bib": doc.bib,
            "attachments": [],
        }

    queries = {}
    for query in dataset.queries_iter():
        if query.query_id in queries:
            raise ValueError(f"Duplicate query {query.query_id}")
        queries[query.query_id] = " ".join(query.text.split())

    qrels = {}
    for judgment in dataset.qrels_iter():
        qid, doc_id = judgment.query_id, judgment.doc_id
        if qid not in queries or doc_id not in docs:
            raise ValueError(f"Unknown query or document {qid}, {doc_id}")
        grades = qrels.setdefault(qid, {})
        if doc_id in grades:
            raise ValueError(f"Duplicate judgment {qid}, {doc_id}")
        grades[doc_id] = judgment.relevance
    return Collection(list(docs.values()), queries, qrels)


def evaluate_query(results, qrels):
    """Score every returned hit for the rubric, including zero and negative scores."""
    results = list(results)
    ranking = [doc for doc, score in results]
    if len(set(ranking)) != len(ranking) or any(not math.isfinite(s) for _, s in results):
        raise ValueError("Invalid ranking: duplicate document or non-finite score")
    positive = [doc for doc, score in results if score > 0]
    metrics = {
        "ap": average_precision(ranking, qrels),
        "ap11": interpolated_ap_11(ranking, qrels),
        "full_count": len(ranking),
        "positive_count": len(positive),
    }
    selections = {"full": ranking, "positive": positive}
    for k in CUTOFFS:
        selections[f"top{k}"] = ranking[:k]
    for label, docs in selections.items():
        for metric, value in set_metrics(docs, qrels).items():
            metrics[f"{label}_{metric}"] = value
    return metrics


def evaluate_system(search, collection):
    rows = {}
    for qid, text in collection.queries.items():
        results = search(text, len(collection.docs))
        rows[qid] = evaluate_query(results, collection.qrels[qid])
    averages = {key: mean(row[key] for row in rows.values()) for key in next(iter(rows.values()))}
    return {"mean": averages, "per_query": rows}
