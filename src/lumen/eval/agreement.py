"""Validate a blind pool, compute unweighted kappa, then adjudicate a separate copy."""
import argparse
import csv
from pathlib import Path

GRADES = {"0", "1", "2"}
DECISIONS = ("qid", "doc_id", "first_grade", "second_grade", "final_grade", "reason")


def read_first(path):
    """Fail on repeated pairs instead of silently retaining the last grade."""
    first = {}
    with open(path, encoding="utf-8-sig") as source:
        for line_no, line in enumerate(source, 1):
            parts = line.split()
            if len(parts) != 4 or parts[3] not in GRADES:
                raise ValueError(f"Invalid first rating on line {line_no}")
            qid, _, doc, grade = parts
            if (qid, doc) in first:
                raise ValueError(f"Duplicate first rating on line {line_no}")
            first[qid, doc] = grade
    if not first:
        raise ValueError("Empty first-round qrels")
    return first


def read_sheet(path, required=("qid", "doc_id", "grade")):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, delimiter="\t")
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)) or not set(required) <= set(fields):
            raise ValueError(f"Expected unique columns including {required}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed worksheet line {reader.line_num}")
            key = row["qid"], row["doc_id"]
            if key in rows or any(len(x.split()) != 1 or x.strip() != x for x in key):
                raise ValueError(f"Duplicate or invalid pair on line {reader.line_num}")
            rows[key] = row
    return rows


def check_pool(first, rows, expected_queries, expected_pairs=None):
    selected = {qid for qid, _ in rows}
    if not selected or len(selected) != expected_queries:
        raise ValueError(f"Expected {expected_queries} queries, found {len(selected)}")
    if expected_pairs is not None and len(rows) != expected_pairs:
        raise ValueError(f"Expected {expected_pairs} pairs, found {len(rows)}")
    if set(rows) != {key for key in first if key[0] in selected}:
        raise ValueError("Each selected query needs exactly its complete first-round pool")


def check_template(first, path, queries, pairs):
    template = read_sheet(path)
    if any(row["grade"] for row in template.values()):
        raise ValueError("The original template must be blank")
    check_pool(first, template, queries, pairs)
    return template


def compare(first, second):
    from sklearn.metrics import cohen_kappa_score

    if any(grade not in GRADES for grade in second.values()):
        raise ValueError("Missing or invalid second rating")
    left = [first[key] for key in second]
    right = list(second.values())
    conflicts = sorted(key for key in second if first[key] != second[key])
    score = None if len(set(left + right)) == 1 else cohen_kappa_score(left, right)
    return score, len(second), conflicts


def read_second(first, sheet, expected_queries, template=None, expected_pairs=None):
    rows = read_sheet(sheet)
    check_pool(first, rows, expected_queries, expected_pairs)
    if template is not None:
        original = check_template(first, template, expected_queries, expected_pairs)
        if rows.keys() != original.keys():
            raise ValueError("Returned pairs differ from the assigned blind sample")
        for key, ref in original.items():
            if any(rows[key].get(col) != ref[col] for col in ("query", "url") if col in ref):
                raise ValueError("Query or URL changed from the assigned blind sample")
    return {key: row["grade"] for key, row in rows.items()}


def agreement(qrels, sheet, expected_queries, *, template=None, expected_pairs=None):
    first = read_first(qrels)
    return compare(first, read_second(first, sheet, expected_queries, template, expected_pairs))


def write_conflicts(path, first, second, conflicts):
    with open(path, "x", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(DECISIONS)
        for qid, doc in conflicts:
            writer.writerow([qid, doc, first[qid, doc], second[qid, doc], "", ""])


def adjudicate(first, second, decisions):
    """Change only disputed pairs, after checking the two original grades."""
    rows = read_sheet(decisions, DECISIONS)
    disputed = {key for key in second if first[key] != second[key]}
    if rows.keys() != disputed:
        raise ValueError("Resolve exactly the disputed pairs")
    final = first.copy()
    for key, row in rows.items():
        if (row["first_grade"], row["second_grade"]) != (first[key], second[key]):
            raise ValueError("Original grades changed in the decision sheet")
        if row["final_grade"] not in GRADES or not row["reason"].strip():
            raise ValueError("Every decision needs a valid grade and a reason")
        final[key] = row["final_grade"]
    return final


def write_qrels(path, labels):
    with open(path, "x", encoding="utf-8", newline="\n") as out:
        for (qid, doc), grade in sorted(labels.items()):
            out.write(f"{qid} 0 {doc} {grade}\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qrels", type=Path)
    parser.add_argument("sheet", type=Path, nargs="?", help="Omit to validate the blank template only")
    parser.add_argument("--queries", required=True, type=int)
    parser.add_argument("--pairs", type=int)
    parser.add_argument("--expected-total", type=int, help="Required size of the complete first round")
    parser.add_argument("--template", type=Path, help="Original, ungraded assignment")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--disagreements", type=Path, help="Export private TSV for adjudication")
    mode.add_argument("--decisions", type=Path, help="Completed adjudication TSV")
    parser.add_argument("--out", type=Path, help="New adjudicated TREC file")
    args = parser.parse_args(argv)
    if bool(args.decisions) != bool(args.out):
        parser.error("Supply --decisions and --out together")
    if (args.disagreements or args.decisions) and not (args.template and args.sheet):
        parser.error("Export requires both a returned sheet and --template")
    try:
        first = read_first(args.qrels)
        if args.expected_total is not None and len(first) != args.expected_total:
            parser.error(f"Expected {args.expected_total} first ratings, got {len(first)}")
        if not args.sheet:
            if not args.template:
                parser.error("Supply a returned sheet or --template")
            rows = check_template(first, args.template, args.queries, args.pairs)
            print(f"Blank sample verified: {args.queries} queries, {len(rows)} pairs, {len(first)} first ratings")
            return
        second = read_second(first, args.sheet, args.queries, args.template, args.pairs)
        score, total, conflicts = compare(first, second)
        print("Unweighted kappa:", "undefined" if score is None else score)
        print(f"Disagreements: {len(conflicts)}/{total}")
        if args.disagreements:
            write_conflicts(args.disagreements, first, second, conflicts)
        elif args.decisions:
            write_qrels(args.out, adjudicate(first, second, args.decisions))
        else:
            for qid, doc in conflicts:
                print(qid, doc)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
