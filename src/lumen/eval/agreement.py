"""Compute unweighted agreement on complete, independently judged query pools."""
import argparse
import csv
from pathlib import Path

from sklearn.metrics import cohen_kappa_score


def agreement(qrels, sheet, expected_queries):
    first = {}
    for line in Path(qrels).read_text(encoding="utf-8-sig").splitlines():
        qid, _, doc, grade = line.split()
        key = qid, doc
        if key in first or grade not in {"0", "1", "2"}:
            raise ValueError(f"Duplicate or invalid first rating: {key}")
        first[key] = grade
    second = {}
    with open(sheet, encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            key = row["qid"], row["doc_id"]
            if key in second or row["grade"] not in {"0", "1", "2"}:
                raise ValueError(f"Duplicate, missing or invalid second rating: {key}")
            second[key] = row["grade"]
    selected = {qid for qid, doc in second}
    if not selected or len(selected) != expected_queries:
        raise ValueError(f"Expected {expected_queries} queries, found {len(selected)}")
    if set(second) != {key for key in first if key[0] in selected}:
        raise ValueError("The two judges must cover identical pairs for each selected query")
    left = [first[key] for key in second]
    right = list(second.values())
    conflicts = [key for key in second if first[key] != second[key]]
    score = None if len(set(left + right)) == 1 else cohen_kappa_score(left, right)
    return score, len(second), conflicts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qrels")
    parser.add_argument("sheet")
    parser.add_argument("--queries", required=True, type=int)
    args = parser.parse_args()
    try:
        score, total, conflicts = agreement(args.qrels, args.sheet, args.queries)
    except ValueError as exc:
        parser.error(str(exc))
    print("Unweighted kappa:", "undefined" if score is None else score)
    print(f"Disagreements: {len(conflicts)}/{total}")
    for qid, doc in conflicts:
        print(qid, doc)


if __name__ == "__main__":
    main()
