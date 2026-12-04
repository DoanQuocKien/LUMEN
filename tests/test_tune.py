from lumen.eval.tune import grid, mean_ndcg


def test_grid_sorted_best_first():
    r = grid({"a": [1, 2, 3], "b": [0, 10]}, lambda p: p["a"] + p["b"])
    assert r[0] == (13, {"a": 3, "b": 10}) and len(r) == 6


def test_mean_ndcg_skips_unjudged_and_perfect_is_one():
    search = lambda q, k: [("d1", 1.0), ("d2", 0.5)]
    assert mean_ndcg(search, [("q1", "x"), ("q2", "y")], {"q1": {"d1": 2}}) == 1.0
