"""Merge a completed blind supplement with existing qrels into a new TREC file."""
import argparse
import csv
from pathlib import Path

from lumen.eval.run import read_qrels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qrels", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    labels = read_qrels(args.qrels)
    with args.sheet.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            qid, doc, grade = row["qid"], row["doc_id"], row["grade"]
            if not qid or not doc or grade not in {"0", "1", "2"}:
                parser.error(f"Missing or invalid rating for {qid} {doc}")
            if doc in labels.setdefault(qid, {}):
                parser.error(f"Repeated pair: {qid} {doc}")
            labels[qid][doc] = int(grade)
    with args.out.open("x", encoding="utf-8", newline="\n") as out:
        for qid, docs in sorted(labels.items()):
            for doc, grade in sorted(docs.items()):
                out.write(f"{qid} 0 {doc} {grade}\n")


if __name__ == "__main__":
    main()
