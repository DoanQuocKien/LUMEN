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
