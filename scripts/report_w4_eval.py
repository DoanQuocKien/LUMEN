"""Rebuild the first-round UIT report and held-out title figures from local W2 inputs."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

from lumen.eval.run import METRICS, per_query, read_qrels, read_run, read_styles
from lumen.eval.significance import bootstrap_ci, paired_randomization
from lumen.text.normalize import fold

OUT = Path("experiments/results")
SYSTEMS = ["S0", "S1", "S2", "S4"]
LEVELS = np.linspace(0, 1, 11)


MANIFEST = Path(__file__).with_name("w4_inputs.json")
DEV_INPUTS = (
    "data/eval/queries_dev.tsv", "data/eval/qrels_dev.txt", "data/interim/dev_first.txt",
    *(f"data/interim/{name}_w2_review.trec" for name in SYSTEMS),
)
INTENT_INPUTS = ("data/eval/intent_titles_review.tsv", "data/processed/w2/docs.jsonl")


def check_inputs(paths, hashes):
    """Ignore Git's CRLF conversion, but preserve ranking order and all other bytes."""
    for name in paths:
        if name not in hashes:
            raise ValueError(f"Missing SHA-256 entry for {name}")
        digest = hashlib.sha256()
        with open(name, "rb") as source:
            for line in source:
                digest.update(line.replace(b"\r\n", b"\n"))
        if digest.hexdigest() != hashes[name]:
            raise ValueError(f"W2 SHA-256 mismatch for {name}. Restore the historical input.")


def precision_curve(ranking, labels):
    total = sum(g >= 1 for g in labels.values())
    result = np.zeros(11)
    hits = 0
    for rank, doc in enumerate(ranking, 1):
        if labels.get(doc, 0) >= 1:
            hits += 1
            end = 10 * hits // total + 1
            result[:end] = np.maximum(result[:end], hits / rank)
    return result


def write_report(name, lines):
    (OUT / (name + ".md")).write_bytes(("\n".join(lines) + "\n").encode())


def dev_report():
    styles = read_styles("data/eval/queries_dev.tsv")
    initial = read_qrels("data/eval/qrels_dev.txt")
    current = read_qrels("data/interim/dev_first.txt")
    runs = {s: read_run(f"data/interim/{s}_w2_review.trec") for s in SYSTEMS}
    ids = sorted(styles)
    if len(ids) != 50 or set(initial) != set(current) or set(ids) != set(current):
        raise ValueError("Expected the same 50 W2 dev queries")
    for labels, size in [(initial, 756), (current, 1141)]:
        if sum(map(len, labels.values())) != size:
            raise ValueError("Wrong judgment snapshot")
    if any(current[q].get(d) != g for q in ids for d, g in initial[q].items()):
        raise ValueError("Earlier judgments changed")
    lines = ["# W2 dev evaluation with expanded first-round judgments", "",
             "Provisional results before independent adjudication. The rankings are fixed across both columns. Coverage counts judged pairs among returned top-ten hits, pooled across queries. Empty rankings have no hits in this denominator.", "",
             "| System | Empty / 50 | Coverage, 756 | Coverage, 1,141 | Old nDCG@10 | New nDCG@10 | Change |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    scores = {}
    pool = set()
    for name, run in runs.items():
        expected = (27, 262) if name == "S0" else (50, 5000)
        if (len(run), sum(map(len, run.values()))) != expected or any(len(r) > 100 for r in run.values()):
            raise ValueError(f"{name} does not match the W2 run size or depth")
        if set(run) - set(ids):
            raise ValueError("Run includes non-dev queries")
        pairs = [(q, d) for q in ids for d in run.get(q, [])[:10]]
        pool.update(pairs)
        old = sum(d in initial[q] for q, d in pairs)
        new = sum(d in current[q] for q, d in pairs)
        if new != len(pairs):
            raise ValueError("Missing first-round judgments")
        scores[name] = per_query(run, current)
        before = np.mean([row["ndcg@10"] for row in per_query(run, initial).values()])
        after = np.mean([row["ndcg@10"] for row in scores[name].values()])
        lines.append(f"| {name} | {len(ids)-len(run)} | {old}/{new} | {new}/{new} | {before:.4f} | {after:.4f} | {after-before:+.4f} |")
    if len(pool) != 1130:
        raise ValueError("Expected 1,130 distinct W2 top-ten pairs")
    lines += ["", "## Mean metrics by query style", "",
              "| Style | n | System | nDCG@10 | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) |",
              "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    groups = {"All": ids, **{s: [q for q in ids if styles[q] == s] for s in "KQNTAX"}}
    fig, (pr, bars) = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained")
    for group, keys in groups.items():
        for name in SYSTEMS:
            values = [np.mean([scores[name][q][m] for q in keys]) for m in METRICS]
            lines.append(f"| {group} | {len(keys)} | {name} | " + " | ".join(f"{v:.4f}" for v in values) + " |")
    for idx, (name, run) in enumerate(runs.items()):
        curves = [precision_curve(run.get(q, []), current[q]) for q in ids]
        pr.plot(LEVELS, np.mean(curves, axis=0), marker="o", label=name)
        heights = [np.mean([scores[name][q]["ndcg@10"] for q in groups[s]]) for s in "KQNTAX"]
        bars.bar(np.arange(6) + (idx-1.5)*.2, heights, width=.19, label=name)
    pr.set(xlabel="Recall", ylabel="Mean interpolated precision", title="11-point precision–recall")
    bars.set(xticks=range(6), xticklabels=list("KQNTAX"), ylabel="Mean nDCG@10", title="Ranking quality by style")
    for ax in (pr, bars):
        ax.set_ylim(0, 1)
        ax.legend(ncol=2)
    fig.suptitle("UIT W2  |  50 dev queries  |  First-round judgments")
    fig.savefig(OUT / "w4_dev_curves.png", dpi=160)
    plt.close(fig)
    lines += ["", "![Dev precision–recall and style comparison](w4_dev_curves.png)", "",
              "## Paired comparisons", "", "Each row compares the system with the preceding row. Mean intervals resample queries. Difference intervals resample the paired query differences. Two-sided paired randomization uses unadjusted p-values. Both procedures use 10,000 draws and seed 0.", "",
              "| System | Mean nDCG@10, 95% bootstrap CI | Difference, 95% bootstrap CI | p |", "|---|---|---:|---:|"]
    previous = None
    for name in SYSTEMS:
        values = [scores[name][q]["ndcg@10"] for q in ids]
        lo, hi = bootstrap_ci(values)
        pair = "— | —"
        if previous is not None:
            differences = [x - y for x, y in zip(values, previous)]
            lower, upper = bootstrap_ci(differences)
            pair = (f"{np.mean(differences):+.4f} [{lower:+.4f}, {upper:+.4f}] | "
                    f"{paired_randomization(values, previous):.5f}")
        lines.append(f"| {name} | {np.mean(values):.4f} [{lo:.4f}, {hi:.4f}] | {pair} |")
        previous = values
    lines += ["", "Completing the pool changes both the gains of retrieved documents and the ideal ranking used to normalize them. The score change measures sensitivity to judgments. Documents below rank ten can still be unjudged, especially for MAP and R@100."]
    write_report("w4_dev_first_round", lines)


def intent_report(classifier):
    IntentClassifier, OTHER, RULES = classifier

    with open("data/eval/intent_titles_review.tsv", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    labels = [name for name, _ in RULES] + [OTHER]
    with open("data/processed/w2/docs.jsonl", encoding="utf-8") as source:
        docs = {d["doc_id"]: d["title"] for d in map(json.loads, source)}
    truth = [r["reviewed_label"] for r in rows]
    if len({r["doc_id"] for r in rows}) != len(rows) or set(truth) - set(labels):
        raise ValueError("Duplicate IDs or invalid labels")
    if any(docs[r["doc_id"]] != r["title"] for r in rows):
        raise ValueError("Review sheet and corpus differ")
    held = {fold(r["title"]) for r in rows}
    train = [t for t in docs.values() if fold(t) not in held]
    model = IntentClassifier(train)
    pred = [model.predict(r["title"])[0] for r in rows]
    stats = classification_report(truth, pred, labels=labels, output_dict=True, zero_division=0)
    matrix = confusion_matrix(truth, pred, labels=labels)
    fig, (ax, bar) = plt.subplots(1, 2, figsize=(13, 6), layout="constrained")
    ax.imshow(matrix, cmap="Blues", aspect="auto")
    ax.set(xticks=range(len(labels)), yticks=range(len(labels)), yticklabels=labels,
           xlabel="Predicted label", ylabel="Reviewed label", title="Confusion matrix · document counts")
    ax.set_xticklabels(labels, rotation=45, ha="right")
    for (i, j), count in np.ndenumerate(matrix):
        ax.text(j, i, str(count), ha="center", va="center", color="white" if count > matrix.max()/2 else "#14243c")
    bars = bar.barh(labels, [stats[k]["f1-score"] for k in labels], color="#186b78")
    bar.invert_yaxis()
    bar.set(xlim=(0, 1.16), title="F1 by class", xticks=np.arange(0, 1.01, .2))
    bar.bar_label(bars, fmt="%.3f", padding=4)
    fig.savefig(OUT / "w3_intent_confusion.png", dpi=160)
    plt.close(fig)
    lines = ["# W3 intent classification on W2 titles", "",
             f"Training uses {len(train)} weakly labeled posts. Holding out {len(rows)} human-reviewed, AI-assisted titles also excluded {len(docs)-len(train)-len(rows)} additional posts with matching normalized titles. Accuracy was {stats['accuracy']:.2%}.", "",
             "| Class | Precision | Recall | F1 | Support | Predicted |", "|---|---:|---:|---:|---:|---:|"]
    for name in labels + ["macro avg", "weighted avg"]:
        row = stats[name]
        count = pred.count(name) if name in labels else "—"
        lines.append(f"| {name} | {row['precision']:.4f} | {row['recall']:.4f} | {row['f1-score']:.4f} | {int(row['support'])} | {count} |")
    lines += ["", "![Title confusion matrix and per-class F1](w3_intent_confusion.png)", "", "## Most frequent errors", ""]
    for (a,b),n in Counter((a,b) for a,b in zip(truth,pred) if a!=b).most_common(4):
        lines.append(f"- {a} → {b} ({n} titles)")
    lines += ["", "Reviewers saw the weak labels, so the reference set may retain rule bias. A title-level score cannot establish whether the S7 boost helps short queries. Compare the same S6 candidates with metadata fixed and intent weight set to 0 and 0.1 on dev."]
    write_report("w3_intent_evaluation", lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dev-only", action="store_true", help="Generate only the dev report (default)")
    mode.add_argument("--with-intent", action="store_true", help="Also evaluate titles using PR #61")
    args = parser.parse_args(argv)
    try:
        if args.with_intent:
            try:
                from lumen.classify.intent import IntentClassifier, OTHER, RULES
            except ImportError as exc:
                parser.error(f"--with-intent requires the classifier from PR #61 ({exc})")
        hashes = json.loads(MANIFEST.read_text(encoding="utf-8"))
        check_inputs(DEV_INPUTS, hashes)
        if args.with_intent:
            check_inputs(INTENT_INPUTS, hashes)
    except (OSError, ValueError) as exc:
        parser.error(f"{exc}. See docs/report_evaluation_section.md for the W2 inputs.")
    dev_report()
    if args.with_intent:
        intent_report((IntentClassifier, OTHER, RULES))


if __name__ == "__main__":
    main()
