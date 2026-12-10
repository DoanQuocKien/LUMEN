import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from lumen.eval.cranfield import load_cranfield


class CranfieldTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.write("docs", "doc_id\ttitle\tbody\n001\tAir\tAir flow\n")
        self.write("queries", "qid\tquery\n09\tAir?\n11\tLift?\n")

    def write(self, name, content):
        (self.root / f"{name}.tsv").write_text(content, encoding="utf-8-sig")

    def test_preserves_ids_and_unjudged_queries(self):
        self.write("rel", "qid\tdoc_id\tgrade\n09\t001\t2\n")
        data = load_cranfield(self.root)
        self.assertEqual(data.docs[0]["title"], "Air")
        self.assertEqual(data.queries["11"], "Lift?")
        self.assertEqual(data.qrels, {"09": {"001": 2}})

    def test_headerless_binary_and_trec(self):
        self.write("docs", "001\tAir flow\n")
        self.write("rel", "09\t001\n11\t0\t001\t0\n")
        data = load_cranfield(self.root)
        self.assertEqual(data.docs[0]["body"], "Air flow")
        self.assertEqual(data.qrels, {"09": {"001": 1}, "11": {"001": 0}})

    def test_rejects_invalid_judgments(self):
        for row in ("09\tmissing", "missing\t001", "09\t001\tbad", "09\t001", "09"):
            with self.subTest(row=row):
                self.write("rel", f"09\t001\n{row}\n")
                with self.assertRaisesRegex(ValueError, "rel.tsv:2"):
                    load_cranfield(self.root)
