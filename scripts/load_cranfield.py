"""Export standard Cranfield for LUMEN retrieval and evaluation."""
import csv
import json
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lumen.eval.cranfield import load_cranfield


def main():
    data = load_cranfield()
    counts = {
        "documents": len(data.docs),
        "queries": len(data.queries),
        "judgments": sum(map(len, data.qrels.values())),
    }
    if len(data.docs) != 1400 or len(data.queries) != 225 or data.queries.keys() != data.qrels.keys():
        raise ValueError(f"Unexpected Cranfield counts or missing judgments: {counts}")

    output = ROOT / "data" / "processed" / "cranfield"
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        stage = Path(tmp)
        with (stage / "docs.jsonl").open("w", encoding="utf-8") as stream:
            for doc in data.docs:
                print(json.dumps(doc, ensure_ascii=False), file=stream)
        with (stage / "queries.tsv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(["qid", "query", "style", "notes"])
            for qid, query in data.queries.items():
                writer.writerow([qid, query, "cranfield", ""])
        with (stage / "qrels.txt").open("w", encoding="utf-8") as stream:
            for qid, grades in data.qrels.items():
                for doc_id, grade in grades.items():
                    print(qid, 0, doc_id, grade, file=stream)
        manifest = {
            "dataset": "cranfield",
            "source": "https://ir-datasets.com/cranfield.html",
            "ir_datasets_version": version("ir-datasets"),
            **counts,
        }
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        for name in ("docs.jsonl", "queries.tsv", "qrels.txt", "manifest.json"):
            (stage / name).replace(output / name)
    print(f"{output}: {counts}")


if __name__ == "__main__":
    main()
