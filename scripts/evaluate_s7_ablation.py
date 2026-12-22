"""Compare S7 metadata alone with S7 plus intent on the adjudicated W2 dev release."""
import argparse
import hashlib
import math
from pathlib import Path
from statistics import mean

from lumen.eval.protocol import digest, groups, queries, ranking, read_json, summary
from lumen.eval.run import METRICS, read_qrels

DEV = Path(__file__).resolve().parents[1] / "data/eval/w2_dev_adjudicated"
OFF, ON = "without intent", "with intent"


def latency(path, questions):
    times = read_json(path)
    if not isinstance(times, dict) or times.keys() != questions.keys():
        raise ValueError(f"{path}: expected one latency in ms per dev QID")
    if any(type(x) not in (int, float) or not math.isfinite(x) or x < 0 for x in times.values()):
        raise ValueError(f"{path}: invalid latency")
    return times


def settings(path, weight):
    cfg = read_json(path)
    if cfg["system"] != "S7" or cfg["intent"]["w"] != weight or cfg["intent"]["min_margin"] != 0.3:
        raise ValueError(f"{path}: unexpected S7 configuration")
    for field in ("boost", "rerank", "dense", "fusion", "bm25", "expand_abbrev"):
        if field not in cfg:
            raise ValueError(f"{path}: missing {field}")
    for key in ("tag", "overrides"):
        cfg.pop(key, None)
    del cfg["intent"]["w"]
    return cfg


def chart(scopes, scores, path):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(8, 4), layout="constrained")
    ax = fig.subplots()
    for name, offset, color in [(OFF, -0.19, "#31528a"), (ON, 0.19, "#00836e")]:
        values = [mean(scores[name][q]["ndcg@10"] for q in ids) for _, ids in scopes]
        ax.bar([x + offset for x in range(len(scopes))], values, 0.37, color=color, label=name)
    ax.set_xticks(range(len(scopes)), [f"{label.split()[-1]}\nn={len(ids)}" for label, ids in scopes])
    ax.set(ylabel="Mean nDCG@10", ylim=(0, 1), title="S7 on W2 development queries")
    ax.legend(ncols=2, loc="upper center", bbox_to_anchor=(0.5, -0.15))
    fig.savefig(path, dpi=160)


def compare(questions, labels, runs, times, out, inputs):
    lines, scores = summary(questions, runs, labels)
    scopes = list(groups(questions))
    lines += ["", "## Changes by scope", "", "| Scope | " + " | ".join(METRICS) +
              " | Better | Tied | Worse |", "|" + "---|" * (4 + len(METRICS))]
    diffs = {q: scores[ON][q]["ndcg@10"] - scores[OFF][q]["ndcg@10"] for q in questions}
    for label, ids in scopes:
        changes = [f"{mean(scores[ON][q][m] - scores[OFF][q][m] for q in ids):+.5f}" for m in METRICS]
        better = sum(diffs[q] > 1e-12 for q in ids)
        worse = sum(diffs[q] < -1e-12 for q in ids)
        lines.append(f"| {label} | " + " | ".join(changes) + f" | {better} | {len(ids)-better-worse} | {worse} |")
    lines += ["", "Counts use nDCG@10 with tie tolerance 1e-12.", "", "## Latency in milliseconds",
              "", "| Scope | Statistic | Off | On | On minus off |", "|---|---|---|---|---|"]
    for label, ids in scopes:
        for stat, fn in (("mean", mean), ("p95", lambda xs: sorted(xs)[math.ceil(.95 * len(xs)) - 1])):
            a, b = [fn([times[name][q] for q in ids]) for name in (OFF, ON)]
            lines.append(f"| {label} | {stat} | {a:.3f} | {b:.3f} | {b-a:+.3f} |")
    lines += ["", "## Queries ordered by nDCG@10 change", "",
              "| QID | Style | Off | On | Change | Time change (ms) |", "|---|---|---|---|---|---|"]
    for q in sorted(diffs, key=lambda q: (-diffs[q], q)):
        lines.append(f"| {q} | {questions[q]['style']} | {scores[OFF][q]['ndcg@10']:.5f} | "
                     f"{scores[ON][q]['ndcg@10']:.5f} | {diffs[q]:+.5f} | {times[ON][q]-times[OFF][q]:+.3f} |")
    lines += ["", "## Inputs (SHA-256)", ""] + [f"- {k} ({p.name}) `{digest(p)}`" for k, p in inputs.items()]
    out.mkdir(parents=True, exist_ok=False)
    chart(scopes, scores, out / "styles.png")
    heading = "# W2 dev · S7 intent ablation\n\nw = 0 vs 0.1, min_margin = 0.3.\n\n![Paired means](styles.png)\n\n"
    (out / "report.md").write_text(heading + "\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("off", "on", "off-ms", "on-ms", "out"):
        parser.add_argument("--" + flag, required=True, type=Path)
    args = parser.parse_args(argv)
    qp, rp = DEV / "queries_dev.tsv", DEV / "qrels_dev.txt"
    for path, expected in [
        (qp, "655a82bc6d4bcc4cd7c5b4d01dba82f475bfda13af10578aa6a8db425f0dd0bc"),
        (rp, "90b96a763f4576bbfe69f5840e15a6dca130b04819647fdde765862b9bc10409"),
    ]:
        if hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest() != expected:
            raise ValueError(f"{path}: unexpected W2 release")
    questions, labels = queries(qp), read_qrels(rp)
    if len(questions) != 50 or labels.keys() != questions.keys() or sum(map(len, labels.values())) != 1135:
        raise ValueError("expected the W2 adjudicated dev release")
    if args.off.resolve() == args.on.resolve() or args.off_ms.resolve() == args.on_ms.resolve():
        raise ValueError("supply separate runs and timings for each variant")
    c0, c1 = args.off.with_suffix(".json"), args.on.with_suffix(".json")
    if settings(c0, 0) != settings(c1, 0.1):
        raise ValueError("S7 settings differ beyond intent weight")
    runs = {OFF: ranking(args.off, questions), ON: ranking(args.on, questions)}
    for q in questions:
        if not runs[OFF].get(q) or set(runs[OFF][q]) != set(runs[ON].get(q, [])):
            raise ValueError(f"{q}: missing or unmatched S7 candidates, export both at depth 100")
    times = {OFF: latency(args.off_ms, questions), ON: latency(args.on_ms, questions)}
    compare(questions, labels, runs, times, args.out, {**{k: v for k, v in vars(args).items() if k != "out"},
            "off config": c0, "on config": c1, "queries": qp, "qrels": rp})


if __name__ == "__main__":
    main()
