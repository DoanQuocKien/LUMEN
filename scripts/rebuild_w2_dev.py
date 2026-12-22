"""Build the pinned revised W2 first round directly from the 1,141-pair baseline."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path

from lumen.eval.agreement import GRADES, read_first, read_sheet
from lumen.eval.pool import build_pool
from lumen.eval.run import read_run

SYSTEMS = ("S0", "S1", "S2", "S4")
REPLACE = {"D040": "D040_v2", "D048": "D048_v3"}
FIELDS = ("qid", "query", "style", "notes")


def verify(data, name, manifest):
    digest = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
    if digest != manifest.get(name):
        raise ValueError(f"Missing or mismatched W2 digest for {name}")


def queries(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src, delimiter="\t")
        if reader.fieldnames != list(FIELDS):
            raise ValueError(f"Wrong query columns in {path}")
        rows = list(reader)
    if len({r["qid"] for r in rows}) != len(rows):
        raise ValueError(f"Duplicate query in {path}")
    return {r["qid"]: r for r in rows}


def ratings(blind, graded, revisions, pairs):
    cols = ("qid", "query", "doc_id", "grade", "note")
    blank, filled = read_sheet(blind, cols), read_sheet(graded, cols)
    if blank.keys() != pairs or filled.keys() != pairs:
        raise ValueError("Both worksheets must cover exactly the new top-ten union")
    labels = {}
    for key, row in filled.items():
        if blank[key] != dict(row, grade="", note="") or row["query"] != revisions[key[0]]["query"]:
            raise ValueError(f"Changed blind row for {key}")
        if row["grade"] not in GRADES or not row["note"].strip() or "[Tạm" in row["note"]:
            raise ValueError(f"Missing grade or unresolved note for {key}")
        labels[key] = row["grade"]
    return labels


def union(runs):
    return {(q, d) for q, docs in build_pool(runs, n=10).items() for d in docs}


def compare_run(frozen, replay):
    """Allow rounding at six decimals only when the ranking is identical."""
    def scores(path):
        return [(p[:4], float(p[4])) for line in path.read_text(encoding="utf8").splitlines()
                for p in [line.split()]]

    expected, fresh = scores(frozen), scores(replay)
    if len(expected) != len(fresh):
        raise ValueError(f"Different run lengths for {replay}")
    for (key, ref), (actual, score) in zip(expected, fresh):
        if key != actual or not math.isclose(score, ref, rel_tol=0, abs_tol=1.000001e-6):
            raise ValueError(f"Ranking or score drift in {replay} at {key}")
    return sum(a != b for a, b in zip(expected, fresh))


def assemble(args):
    hashes = json.loads(args.manifest.read_text(encoding="utf-8"))
    verify(args.queries.read_bytes(), "data/eval/queries_dev.tsv", hashes)
    verify(args.first.read_bytes(), "data/interim/dev_first.txt", hashes)
    original, revised = queries(args.queries), queries(args.revisions)
    if {q: r["style"] for q, r in revised.items()} != {"D040_v2": "T", "D048_v3": "X"}:
        raise ValueError("Expected D040_v2 (T) and D048_v3 (X)")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(revised[REPLACE[q]] if q in REPLACE else row for q, row in original.items())
    outputs = {"queries_dev.tsv": buf.getvalue()}
    first = read_first(args.first)
    kept = {k: g for k, g in first.items() if k[0] not in REPLACE}
    if len(first) != 1141 or len(kept) != 1092:
        raise ValueError("Wrong baseline or dropped pairs")
    incoming, runs = {}, {}
    for system in SYSTEMS:
        old = args.runs / f"{system}_w2_review.trec"
        new = args.pool / f"{system}_v3.trec"
        if args.replay:
            changed = compare_run(new, args.replay / new.name)
            print(f"{system}: identical ranks, {changed} last-decimal differences")
        verify(old.read_bytes(), "data/interim/" + old.name, hashes)
        incoming[system] = read_run(new)
        if not incoming[system].keys() <= revised.keys():
            raise ValueError(f"Unexpected query in {new}")
        runs[system] = {q: docs for q, docs in read_run(old).items() if q not in REPLACE}
        runs[system].update(incoming[system])
        rows = [line.split() for line in old.read_text(encoding="utf8").splitlines()
                if line.split()[0] not in REPLACE]
        rows.extend(line.split() for line in new.read_text(encoding="utf8").splitlines())
        rows.sort(key=lambda r: (r[0], int(r[3])))
        outputs[f"{system}_dev50.trec"] = "".join(
            " ".join(row[:5] + [system + "_dev50_v3"]) + "\n" for row in rows
        )
    pairs = union(incoming)
    if Counter(q for q, _ in pairs) != {"D040_v2": 17, "D048_v3": 26}:
        raise ValueError("Unexpected replacement pool sizes")
    merged = kept | ratings(args.pool / "blind.sheet.tsv", args.grades, revised, pairs)
    if args.replay:
        ratings(args.replay / "blind.sheet.tsv", args.grades, revised, pairs)
    top = union(runs)
    if len(top) != 1124 or not top <= merged.keys() or len(merged) != 1135:
        raise ValueError("Incomplete revised pool")
    outputs["qrels_dev.txt"] = "".join(f"{q} 0 {d} {g}\n" for (q, d), g in sorted(merged.items()))
    for name, content in outputs.items():
        verify(content.encode("utf8"), "data/interim/w2_dev/dev50/" + name, hashes)
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, help="Also verify an offline retrieval rerun")
    for arg in ("manifest", "queries", "first", "runs", "revisions", "pool", "grades", "out"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        outputs = assemble(args)
        args.out.mkdir(parents=True, exist_ok=False)
        for name, content in outputs.items():
            with (args.out / name).open("x", encoding="utf8", newline="\n") as dest:
                dest.write(content)
    except (OSError, ValueError, csv.Error, IndexError, KeyError) as exc:
        parser.error(str(exc))
    print("Verified all six files: 50 queries, 1,135 pairs, 1,124 top-ten pairs")


if __name__ == "__main__":
    main()
