"""Score reviewed titles against a classifier trained on the remaining corpus."""
import argparse
import csv
import json
from pathlib import Path

from sklearn.metrics import classification_report

from lumen.classify.intent import IntentClassifier, OTHER, RULES
from lumen.text.normalize import fold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("review", type=Path)
    args = parser.parse_args()
    docs = {d["doc_id"]: d["title"] for d in
            map(json.loads, args.corpus.read_text(encoding="utf-8").splitlines())}
    with args.review.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    labels = [name for name, _ in RULES] + [OTHER]
    held_out = {r["doc_id"] for r in rows}
    if not rows or len(held_out) != len(rows) or any(
        docs.get(r["doc_id"]) != r["title"] or r["reviewed_label"] not in labels for r in rows
    ):
        parser.error("Complete all reviewed_label cells and verify unique IDs and matching titles.")
    # A repost can have a different ID but the same classifier input.
    held_titles = {fold(row["title"]) for row in rows}
    train = [title for title in docs.values() if fold(title) not in held_titles]
    print(f"Train: {len(train)} documents, review: {len(rows)} documents")
    clf = IntentClassifier(train)
    print(classification_report([r["reviewed_label"] for r in rows],
                                [clf.predict(r["title"])[0] for r in rows],
                                labels=labels, digits=4, zero_division=0))


if __name__ == "__main__":
    main()
