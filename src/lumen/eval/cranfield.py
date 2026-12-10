"""Shared loader for the standard Cranfield collection from ir_datasets."""
from dataclasses import dataclass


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
