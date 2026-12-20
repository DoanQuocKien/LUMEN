"""Score reviewed titles against a classifier trained on the remaining corpus."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from sklearn.metrics import classification_report

from lumen.classify.intent import IntentClassifier, OTHER, RULES, weak_label
from lumen.text.normalize import fold


def error_analysis(rows, predictions, min_margin=0.3):
    """Report aggregate diagnostics and worksheet row references without copying titles."""
    if len(rows) != len(predictions) or not rows:
        raise ValueError("Expected one prediction per reviewed title")
    errors = []
    weak_correct = both_wrong = active = active_wrong = 0
    for line, (row, (label, margin)) in enumerate(zip(rows, predictions), 2):
        truth, rule = row["reviewed_label"], weak_label(row["title"])
        weak_correct += rule == truth
        eligible = label != OTHER and margin >= min_margin
        active += eligible
        if label != truth:
            both_wrong += rule != truth
            active_wrong += eligible
            errors.append(dict(row=line, actual=truth, predicted=label, rule=rule,
                               margin=round(float(margin), 6), eligible=bool(eligible)))
    counts = Counter((r["actual"], r["predicted"]) for r in errors)
    return dict(total=len(rows), correct=len(rows) - len(errors), rule_correct=weak_correct,
                both_wrong=both_wrong, min_margin=min_margin, eligible=int(active),
                eligible_wrong=int(active_wrong),
                confusions=[dict(actual=a, predicted=b, count=c) for (a, b), c in counts.most_common()],
                errors=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--errors", type=Path, help="New JSON diagnostics file with 1-based TSV row references")
    args = parser.parse_args()
    docs = {}
    with args.corpus.open(encoding="utf-8-sig") as source:
        for line in source:
            doc = json.loads(line)
            if doc["doc_id"] in docs:
                parser.error("Duplicate corpus ID")
            docs[doc["doc_id"]] = doc["title"]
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
    predictions = [clf.predict(r["title"]) for r in rows]
    print(classification_report([r["reviewed_label"] for r in rows],
                                [label for label, _ in predictions],
                                labels=labels, digits=4, zero_division=0))
    if args.errors:
        report = error_analysis(rows, predictions)
        report.update(train=len(train), excluded_overlap=len(docs) - len(rows) - len(train))
        with args.errors.open("x", encoding="utf-8") as out:
            json.dump(report, out, ensure_ascii=False, indent=2, allow_nan=False)
            out.write("\n")


if __name__ == "__main__":
    main()
