"""Prepare blind parent-post judging sheets and score a completed frozen evaluation."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

from lumen.eval.pool import build_pool
from lumen.eval.protocol import digest, queries, ranking, read_json, rows, summary
from lumen.text.pii import scrub_student_rows

COLUMNS = "qid query doc_id url title grade note".split()


def records(path, key):
    out = {}
    with Path(path).open(encoding="utf-8-sig") as stream:
        for line in stream:
            row = json.loads(line)
            name = row[key]
            if not name or name.split() != [name] or name in out:
                raise ValueError(f"duplicate or invalid {key} {name!r}")
            out[name] = row
    return out


def collect(spec):
    questions = queries(spec["queries"], mixed=True)
    docs = records(spec["docs"], "doc_id")
    parents = {d: row.get("duplicate_of") or d for d, row in docs.items()}
    if any(parents.get(parent) != parent for parent in parents.values()):
        raise ValueError("invalid canonical document")
    if "passages" in spec:
        for pid, row in records(spec["passages"], "passage_id").items():
            if pid in parents or row["doc_id"] not in docs:
                raise ValueError(f"invalid passage mapping {pid}")
            parents[pid] = parents[row["doc_id"]]
    runs = {}
    for name, item in spec["systems"].items():
        if not re.fullmatch(r"[\w.-]+", name) or not isinstance(item["config"], dict) or not item["config"]:
            raise ValueError(f"invalid system name or empty config for {name}")
        runs[name] = ranking(item["run"], questions, parents)
        # TREC omits zero-hit queries. Require explicit confirmation of each omission.
        missing = set(questions) - runs[name].keys()
        if missing != set(item.get("empty", [])):
            raise ValueError(f"{name}: unmatched empty QIDs {sorted(missing)}")
    if not runs:
        raise ValueError("no systems")
    pool = build_pool(runs, n=10, seed=0)
    sheet = {}
    for q, hits in pool.items():
        for d in hits:
            row = docs[d]
            sheet[q, d] = [q, questions[q]["query"], d, row["url"], scrub_student_rows(row["title"])]
    return questions, runs, pool, sheet


def write_tsv(path, header, values):
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(values)


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def hashes(spec):
    paths = {key: spec[key] for key in ("queries", "docs", "passages") if key in spec}
    paths.update({"run/" + k: v["run"] for k, v in spec["systems"].items()})
    return {key: digest(path) for key, path in paths.items()}


def prepare(spec_path, out):
    spec = read_json(spec_path)
    questions, _, pool, sheet = collect(spec)
    manifest = {"spec": spec, "sha256": hashes(spec), "qids": list(questions),
                "sources": Counter(r["group"] for r in questions.values()),
                "pairs": len(sheet), "depth": 10, "seed": 0}
    out.mkdir(parents=True, exist_ok=False)
    write_tsv(out / "blind.tsv", COLUMNS, (row + ["", ""] for row in sheet.values()))
    write_tsv(out / "private_origin.tsv", ["qid", "doc_id", "systems"],
              ([q, d, ",".join(pool[q][d])] for q, d in sheet))
    manifest["blank_sha256"] = digest(out / "blind.tsv")
    save(out / "manifest.json", manifest)
    (out / "manifest.sha256").write_text(digest(out / "manifest.json"), encoding="ascii")


def validate(sheet, returned):
    labels = {}
    pending = []
    for row in rows(returned, " ".join(COLUMNS[:-1])):
        key = row["qid"], row["doc_id"]
        if key not in sheet or key in labels:
            raise ValueError(f"unexpected or duplicate pair {key}")
        if [row[k] for k in COLUMNS[:5]] != sheet[key]:
            raise ValueError(f"changed blind fields for {key}")
        grade = row["grade"].strip().lower()
        status = row.get("status", "").strip().lower()
        if status not in ("", "pending", "final"):
            raise ValueError(f"invalid status for {key}")
        if grade in ("", "pending") or status == "pending":
            pending.append(key)
        elif grade not in {"0", "1", "2"}:
            raise ValueError(f"invalid grade for {key}")
        labels[key] = grade
    missing = sheet.keys() - labels.keys()
    if missing or pending:
        raise ValueError(f"{len(missing)} missing, {len(pending)} pending. Examples {sorted(missing)[:3]} {pending[:3]}")
    return {key: int(value) for key, value in labels.items()}


def score(folder, returned, out):
    if digest(folder / "manifest.json") != (folder / "manifest.sha256").read_text(encoding="ascii").strip():
        raise ValueError("manifest changed after pooling")
    manifest = read_json(folder / "manifest.json")
    spec = manifest["spec"]
    if hashes(spec) != manifest["sha256"] or digest(folder / "blind.tsv") != manifest["blank_sha256"]:
        raise ValueError("frozen input changed")
    questions, runs, _, sheet = collect(spec)
    grades = validate(sheet, returned)
    labels = {q: {} for q in questions}
    for (q, d), grade in grades.items():
        labels[q][d] = grade
    lines, scores = summary(questions, runs, labels, mixed=True)
    out.mkdir(parents=True, exist_ok=False)
    with (out / "qrels_test.txt").open("x", encoding="utf-8", newline="\n") as stream:
        for q, d in sorted(grades):
            stream.write(f"{q} 0 {d} {grades[q,d]}\n")
    save(out / "scores.json", scores)
    save(out / "audit.json", {"manifest": digest(folder / "manifest.json"), "returned": digest(returned),
                              "qrels": digest(out / "qrels_test.txt"),
                              "no_answer": [q for q in labels if 2 not in labels[q].values()]})
    heading = ("# Mixed-source evaluation\n\nAll frozen queries contribute. Empty rankings score zero. "
               "Small source groups are descriptive. The mixture cannot estimate live student traffic.\n\n")
    (out / "report.md").write_text(heading + "\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare_cmd = sub.add_parser("prepare")
    prepare_cmd.add_argument("spec", type=Path)
    score_cmd = sub.add_parser("score")
    score_cmd.add_argument("folder", type=Path)
    score_cmd.add_argument("returned", type=Path)
    for cmd in (prepare_cmd, score_cmd):
        cmd.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        prepare(args.spec, args.out)
    else:
        score(args.folder, args.returned, args.out)


if __name__ == "__main__":
    main()
