import math
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from lumen.eval.cranfield import from_dataset


class CranfieldTests(unittest.TestCase):
    def setUp(self):
        self.source = Mock()
        self.doc = SimpleNamespace(doc_id="001", title="Air", text="Flow", author="A", bib="B")
        self.source.docs_iter.return_value = [self.doc]
        self.source.queries_iter.return_value = [SimpleNamespace(query_id="09", text="Air\nflow?")]
        self.grade = SimpleNamespace(query_id="09", doc_id="001", relevance=3)
        self.source.qrels_iter.return_value = [self.grade]

    def test_preserves_source_ids_and_grade(self):
        data = from_dataset(self.source)
        self.assertEqual(data.docs[0]["body"], "Flow")
        self.assertEqual(data.queries, {"09": "Air flow?"})
        self.assertEqual(data.qrels, {"09": {"001": 3}})

    def test_unknown_reference(self):
        self.grade.doc_id = "missing"
        with self.assertRaisesRegex(ValueError, "Unknown query or document"):
            from_dataset(self.source)

    def test_duplicate_judgment(self):
        self.source.qrels_iter.return_value = [self.grade, self.grade]
        with self.assertRaisesRegex(ValueError, "Duplicate judgment"):
            from_dataset(self.source)


def test_all_queries_and_full_depth():
    from lumen.eval.cranfield import Collection, evaluate_system

    data = Collection([{"doc_id": str(i)} for i in range(12)],
                      {"1": "first", "2": "empty"}, {"1": {"11": 1}, "2": {"1": -1}})

    def search(query, depth):
        assert depth == 12
        if query == "empty":
            return []
        return [(str(i), 1 - i) for i in range(depth)]

    result = evaluate_system(search, data)
    first = result["per_query"]["1"]
    assert first["full_count"] == 12
    assert first["full_precision"] == 1 / 12
    assert first["full_recall"] == 1
    assert first["full_f1"] == 2 / 13
    assert result["mean"]["full_f1"] == 1 / 13
    assert result["mean"]["full_recall"] == 0.5
    assert all(result["per_query"]["2"]["full_" + key] == 0
               for key in ("count", "precision", "recall", "f1"))
    assert first["positive_count"] == 1
    assert first["positive_recall"] == first["top10_recall"] == 0
    assert first["top20_recall"] == 1
    assert first["top20_precision"] == first["ap"] == 1 / 12
    assert result["mean"]["ap"] == 1 / 24
    assert result["mean"]["top20_f1"] == 1 / 13


def test_full_metrics_use_actual_hits_and_include_nonpositive_scores():
    from lumen.eval.cranfield import evaluate_query

    # Both relevant hits would be lost by a strict positive-score filter.
    results = [("a", 1), ("b", 0), ("c", -1), ("unjudged", -2)]
    row = evaluate_query(results, {"a": -1, "b": 1, "c": 4, "missed": 2})
    assert row["full_count"] == 4
    assert row["full_precision"] == 0.5
    assert row["full_recall"] == 2 / 3
    assert math.isclose(row["full_f1"], 4 / 7, rel_tol=1e-14)
    assert row["positive_f1"] == 0
