"""Merge a completed blind supplement with existing qrels into a new TREC file."""
import argparse
import csv
from pathlib import Path

from lumen.eval.agreement import GRADES, read_first, read_sheet, write_qrels


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qrels", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--expected-total", type=int)
    args = parser.parse_args(argv)
    try:
        labels = read_first(args.qrels)
        supplement = read_sheet(args.sheet)
        if not supplement:
            raise ValueError("Empty supplement")
        for key, row in supplement.items():
            if key in labels or row["grade"] not in GRADES:
                raise ValueError("Repeated pair or invalid grade in supplement")
            labels[key] = row["grade"]
        if args.expected_total is not None and len(labels) != args.expected_total:
            raise ValueError(f"Expected {args.expected_total} pairs, found {len(labels)}")
        write_qrels(args.out, labels)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
