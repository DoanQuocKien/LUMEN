import pytest

from lumen.eval.tune import check_inputs, grid, mean_ndcg


def test_grid_sorted_best_first():
    r = grid({"a": [1, 2, 3], "b": [0, 10]}, lambda p: p["a"] + p["b"])
    assert r[0] == (13, {"a": 3, "b": 10}) and len(r) == 6


def test_explicit_subset_reports_omissions(capsys):
    search = lambda q, k: [("d1", 1.0), ("d2", 0.5)]
    labels = {"q1": {"d1": 2}}
    subset = check_inputs([("q1", "x"), ("q2", "y")], labels, {"d1"}, allow_partial=True)
    assert subset == [("q1", "x")]
    assert "queries only: ['q2']" in capsys.readouterr().out
    assert mean_ndcg(search, subset, labels) == 1.0


def test_mixed_w2_releases_rejected_even_when_counts_match():
    old = [(f"D{i:03}", "q") for i in range(1, 51)]
    revisions = {"D040": "D040_v2", "D048": "D048_v3"}
    current = [(revisions.get(q, q), text) for q, text in old]
    labels = {q: {"doc": 2} for q, _ in current}
    with pytest.raises(SystemExit) as err:
        check_inputs(old, labels, {"doc"})
    assert "matched=48" in str(err.value)
    assert "queries only: ['D040', 'D048']" in str(err.value)
    assert "qrels only: ['D040_v2', 'D048_v3']" in str(err.value)
    assert check_inputs(current, labels, {"doc"}) == current


def test_qrels_only_and_invalid_query_ids():
    labels = {"D1": {"d": 1}}
    with pytest.raises(SystemExit, match="qrels only"):
        check_inputs([("D1", "q")], {**labels, "D2": {"d": 1}}, {"d"})
    for bad in ("D1", "", "D 2", "T001"):
        with pytest.raises(SystemExit):
            check_inputs([("D1", "q"), (bad, "x")], labels, {"d"}, allow_partial=True)
    with pytest.raises(SystemExit, match="test query"):
        check_inputs([("D1", "q")], {**labels, "T001": {"d": 1}}, {"d"}, allow_partial=True)


def test_boost_params_fixed_today_is_a_date():
    import datetime as dt
    from lumen.retrieve.systems import boost_params
    assert boost_params({"boost": {"w_seq": 0.3, "today": "2026-12-06"}})["today"] == dt.date(2026, 12, 6)
    assert "today" not in boost_params({"boost": {"w_seq": 0.3}})
