import math

from lumen.eval.metrics import (average_precision, ndcg_at_k, precision_at_k,
                                recall_at_k, reciprocal_rank)

RUN = ["d1", "d2", "d3", "d4"]
QRELS = {"d2": 2, "d4": 1, "d9": 1}  # d9 relevant but never retrieved


def test_precision_recall():
    assert precision_at_k(RUN, QRELS, 2) == 0.5
    assert math.isclose(recall_at_k(RUN, QRELS, 4), 2 / 3)


def test_rr_and_ap():
    assert reciprocal_rank(RUN, QRELS) == 0.5
    assert math.isclose(average_precision(RUN, QRELS), (1 / 2 + 2 / 4) / 3)


def test_ndcg_perfect_and_empty():
    assert ndcg_at_k(["d2", "d4", "d9"], QRELS, 3) == 1.0
    assert ndcg_at_k(RUN, {}, 10) == 0.0


def test_set_metrics_ignore_duplicates_and_nonpositive_grades():
    from lumen.eval.metrics import set_metrics

    grades = {"a": 4, "b": 1, "c": -1, "d": 0}
    scores = set_metrics(["a", "a", "c", "d", "unknown"], grades)
    assert scores == {"precision": 0.25, "recall": 0.5, "f1": 1 / 3}
    assert set_metrics([], grades) == dict.fromkeys(scores, 0.0)
    assert set_metrics(["a"], {}) == dict.fromkeys(scores, 0.0)


def test_interpolated_ap_envelope_and_missing_recall():
    from lumen.eval.metrics import interpolated_ap_11

    grades = {"a": 1, "b": 2, "c": 3}
    # Precision rises from 1/2 to 2/3. Recall levels 0.7 through 1 are unreachable.
    assert math.isclose(interpolated_ap_11(["x", "a", "b"], grades), 7 * (2 / 3) / 11)
    assert interpolated_ap_11(["a", "b", "c"], grades) == 1
    assert interpolated_ap_11(["x"], {}) == 0
    assert interpolated_ap_11(["a"], {"a": 1, "b": 1}) == 6 / 11
