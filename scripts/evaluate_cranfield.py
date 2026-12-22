"""Run all four retrieval systems on standard Cranfield, from the repository root."""
import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

from _common import load_config, resolve
from lumen.eval.cranfield import CUTOFFS, evaluate_system, load_cranfield
from lumen.retrieve.systems import build

SYSTEMS = ("S1", "S2", "S3", "S4")
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
WEIGHTS_SHA256 = "b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38"


def model_path(local):
    from huggingface_hub import snapshot_download

    path = local or Path(snapshot_download(
        "BAAI/bge-m3", revision=REVISION,
        allow_patterns=["*.json", "sentencepiece.bpe.model", "pytorch_model.bin"],
    ))
    digest = hashlib.sha256()
    with (path / "pytorch_model.bin").open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != WEIGHTS_SHA256:
        raise ValueError(f"Expected BGE-M3 weights from revision {REVISION}")
    return str(path.resolve())


def markdown(report):
    info = report["dataset"]
    lines = [
        "# W4-A1 · Standard Cranfield",
        "",
        f"[Cranfield](https://ir-datasets.com/cranfield.html) via ir_datasets {info['version']}. "
        f"{info['documents']:,} documents, {info['queries']} queries, {info['judgments']:,} judgments.",
        "",
        "Run `python scripts/evaluate_cranfield.py` from the repository root after installing requirements.",
        "All columns are arithmetic means over all queries. Grades 1–4 are relevant. "
        "Grade −1 and unjudged documents count as non-relevant. Empty denominators score zero. "
        f"{info['no_positive']} queries have no positive judgment. F1 is computed per query before averaging.",
        "",
        "## Full returned rankings",
        "",
        "MAP, precision, recall and F1 use every returned document, with no cutoff or score filter.",
        "",
        "| System | MAP | Precision | Recall | F1 | Mean returned | 11-point MAP | Mean scoring above zero |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for system, result in report["systems"].items():
        row = result["mean"]
        lines.append(f"| {system} | {row['ap']:.6f} | {row['full_precision']:.6f} | "
                     f"{row['full_recall']:.6f} | {row['full_f1']:.6f} | {row['full_count']:.2f} | "
                     f"{row['ap11']:.6f} | {row['positive_count']:.2f} |")
    lines.extend([
        "",
        "## Supplementary thresholds and cutoffs",
        "",
        "| System | Selection | Precision | Recall | F1 |",
        "|---|---|---:|---:|---:|",
    ])
    for system, result in report["systems"].items():
        row = result["mean"]
        for key in ["positive", *(f"top{k}" for k in CUTOFFS)]:
            label = "score > 0" if key == "positive" else key
            values = [row[f"{key}_{m}"] for m in ("precision", "recall", "f1")]
            lines.append(f"| {system} | {label} | " + " | ".join(f"{v:.6f}" for v in values) + " |")
    lines.extend([
        "",
        "## Protocol and limitations",
        "",
        "Each system receives the full corpus size as its depth. S1 and S2 return lexical matches only. "
        "S3 and S4 retain zero and negative scores for ranking. Ties use ascending string document ID. "
        "AP divides by all known relevant documents. Interpolated AP averages the best precision "
        "at or above each recall level from 0 to 1 in tenths, with zero for unreachable levels.",
        "",
        "Positive-score sets use a strict threshold. Top-N sets take up to N results regardless of sign. "
        "Precision divides by the actual set size. Score scales differ across systems, so a positive "
        "cosine may select most of the corpus. These supplementary selections do not affect the full ranking metrics.",
        "",
        "S1–S3 use LUMEN lowercase word tokens on English text without stopword removal. "
        "BM25F uses k1=1.2 and b=0.75 with title/body weights 1/1 (S1) and 3/1 (S2). "
        "S3 uses TF-IDF and 200 SVD components (seed 0). S4 uses the BGE-M3 tokenizer, "
        "a 512-token limit and maximum cosine over title and 200-word passages with 30-word overlap. "
        "Only title and abstract are indexed. See the JSON for versions and per-query scores.",
    ])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, help="Local copy of the documented BGE-M3 revision")
    args = parser.parse_args()
    data = load_cranfield()
    if len(data.docs) != 1400 or len(data.queries) != 225 or data.qrels.keys() != data.queries.keys():
        raise ValueError("Expected 1,400 documents and 225 judged Cranfield queries")
    cfg = load_config()
    report = {
        "dataset": {
            "source": "https://ir-datasets.com/cranfield.html",
            "version": version("ir-datasets"),
            "documents": len(data.docs),
            "queries": len(data.queries),
            "judgments": sum(map(len, data.qrels.values())),
            "no_positive": sum(max(row.values()) < 1 for row in data.qrels.values()),
        },
        "versions": {lib: version(lib) for lib in (
            "numpy", "scikit-learn", "torch", "sentence-transformers", "transformers"
        )},
        "config": {key: cfg[key].copy() for key in ("bm25", "lsi", "dense")},
        "model_revision": REVISION,
        "systems": {},
    }
    for name in SYSTEMS:
        print(f"Running {name}", flush=True)
        if name == "S4":
            cfg["dense"]["model"] = model_path(args.model_dir)
        search = build(name, data.docs, cfg)
        result = evaluate_system(search, data)
        report["systems"][name] = result
        print(f"{name} MAP {result['mean']['ap']:.6f}", flush=True)

    output = resolve("experiments/results/w4_cranfield")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.with_suffix(".json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    output.with_suffix(".md").write_text(markdown(report), encoding="utf-8")


if __name__ == "__main__":
    main()
