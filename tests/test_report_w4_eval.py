"""Synthetic, offline checks for the historical W2 report CLI."""
import hashlib
import importlib.util
import sys
from pathlib import Path

import pytest

script = Path(__file__).resolve().parents[1] / "scripts/report_w4_eval.py"
spec = importlib.util.spec_from_file_location("w4_report", script)
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


@pytest.mark.parametrize("ranking, labels", [([], {"a": 1}), (["a"], {"a": 0})])
def test_empty_curve(ranking, labels):
    assert list(report.precision_curve(ranking, labels)) == [0] * 11


def test_interpolation_includes_boundary_and_unreachable_levels():
    labels = {"a": 1, "b": 2, "c": 2, "d": 1}
    curve = report.precision_curve(["unknown", "a", "b"], labels)
    assert list(curve) == pytest.approx([2 / 3] * 6 + [0] * 5)


def test_hash_normalizes_crlf_and_detects_reordering_and_truncation(tmp_path):
    path = tmp_path / "run"
    hashes = {path: hashlib.sha256(b"a\nb\n").hexdigest()}
    path.write_bytes(b"a\r\nb\r\n")
    report.check_inputs([path], hashes)
    for data in (b"b\na\n", b"a\n"):
        path.write_bytes(data)
        with pytest.raises(ValueError, match="SHA-256 mismatch"):
            report.check_inputs([path], hashes)


@pytest.mark.parametrize("args", [[], ["--dev-only"]])
def test_dev_needs_no_intent(monkeypatch, args):
    calls = []
    monkeypatch.setitem(sys.modules, "lumen.classify.intent", None)
    monkeypatch.setattr(report, "check_inputs", lambda paths, hashes, folder: calls.append((paths, folder)))
    monkeypatch.setattr(report, "dev_report", lambda folder: calls.append(folder))
    report.main(args)
    assert calls == [(report.DEV_INPUTS, report.REVISED), report.REVISED]


def test_fresh_build_still_uses_pinned_hash(tmp_path):
    name = (report.REVISED / "queries_dev.tsv").as_posix()
    path = tmp_path / "queries_dev.tsv"
    path.write_bytes(b"sample\r\n")
    hashes = {name: hashlib.sha256(b"sample\n").hexdigest()}
    report.check_inputs([name], hashes, tmp_path)
    path.write_bytes(b"changed\n")
    with pytest.raises(ValueError, match="SHA-256"):
        report.check_inputs([name], hashes, tmp_path)


def test_missing_classifier_fails_before_writing(monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "lumen.classify.intent", None)
    monkeypatch.setattr(report, "dev_report", lambda: pytest.fail("dev output written"))
    with pytest.raises(SystemExit) as error:
        report.main(["--with-intent"])
    assert error.value.code == 2
    assert "PR #61" in capsys.readouterr().err


def test_changed_first_round_grade(monkeypatch):
    labels = {str(i): {str(j): 1 for j in range(15)} for i in range(50)}
    labels["0"].update({str(i): 0 for i in range(15, 21)})
    newer = {q: row.copy() for q, row in labels.items()}
    newer["0"].update({str(i): 0 for i in range(21, 406)})
    newer["0"]["0"] = 2
    monkeypatch.setattr(report, "read_styles", lambda _: dict.fromkeys(labels, "Q"))
    monkeypatch.setattr(report, "read_qrels", lambda path: newer if "first" in path else labels)
    monkeypatch.setattr(report, "read_run", lambda _: {})
    with pytest.raises(ValueError, match="Earlier judgments changed"):
        report.dev_report()


def test_direct_hits_exclude_partial_and_unjudged_results():
    labels = {"a": {"x": 1, "y": 2}, "b": {"z": 2}, "c": {"m": 0}}
    runs = {"a": ["x", "y"], "c": ["unknown", "m"]}
    assert report.direct_hits(runs, labels, 1) == 0
    assert report.direct_hits(runs, labels, 10) == 1


def test_manifest_pins_both_revisions():
    import json

    hashes = json.loads(report.MANIFEST.read_text(encoding="utf8"))
    assert set(report.DEV_INPUTS) <= hashes.keys()
    names = {Path(p).name for p in report.DEV_INPUTS if Path(p).parent == report.REVISED}
    assert names == {"queries_dev.tsv", "qrels_dev.txt", *(f"{s}_dev50.trec" for s in report.SYSTEMS)}


def test_revised_inventory_rejects_previous_version_and_grade_drift(monkeypatch):
    old = {f"D{i:03}": "K" for i in range(1, 51)}
    grades = {q: {"x": 1} for q in old}
    revised = {q: s for q, s in old.items() if q not in ("D040", "D048")}
    revised.update(D040_v2="T", D048_v2="X")
    new_grades = {q: {"x": 1} for q in revised}
    monkeypatch.setattr(report, "read_styles", lambda _: revised)
    monkeypatch.setattr(report, "read_qrels", lambda _: new_grades)
    monkeypatch.setattr(report, "read_run", lambda _: {})
    with pytest.raises(ValueError, match="inventory"):
        report.revised_report_inputs(old, grades, {})
    revised["D048_v3"] = revised.pop("D048_v2")
    new_grades["D048_v3"] = new_grades.pop("D048_v2")
    new_grades["D001"]["x"] = 2
    with pytest.raises(ValueError, match="Grades changed"):
        report.revised_report_inputs(old, grades, {})


def test_published_first_round_matches_manifest():
    import csv
    import json

    release = script.parents[1] / "data/eval/w2_dev_first_round"
    hashes = json.loads(report.MANIFEST.read_text(encoding="utf8"))
    for name in ("queries_dev.tsv", "qrels_dev.txt"):
        data = (release / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(data).hexdigest() == hashes[(report.REVISED / name).as_posix()]
    with (release / "queries_dev.tsv").open(encoding="utf8", newline="") as stream:
        queries = list(csv.DictReader(stream, delimiter="\t"))
    ids = {row["qid"] for row in queries}
    assert len(queries) == len(ids) == 50
    assert {"D040_v2", "D048_v3"} <= ids
    assert not {"D040", "D048", "D048_v2"} & ids
    ratings = (release / "qrels_dev.txt").read_text(encoding="utf8").splitlines()
    pairs = {(q, doc) for q, _, doc, grade in map(str.split, ratings) if grade in {"0", "1", "2"}}
    assert len(ratings) == len(pairs) == 1135
    assert {q for q, _ in pairs} == ids


def test_adjudication_replays_exactly():
    import csv
    from collections import Counter

    first = Path("data/eval/w2_dev_first_round")
    final = Path("data/eval/w2_dev_adjudicated")
    assert (first / "queries_dev.tsv").read_text(encoding="utf8") == (final / "queries_dev.tsv").read_text(encoding="utf8")
    original = report.read_qrels(first / "qrels_dev.txt")
    after = report.adjudicated_labels(original)
    with (final / "changes.tsv").open(encoding="utf8") as stream:
        changes = list(csv.DictReader(stream, delimiter="\t"))
    assert Counter(row["stage"] for row in changes) == {"review29": 14, "review173": 2}
    assert Counter(g for ls in after.values() for g in ls.values()) == {0: 906, 1: 181, 2: 48}
    assert len(after) == 50
    changed = {(q, d) for q in original for d in original[q] if after[q][d] != original[q][d]}
    assert len(changed) == 16
    assert changed == {(row["qid"], row["doc_id"]) for row in changes}
    assert all(row["reason"].strip() for row in changes)
    assert all(row["qid"] == "D018" for row in changes if row["stage"] == "review173")
