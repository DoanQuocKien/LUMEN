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
    monkeypatch.setattr(report, "check_inputs", lambda paths, hashes: calls.append(paths))
    monkeypatch.setattr(report, "dev_report", lambda: calls.append("dev"))
    report.main(args)
    assert calls == [report.DEV_INPUTS, "dev"]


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
