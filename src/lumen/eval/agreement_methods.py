"""Summarize a returned W2 worksheet by rating method before adjudication."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from lumen.eval.agreement import GRADES, check_template, compare, read_first, read_sheet

FIRST_SHA256 = "90c2904d7509af813cad111788b2c6cbcc7c7d8347fe99bc87b2d5871df3a143"
METHODS = ("manual", "rule", "ai_reviewed", "ai_unread")
EXPOSURE = ("none", "seen", "unknown")
COLUMNS = ("qid", "doc_id", "query", "url", "grade", "method", "status", "first_seen", "ai_seen")


def issue58_rows(path, blank):
    """Adapt the specific TSV in issue #58, keeping temporary grades out of kappa."""
    methods = {
        ("hand", "final"): "manual", ("hand", "pending"): "manual",
        ("rule", "final"): "rule", ("ai_screen", "ai_screened_confirmed"): "ai_reviewed",
        ("ai_screen", "ai_screened_unread"): "ai_unread",
    }
    rows = {}
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != ["qid", "doc_key", "item", "grade", "provenance", "status", "note"]:
            raise ValueError("Expected the original #58 TSV header")
        for row in reader:
            key = row["qid"], row["doc_key"]
            method = methods.get((row["provenance"], row["status"]))
            if (None in row or None in row.values() or key not in blank or key in rows or
                    not row["item"] or row["item"] in seen or not method or row["grade"] not in GRADES):
                raise ValueError(f"Invalid #58 entry on line {reader.line_num}")
            seen.add(row["item"])
            pending = row["status"] == "pending"
            if (pending or method == "ai_unread") and row["grade"] != "0":
                raise ValueError("Expected zero placeholder or retained AI zero")
            rows[key] = dict(blank[key], method=method, grade="" if pending else row["grade"],
                             status="pending" if pending else "final",
                             first_seen="none" if method == "manual" else "unknown",
                             ai_seen="unknown" if method == "rule" else "seen")
    return rows


def summarize(first, template, returned, queries=10, pairs=240, *, issue58=False):
    blank = check_template(first, template, queries, pairs)
    rows = issue58_rows(returned, blank) if issue58 else read_sheet(returned, COLUMNS)
    if rows.keys() != blank.keys():
        raise ValueError("Returned keys differ from the assigned sample")
    groups = {method: {} for method in METHODS}
    groups["mixed"] = {}
    pending = Counter()
    for key, row in rows.items():
        if any(row[field] != blank[key][field] for field in ("query", "url")):
            raise ValueError(f"Changed query or URL for {key}")
        method = row["method"]
        if method not in METHODS or any(row[col] not in EXPOSURE for col in ("first_seen", "ai_seen")):
            raise ValueError(f"Unknown method or exposure for {key}")
        status, grade = row["status"], row["grade"]
        if status == "pending" and grade == "":
            pending[method] += 1
            pending["mixed"] += 1
        elif status == "final" and grade in GRADES:
            groups[method][key] = grade
            groups["mixed"][key] = grade
        else:
            raise ValueError(f"Expected pending with blank grade or final with 0/1/2 for {key}")

    report = {}
    for method, ratings in groups.items():
        kappa, n, conflicts = compare(first, ratings) if ratings else (None, 0, [])
        report[method] = {
            "n": n, "pending": pending[method], "queries": len({k[0] for k in ratings}),
            "kappa": kappa, "disagreements": len(conflicts),
            "agreement": (n - len(conflicts)) / n if n else None,
            "disagreements_by_query": dict(sorted(Counter(q for q, _ in conflicts).items())),
            "exposure": {col: dict(Counter(rows[k][col] for k in ratings))
                         for col in ("first_seen", "ai_seen")},
        }
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qrels", type=Path)
    parser.add_argument("returned", type=Path)
    parser.add_argument("--template", type=Path, default=Path("data/eval/dev_second_judge.tsv"))
    parser.add_argument("--issue58", action="store_true", help="Read the original #58 comment TSV")
    args = parser.parse_args(argv)
    try:
        canonical = args.qrels.read_text(encoding="utf-8-sig").encode("utf-8")
        if hashlib.sha256(canonical).hexdigest() != FIRST_SHA256:
            raise ValueError("Expected the revised 1,135-pair first round from #70")
        first = read_first(args.qrels)
        result = summarize(first, args.template, args.returned, issue58=args.issue58)
        print(json.dumps({"interpretation": "Descriptive only. Mixed methods do not establish independent human agreement.",
                          "groups": result}, allow_nan=False, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
