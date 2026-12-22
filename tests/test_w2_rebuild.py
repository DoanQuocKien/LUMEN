"""Synthetic checks for the W2 revision handoff. No private materials required."""
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest

script = Path(__file__).resolve().parents[1] / "scripts/rebuild_w2_dev.py"
spec = spec_from_file_location("rebuild", script)
rebuild = module_from_spec(spec)
spec.loader.exec_module(rebuild)


def test_pinned_digest():
    manifest = {"first": hashlib.sha256(b"a\nb\n").hexdigest()}
    rebuild.verify(b"a\r\nb\r\n", "first", manifest)
    with pytest.raises(ValueError):
        rebuild.verify(b"b\na\n", "first", manifest)


@pytest.mark.parametrize("line", ["", "D Q0 other 1 0.400000 tag", "D Q0 a 2 0.400000 tag",
                                  "D Q0 a 1 0.400002 tag", "D Q0 a 1 nan tag"])
def test_replay_checks_rank_and_score(tmp_path, line):
    frozen, replay = tmp_path / "old", tmp_path / "new"
    frozen.write_text("D Q0 a 1 0.400000 tag")
    replay.write_text("D Q0 a 1 0.400001 tag")
    assert rebuild.compare_run(frozen, replay) == 1
    replay.write_text(line)
    with pytest.raises(ValueError):
        rebuild.compare_run(frozen, replay)


def test_no_grade_transfer(tmp_path):
    blank, grades = tmp_path / "blank", tmp_path / "graded"
    header = "qid\tquery\tdoc_id\tgrade\tnote\n"
    blank.write_text(header + "D\tnew\titem\t\t\n")
    args = blank, grades, {"D": {"query": "new"}}, {("D", "item")}
    grades.write_text(header + "D\tnew\titem\t0\tchecked\n")
    assert rebuild.ratings(*args) == {("D", "item"): "0"}
    for row in ["D\told\titem\t0\tchecked", "D\tnew\tother\t0\tchecked",
                "D\tnew\titem\t1\t", "D\tnew\titem\t3\tchecked"]:
        grades.write_text(header + row + "\n")
        with pytest.raises(ValueError):
            rebuild.ratings(*args)
