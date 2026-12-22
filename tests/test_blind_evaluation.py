import csv
import json
from pathlib import Path

import pytest

from scripts import blind_evaluation as blind
from lumen.eval.protocol import queries, ranking


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("queries").write_text("qid\tquery\tstyle\tsource\nQ1\tfee\tK\tAI-generated draft\n"
                               "Q2\thow\tQ\tstudent post\n", encoding="utf-8")
    docs = [{"doc_id": str(i), "url": f"/{i}", "title": "title"} for i in range(12)]
    docs.append(dict(docs[0], doc_id="dup", duplicate_of="0"))
    Path("docs").write_text("".join(json.dumps(d) + "\n" for d in docs))
    Path("passages").write_text('{"passage_id":"p","doc_id":"0"}')
    names = ["p", "dup"] + list(map(str, range(1, 12)))
    Path("first").write_text("".join(f"Q1 Q0 {name} {i} 1 first\n" for i, name in enumerate(names, 1)))
    Path("second").write_text("Q1 Q0 1 1 3 second\n")
    spec = {"queries": "queries", "docs": "docs", "passages": "passages", "systems": {
        name: {"run": name, "config": {"version": 1}, "empty": ["Q2"]} for name in ("first", "second")}}
    Path("spec").write_text(json.dumps(spec))
    blind.main(["prepare", "spec", "--out", "pool"])
    with Path("pool/blind.tsv").open() as stream:
        sheet = list(csv.DictReader(stream, delimiter="\t"))
    for row in sheet:
        row["grade"] = "2" if row["doc_id"] == "0" else "0"
    return sheet


def submit(sheet):
    blind.write_tsv(Path("filled"), sheet[0].keys(), (row.values() for row in reversed(sheet)))
    blind.main(["score", "pool", "filled", "--out", "result"])


def test_parent_pool_and_empty_queries(workspace):
    assert {r["doc_id"] for r in workspace} == set(map(str, range(10)))
    assert len(workspace) == 10
    assert not {"rank", "source", "system", "score"} & workspace[0].keys()
    assert "first,second" in Path("pool/private_origin.tsv").read_text()
    submit(workspace)
    report = Path("result/report.md").read_text(encoding="utf-8")
    assert "All | 2 | first | 0.5000" in report
    assert "group AI | 1 | first | 1.0000" in report
    assert "group student post" in report and "10/12" in report
    assert json.loads(Path("result/audit.json").read_text())["no_answer"] == ["Q2"]
    assert "Q1 0 0 2" in Path("result/qrels_test.txt").read_text()


@pytest.mark.parametrize("error", ["missing", "duplicate", "pending", "", "3", "stale", "query", "doc_id", "status"])
def test_reject_incomplete_or_changed_inputs(workspace, error):
    if error == "missing":
        workspace.pop()
    elif error == "duplicate":
        workspace.append(workspace[0])
    elif error == "stale":
        Path("first").write_text("")
    elif error in ("query", "doc_id"):
        workspace[0][error] = "unknown"
    elif error == "status":
        for row in workspace:
            row["status"] = "pending"
    else:
        workspace[0]["grade"] = error
    with pytest.raises(ValueError):
        submit(workspace)
    assert not Path("result").exists()


@pytest.mark.parametrize("bad", ["Q3 Q0 1 1 1 A", "Q1 Q0 x 1 1 A", "Q1 Q0 1 2 1 A",
                                 "Q1 Q0 1 1 nan A", "Q1 Q0 1 1 1 A\nQ1 Q0 1 2 1 A", "broken"])
def test_bad_run(tmp_path, bad):
    path = tmp_path / "r"
    path.write_text(bad)
    with pytest.raises(ValueError):
        ranking(path, {"Q1"}, {"1": "1"})


def test_duplicate_question_and_undeclared_missing(workspace):
    Path("second").write_text("")
    with pytest.raises(ValueError, match="empty QIDs"):
        blind.prepare(Path("spec"), Path("pool2"))
    with Path("queries").open("a") as stream:
        stream.write("Q1\tother\tK\tAI\n")
    with pytest.raises(ValueError, match="duplicate"):
        queries("queries", mixed=True)


def test_frozen_configuration_change(workspace):
    path = Path("pool/manifest.json")
    data = json.loads(path.read_text())
    data["spec"]["systems"]["first"]["config"]["version"] = 2
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="manifest changed"):
        submit(workspace)
