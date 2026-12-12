import pytest

from lumen.eval.agreement import agreement


def test_aligned_agreement(tmp_path):
    qrels = tmp_path / "first"
    sheet = tmp_path / "second"
    qrels.write_text("D1 0 a 2\nD1 0 b 0\nD2 0 c 2\n")
    header = "qid\tdoc_id\tgrade\n"
    sheet.write_text(header + "D1\tb\t0\nD1\ta\t2\n")
    assert agreement(qrels, sheet, 1) == (1, 2, [])
    sheet.write_text(header + "D2\tc\t2\n")
    assert agreement(qrels, sheet, 1) == (None, 1, [])
    for bad in ["D1\ta\t2\n", "D2\tc\t\n", "D2\tc\t1\n" * 2]:
        sheet.write_text(header + bad)
        with pytest.raises(ValueError):
            agreement(qrels, sheet, 1)
