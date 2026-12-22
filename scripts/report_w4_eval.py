"""Rebuild the first-round and adjudicated UIT reports and held-out title figures from local W2 inputs."""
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
REVISED = Path("data/interim/w2_dev/dev50")
REPLACEMENTS = {"D040": "D040_v2", "D048": "D048_v3"}
DEV_INPUTS = (
    "data/eval/queries_dev.tsv", "data/eval/qrels_dev.txt", "data/interim/dev_first.txt",
    *(f"data/interim/{name}_w2_review.trec" for name in SYSTEMS),
    *((REVISED / name).as_posix() for name in
      ["queries_dev.tsv", "qrels_dev.txt", *(f"{s}_dev50.trec" for s in SYSTEMS)]),
)
INTENT_INPUTS = ("data/eval/intent_titles_review.tsv", "data/processed/w2/docs.jsonl")


def check_inputs(paths, hashes, dev_dir=REVISED):
    """Ignore Git's CRLF conversion, but preserve ranking order and all other bytes."""
    for name in paths:
        if name not in hashes:
            raise ValueError(f"Missing SHA-256 entry for {name}")
        digest = hashlib.sha256()
        path = Path(name)
        if path.parent == REVISED:
            path = dev_dir / path.name
        with path.open("rb") as source:
            for line in source:
                digest.update(line.replace(b"\r\n", b"\n"))
        if digest.hexdigest() != hashes[name]:
            raise ValueError(f"W2 SHA-256 mismatch for {path}. Restore the pinned input.")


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


def first_round():
    """Measure the effect of adding judgments while holding the original rankings fixed."""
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
    lines = ["## Historical comparison on the original questions", "",
             "Only the labels change in this comparison. Both columns use the original D040 and D048. Coverage counts judged pairs among returned top-ten hits. Empty rankings contribute no hits to that denominator.", "",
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
    return styles, current, runs, scores, lines


def revised_report_inputs(old_styles, old_labels, old_runs, dev_dir=REVISED):
    styles = read_styles(dev_dir / "queries_dev.tsv")
    labels = read_qrels(dev_dir / "qrels_dev.txt")
    runs = {s: read_run(dev_dir / f"{s}_dev50.trec") for s in SYSTEMS}
    kept = old_styles.keys() - REPLACEMENTS.keys()
    expected = {q: old_styles[q] for q in kept}
    expected.update(D040_v2="T", D048_v3="X")
    if len(kept) != 48 or styles != expected or labels.keys() != styles.keys():
        raise ValueError("Expected the revised 50-query inventory and matching qrels")
    if any(labels[q] != old_labels[q] for q in kept):
        raise ValueError("Grades changed outside D040 and D048")
    if Counter(g for docs in labels.values() for g in docs.values()) != {0: 910, 1: 177, 2: 48}:
        raise ValueError("Unexpected grade counts for the 1,135-pair revision")
    pools = {q: set() for q in styles}
    for name, run in runs.items():
        if run.keys() - styles.keys() or any(len(r) > 100 for r in run.values()):
            raise ValueError(f"Invalid query IDs or depth for {name}")
        if any(run.get(q, []) != old_runs[name].get(q, []) for q in kept):
            raise ValueError(f"{name} changed outside D040 and D048")
        for q, ranking in run.items():
            pools[q].update(ranking[:10])
    if sum(map(len, pools.values())) != 1124 or any(pools[q] - labels[q].keys() for q in styles):
        raise ValueError("Incomplete revised top-ten pool")
    for q, n in [("D040_v2", 17), ("D048_v3", 26)]:
        if len(pools[q]) != n or pools[q] != labels[q].keys():
            raise ValueError(f"Wrong replacement pool for {q}")
    return styles, labels, runs


def direct_hits(run, labels, k):
    """Count queries with a direct answer in the first k ranks, without credit for grade 1."""
    return sum(any(grades.get(d) == 2 for d in run.get(q, [])[:k]) for q, grades in labels.items())


def dev_report(dev_dir=REVISED):
    old_styles, old_labels, old_runs, before, history = first_round()
    styles, current, runs = revised_report_inputs(old_styles, old_labels, old_runs, dev_dir)
    ids = sorted(styles)
    scores = {s: per_query(runs[s], current) for s in SYSTEMS}
    counts = Counter(max(grades.values()) for grades in current.values())
    lines = ["# UIT W2 development evaluation · revised 50 queries", "",
             "The revised pool covers all 1,124 distinct top-ten pairs and retains 11 earlier judgments. "
             "B approved all 43 AI-assisted replacement grades in the 1,135 first-round judgments. For the subsequent review of 240 pairs, see [adjudicated results](w4_dev_adjudicated.md).", "",
             f"Of 50 queries, {counts[2]} have a direct answer, {counts[1]} have only partial evidence and "
             f"{counts[0]} have no positive judgment. Direct hits below require grade 2. "
             "The denominator is the set of queries with a known direct answer.", "",
             "| System | Empty / 50 | Judged top ten | Direct at 1 | Direct by 10 | Original 1,141 nDCG@10 | Revised 1,135 nDCG@10 | Change |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s, run in runs.items():
        n = sum(len(r[:10]) for r in run.values())
        old = np.mean([r["ndcg@10"] for r in before[s].values()])
        new = np.mean([r["ndcg@10"] for r in scores[s].values()])
        lines.append(f"| {s} | {len(ids)-len(run)} | {n}/{n} | {direct_hits(run, current, 1)}/{counts[2]} | "
                     f"{direct_hits(run, current, 10)}/{counts[2]} | {old:.4f} | {new:.4f} | {new-old:+.4f} |")
    lines += ["", "## Contribution of the revised questions", "",
              "The other 48 queries retain their judgments and ranks. Each change below contributes "
              "one fiftieth of its value to the macro average. The systems themselves did not change.", "",
              "| Original → revision | System | Original nDCG@10 | Revised nDCG@10 | Contribution to mean |",
              "|---|---|---:|---:|---:|"]
    for q, replacement in REPLACEMENTS.items():
        for s in SYSTEMS:
            a, b = before[s][q]["ndcg@10"], scores[s][replacement]["ndcg@10"]
            lines.append(f"| {q} → {replacement} | {s} | {a:.4f} | {b:.4f} | {(b-a)/len(ids):+.4f} |")

    final = adjudicated_labels(current)
    final_scores = {s: per_query(runs[s], final) for s in SYSTEMS}
    comparison = ["# UIT W2 · adjudicated development results", "",
                  "The 50 queries and rankings match the [first round](w4_dev_first_round.md). "
                  "Six queries account for all [16 grade changes](../../data/eval/w2_dev_adjudicated/changes.tsv). "
                  "The assessment includes 906 zeros, 181 partial grades and 48 direct answers.", "",
                  "| System | First nDCG@10 | Adjudicated nDCG@10 | Change | Direct at 1 | Direct by 10 |",
                  "|---|---:|---:|---:|---:|---:|"]
    for name in SYSTEMS:
        start, end = [np.mean([v[name][q]["ndcg@10"] for q in ids]) for v in (scores, final_scores)]
        comparison.append(f"| {name} | {start:.4f} | {end:.4f} | {end-start:+.4f} | "
                          f"{direct_hits(runs[name], final, 1)}/26 | {direct_hits(runs[name], final, 10)}/26 |")
    render_dev(styles, current, runs, scores, lines, history, "w4_dev_first_round", "w4_dev_curves.png",
               "UIT W2   /   Revised development set")
    render_dev(styles, final, runs, final_scores, comparison, [], "w4_dev_adjudicated",
               "w4_dev_adjudicated.png", "UIT W2   /   Adjudicated development set")


def adjudicated_labels(first):
    folder = Path("data/eval/w2_dev_adjudicated")
    files = [(folder / name).as_posix() for name in ("queries_dev.tsv", "qrels_dev.txt", "changes.tsv")]
    check_inputs(files, json.loads(MANIFEST.read_text(encoding="utf8")))
    final = read_qrels(folder / "qrels_dev.txt")
    rebuilt = {q: grades.copy() for q, grades in first.items()}
    with (folder / "changes.tsv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            q, doc = row["qid"], row["doc_id"]
            if rebuilt.get(q, {}).get(doc) != int(row["first_grade"]):
                raise ValueError("Ledger does not match first round")
            rebuilt[q][doc] = int(row["final_grade"])
    if rebuilt != final:
        raise ValueError("Unexpected changes outside adjudication ledger")
    return final


def render_dev(styles, current, runs, scores, lines, history, stem, plot, heading):
    ids = sorted(styles)
    lines += ["", "## Mean metrics by query style", "",
              "| Style | n | System | nDCG@10 | MRR@10 | P@5 | R@10 | R@100 | MAP (depth 100) |",
              "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    groups = {"All": ids, **{s: [q for q in ids if styles[q] == s] for s in "KQNTAX"}}
    fig, (pr, bars) = plt.subplots(1, 2, figsize=(12, 4.7))
    fig.subplots_adjust(left=.065, right=.985, bottom=.18, top=.74, wspace=.19)
    colors = ["#939DAF", "#D98421", "#2452A1", "#098074"]
    for group, keys in groups.items():
        for name in SYSTEMS:
            values = [np.mean([scores[name][q][m] for q in keys]) for m in METRICS]
            lines.append(f"| {group} | {len(keys)} | {name} | " + " | ".join(f"{v:.4f}" for v in values) + " |")
    for idx, (name, run) in enumerate(runs.items()):
        curves = [precision_curve(run.get(q, []), current[q]) for q in ids]
        pr.plot(LEVELS, np.mean(curves, axis=0), marker="osD^"[idx], markersize=4.5,
                color=colors[idx], label=name, linewidth=2)
        heights = [np.mean([scores[name][q]["ndcg@10"] for q in groups[s]]) for s in "KQNTAX"]
        bars.bar(np.arange(6) + (idx-1.5)*.2, heights, width=.185, color=colors[idx], label=name)
    pr.set(xlabel="Recall", xticks=LEVELS, ylim=(0, .85))
    pr.set_title("Mean interpolated precision", loc="left", pad=10)
    bars.set(xticks=range(6), xticklabels=[f"{s}\n(n={len(groups[s])})" for s in "KQNTAX"], ylim=(0, 1))
    bars.set_title("Mean nDCG@10 by query style", loc="left", pad=10)
    if all(max(current[q].values()) == 0 for q in groups["X"]):
        bars.text(5, .08, "No positive\ngrades", ha="center", fontsize=8, color="#485368")
    for ax in (pr, bars):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#E2E7ED", linewidth=.8)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#BAC6D3")
        ax.tick_params(length=0, pad=6, colors="#384659", labelsize=9)
    fig.text(.065, .91, heading, fontsize=16, weight="bold", color="#14243C")
    fig.text(.065, .855, "50 queries   ·   1,135 judgments   ·   D040_v2 and D048_v3", color="#485368")
    fig.legend(*pr.get_legend_handles_labels(), ncol=4, loc="upper right",
               bbox_to_anchor=(.99, .97), frameon=False)
    fig.savefig(OUT / plot, dpi=160)
    plt.close(fig)
    lines += ["", "![Dev precision–recall and style comparison](" + plot + ")", "",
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
    lines += ["", *history, "", "Expanding the original pool changed both retrieved gains and the ideal ranking. "
              "Unjudged documents below rank ten still limit MAP and R@100.", "",
              "See the [evaluation protocol](../../docs/report_evaluation_section.md) and "
              "[error analysis](../../docs/report_error_analysis.md)."]
    write_report(stem, lines)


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
    parser.add_argument("--dev-dir", type=Path, default=REVISED,
                        help="Read the same six pinned revised files from a fresh build")
    args = parser.parse_args(argv)
    try:
        if args.with_intent:
            try:
                from lumen.classify.intent import IntentClassifier, OTHER, RULES
            except ImportError as exc:
                parser.error(f"--with-intent requires the classifier from PR #61 ({exc})")
        hashes = json.loads(MANIFEST.read_text(encoding="utf-8"))
        check_inputs(DEV_INPUTS, hashes, args.dev_dir)
        if args.with_intent:
            check_inputs(INTENT_INPUTS, hashes)
    except (OSError, ValueError) as exc:
        parser.error(f"{exc}. See docs/report_evaluation_section.md for the W2 inputs.")
    dev_report(args.dev_dir)
    if args.with_intent:
        intent_report((IntentClassifier, OTHER, RULES))


if __name__ == "__main__":
    main()
