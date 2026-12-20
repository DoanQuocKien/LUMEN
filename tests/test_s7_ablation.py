import json
from pathlib import Path

import pytest

from scripts import evaluate_s7_ablation as s7
from lumen.eval.protocol import queries


@pytest.fixture
def experiment(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    questions = queries(s7.DEV / "queries_dev.tsv")
    labels = s7.read_qrels(s7.DEV / "qrels_dev.txt")
    for tag, weight in (("off", 0), ("on", 0.1)):
        cfg = dict(system="S7", intent=dict(w=weight, min_margin=0.3), boost={}, rerank={"depth": 50},
                   dense={}, fusion={}, bm25={}, expand_abbrev=False)
        Path(tag + ".json").write_text(json.dumps(cfg))
        Path(tag + ".ms").write_text(json.dumps({q: i + bool(weight) for i, q in enumerate(questions, 1)}))
        with Path(tag + ".trec").open("w") as stream:
            for q in reversed(list(questions)):
                docs = sorted(labels[q], key=labels[q].get, reverse=bool(weight))
                for i, d in enumerate(docs, 1):
                    stream.write(f"{q} Q0 {d} {i} 0 S7\n")
    return "--off off.trec --on on.trec --off-ms off.ms --on-ms on.ms --out out".split()


def test_synthetic_ablation(experiment):
    s7.main(experiment)
    report = Path("out/report.md").read_text(encoding="utf-8")
    assert "All | p95 | 48.000 | 49.000 | +1.000" in report
    assert "95% CI" in report and "D040_v2" in report and "D048_v3" in report
    assert all(f"style {s} |" in report for s in "KQNTAX")
    assert Path("out/styles.png").read_bytes().startswith(b"\x89PNG")


@pytest.mark.parametrize("error", ["missing", "latency", "config", "weight"])
def test_unpaired_inputs(experiment, error):
    if error == "missing":
        Path("on.trec").write_text("")
    elif error == "latency":
        Path("on.ms").write_text("{}")
    else:
        cfg = json.loads(Path("on.json").read_text())
        if error == "config":
            cfg["rerank"]["depth"] = 25
        else:
            cfg["intent"]["w"] = 0
        Path("on.json").write_text(json.dumps(cfg))
    with pytest.raises(ValueError):
        s7.main(experiment)
    assert not Path("out").exists()
