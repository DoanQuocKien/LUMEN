import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

from lumen.retrieve import systems


def test_s7_latency_in_ms_includes_empty_hits(monkeypatch, tmp_path, capsys):
    clock = iter([1.0, 1.125, 2.0, 2.5])
    monkeypatch.setattr(systems, "time", SimpleNamespace(
        perf_counter=lambda: next(clock), strftime=lambda fmt: "same"))
    monkeypatch.setattr(systems, "load_docs", lambda cfg: [])
    monkeypatch.setattr(systems, "load_queries", lambda p: [("D040_v2", "x"), ("D048_v3", "y")])
    monkeypatch.setattr(systems, "build", lambda *args: lambda q, k: [("a", 1)] if q == "x" else [])
    systems.main(["--system", "S7", "--set", f"paths.runs={tmp_path.as_posix()}"])
    path = Path(capsys.readouterr().out.strip())
    assert path.read_text().split() == ["D040_v2", "Q0", "a", "1", "1.000000", path.stem]
    assert json.loads(path.with_suffix(".ms.json").read_text()) == {"D040_v2": 125, "D048_v3": 500}
    assert json.loads(path.with_suffix(".json").read_text())["k"] == 100


@pytest.mark.parametrize("suffix", [".json", ".ms.json", ".trec"])
def test_never_overwrite_even_partial_run(tmp_path, suffix):
    old = tmp_path / ("run" + suffix)
    old.write_text("preserve")
    new = systems.save_run(tmp_path, "run", {"D1": [("a", 1)]}, {}, {"D1": 42})
    assert old.read_text() == "preserve"
    assert new.name == "run-1.trec"
    assert new.read_text().split()[-1] == new.stem
    assert len(list(tmp_path.iterdir())) == 4


def test_concurrent_runs_keep_matching_sidecars(tmp_path):
    def save(i):
        return systems.save_run(tmp_path, "S7-same", {"q": [(str(i), 1)]}, {"i": i}, {"q": i})

    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = list(pool.map(save, range(4)))
    assert len(set(paths)) == 4
    for i, path in enumerate(paths):
        assert json.loads(path.with_suffix(".json").read_text())["i"] == i
        assert json.loads(path.with_suffix(".ms.json").read_text())["q"] == i
        assert path.read_text().split()[2] == str(i)


def test_reject_duplicate_qid_before_search(monkeypatch):
    monkeypatch.setattr(systems, "load_queries", lambda p: [("D1", "x"), ("D1", "y")])
    monkeypatch.setattr(systems, "load_docs", lambda cfg: pytest.fail("unexpected build"))
    with pytest.raises(SystemExit):
        systems.main(["--system", "S7"])


def test_trec_error_cleans_up_only_new_files(tmp_path):
    old = tmp_path / "run.json"
    old.write_text("preserve")
    with pytest.raises(TypeError):
        systems.save_run(tmp_path, "run", {"D1": [("a", None)]}, {}, {"D1": 1})
    assert list(tmp_path.iterdir()) == [old]
    assert old.read_text() == "preserve"
