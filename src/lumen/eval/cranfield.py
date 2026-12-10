"""Load the IR-Starting-Kit devkit used in #45 (distinct from Cranfield 1400).

Run python -m lumen.eval.cranfield PATH_TO_DEVKIT to validate and count records.
Input is UTF-8 TSV, optionally with a header. Documents contain ID, optional
title, body. Queries contain ID and text. Judgments contain qid, doc_id and
optional integer grade (default 1), or four TREC columns with iteration 0.
"""

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Collection:
    docs: list[dict[str, str]]
    queries: dict[str, str]
    qrels: dict[str, dict[str, int]]


def _rows(path: Path, widths: tuple[int, ...], headers: set[tuple[str, ...]]):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        first = True
        for number, row in enumerate(csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE), 1):
            if not row:
                continue
            fields = [field.strip() for field in row]
            if first and tuple(field.lower() for field in fields) in headers:
                first = False
                continue
            first = False
            location = f"{path}:{number}"
            if len(fields) not in widths:
                raise ValueError(f"{location}: expected {widths} columns, got {len(fields)}")
            if len(fields[0].split()) != 1 or not fields[-1]:
                raise ValueError(f"{location}: invalid ID or empty final field")
            yield location, fields


def load_cranfield(directory: str | Path) -> Collection:
    """Return LUMEN documents and string-keyed queries and relevance grades."""
    root = Path(directory)
    documents = {}
    doc_headers = {(key, *cols) for key in ("id", "doc_id", "docid")
                   for cols in (("text",), ("body",), ("title", "body"), ("title", "text"))}
    for location, row in _rows(root / "docs.tsv", (2, 3), doc_headers):
        doc_id = row[0]
        if doc_id in documents:
            raise ValueError(f"{location}: duplicate document {doc_id}")
        documents[doc_id] = {
            "doc_id": doc_id,
            "title": row[1] if len(row) == 3 else "",
            "body": row[-1],
            "attachment": "",
        }

    queries = {}
    query_headers = {(key, text) for key in ("id", "qid", "query_id")
                     for text in ("text", "query")}
    for location, (qid, query) in _rows(root / "queries.tsv", (2,), query_headers):
        if qid in queries:
            raise ValueError(f"{location}: duplicate query {qid}")
        queries[qid] = query

    qrels = {}
    rel_headers = {(key, doc, *grade) for key in ("qid", "query_id")
                   for doc in ("docid", "doc_id")
                   for grade in ((), ("grade",), ("rel",), ("relevance",))}
    rel_headers.add(("qid", "iteration", "doc_id", "grade"))
    for location, row in _rows(root / "rel.tsv", (2, 3, 4), rel_headers):
        if len(row) == 4 and row[1] != "0":
            raise ValueError(f"{location}: expected TREC iteration 0")
        qid = row[0]
        doc_id = row[2] if len(row) == 4 else row[1]
        if qid not in queries or doc_id not in documents:
            raise ValueError(f"{location}: unknown query or document {qid}, {doc_id}")
        try:
            grade = int(row[-1]) if len(row) > 2 else 1
        except ValueError as error:
            raise ValueError(f"{location}: expected an integer grade") from error
        judgments = qrels.setdefault(qid, {})
        if doc_id in judgments:
            raise ValueError(f"{location}: duplicate judgment {qid}, {doc_id}")
        judgments[doc_id] = grade

    if not documents or not queries or not qrels:
        raise ValueError(f"{root}: expected nonempty docs.tsv, queries.tsv and rel.tsv")
    return Collection(list(documents.values()), queries, qrels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        collection = load_cranfield(args.directory)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(collection.docs)} documents, {len(collection.queries)} queries, "
          f"{sum(map(len, collection.qrels.values()))} judgments, "
          f"{len(collection.queries) - len(collection.qrels)} unjudged queries")
