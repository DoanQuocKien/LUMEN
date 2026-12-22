"""Exercise the complete CLI without real second-judge grades."""
import csv
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest

from lumen.eval.agreement import agreement, main, read_first

HEADER = "qid\tdoc_id\tgrade\n"


@pytest.fixture
def pool(tmp_path):
    first, blank, second = (tmp_path / name for name in ("first.txt", "blank.tsv", "second.tsv"))
    first.write_text("D1 0 a 0\nD1 0 b 1\nD1 0 c 2\nD2 0 x 1\nD2 0 y 0\nD2 0 z 1\n")
    blank.write_text(HEADER + "D1\ta\t\nD1\tb\t\nD1\tc\t\n")
    second.write_text(HEADER + "D1\tc\t2\nD1\tb\t2\nD1\ta\t0\n", encoding="utf-8-sig")
    return first, blank, second


def test_validate_without_rating(pool, capsys):
    first, blank, _ = pool
    main([str(first), "--template", str(blank), "--queries", "1", "--pairs", "3"])
    output = capsys.readouterr().out
    assert "3 pairs" in output and "kappa" not in output


def test_reject_other_round_even_when_sample_matches(pool, capsys):
    first, blank, second = pool
    args = ["--template", str(blank), "--queries", "1", "--pairs", "3", "--expected-total"]
    main([str(first), *args, "6"])
    for sheets in ([], [str(second)]):
        with pytest.raises(SystemExit):
            main([str(first), *sheets, *args, "7"])
        assert "Expected 7 first ratings, got 6" in capsys.readouterr().err


def test_round_trip(pool, tmp_path, capsys):
    first, blank, second = pool
    originals = [p.read_bytes() for p in pool]
    args = [str(first), str(second), "--template", str(blank), "--queries", "1", "--pairs", "3"]
    assert agreement(first, second, 1, template=blank) == (pytest.approx(.5), 3, [("D1", "b")])
    disputes, out = tmp_path / "diff.tsv", tmp_path / "final.txt"
    main(args + ["--disagreements", str(disputes)])
    with disputes.open(encoding="utf-8") as src:
        assert list(csv.DictReader(src, delimiter="\t")) == [
            dict(qid="D1", doc_id="b", first_grade="1", second_grade="2", final_grade="", reason="")]
    with pytest.raises(SystemExit):
        main(args + ["--disagreements", str(disputes)])
    decisions = tmp_path / "resolved.tsv"
    decisions.write_text(disputes.read_text().rstrip() + "\t0\tjoint decision\n")
    final_args = args + ["--decisions", str(decisions), "--out", str(out)]
    main(final_args)
    assert capsys.readouterr().out.count("Disagreements: 1/3") >= 2
    assert read_first(out) == {**read_first(first), ("D1", "b"): "0"}
    with pytest.raises(SystemExit):
        main(final_args)
    assert [p.read_bytes() for p in pool] == originals


@pytest.mark.parametrize("data", [
    "D2\tx\t1\nD2\ty\t0\nD2\tz\t1\n",  # same size, different assignment
    "D1\ta\t0\nD1\tb\t2\nD1\td\t1\n",  # substituted document
    "D1\ta\t0\nD1\tb\t1\nD1\tc\t2\nD1\td\t1\n",
    "D1\ta\t0\nD1\tb\t1\nD1\tc\t3\n",
    "D1\ta\t0\nD1\tb\t1\nD1\tc\t2\textra\n",
])
def test_reject_invalid_returned_pool(pool, data):
    first, blank, second = pool
    second.write_text(HEADER + data)
    with pytest.raises(ValueError):
        agreement(first, second, 1, template=blank, expected_pairs=3)


def test_assignment_is_blank_and_unchanged(pool):
    first, blank, second = pool
    with pytest.raises(ValueError, match="blank"):
        agreement(first, second, 1, template=second)
    blank.write_text("qid\tdoc_id\tgrade\tquery\n" + "".join(f"D1\t{x}\t\toriginal\n" for x in "abc"))
    with pytest.raises(ValueError, match="Query or URL"):
        agreement(first, second, 1, template=blank)


@pytest.mark.parametrize("bad", ["", "D1 0 a 0\nD1 0 a 2", "D1 0 a -1", "D1 0 a"])
def test_strict_first_ratings(pool, bad):
    first, _, _ = pool
    first.write_text(bad)
    with pytest.raises(ValueError):
        read_first(first)


@pytest.mark.parametrize("decision", [
    "", "D1\tb\t1\t2\t\tpending", "D1\tb\t1\t2\t1\t ", "D1\tb\t0\t2\t1\tedited",
    "D1\tb\t1\t2\t3\tbad", "D1\tb\t1\t2\t2\tok\nD1\ta\t0\t0\t2\textra",
])
def test_incomplete_or_tampered_decisions_never_create_output(pool, tmp_path, decision):
    first, blank, second = pool
    decisions, out = tmp_path / "decisions.tsv", tmp_path / "final.txt"
    decisions.write_text("qid\tdoc_id\tfirst_grade\tsecond_grade\tfinal_grade\treason\n" + decision)
    with pytest.raises(SystemExit):
        main([str(first), str(second), "--queries", "1", "--template", str(blank),
              "--decisions", str(decisions), "--out", str(out)])
    assert not out.exists()


@pytest.mark.parametrize("grades, expected", [("012", "1.0"), ("111", "undefined")])
def test_unanimous_sample_preserves_all_ratings(pool, tmp_path, capsys, grades, expected):
    first, blank, second = pool
    first.write_text("".join(f"D1 0 {key} {grade}\n" for key, grade in zip("abc", grades))
                     + "D2 0 x 2\n")
    second.write_text(HEADER + "".join(f"D1\t{key}\t{grade}\n" for key, grade in zip("abc", grades)))
    sheet, out = tmp_path / "disputes.tsv", tmp_path / "resolved.txt"
    args = [str(first), str(second), "--template", str(blank), "--queries", "1", "--pairs", "3"]
    main(args + ["--disagreements", str(sheet)])
    output = capsys.readouterr().out
    assert f"Unweighted kappa: {expected}" in output
    assert "Disagreements: 0/3" in output
    assert len(sheet.read_text().splitlines()) == 1
    main(args + ["--decisions", str(sheet), "--out", str(out)])
    assert read_first(out) == read_first(first)


def test_supplement_merge_cli(pool, tmp_path):
    first, _, supplement = pool
    out = tmp_path / "merged.txt"
    script = Path(__file__).resolve().parents[1] / "scripts/merge_judgments.py"
    spec = spec_from_file_location("merge_judgments", script)
    merge = module_from_spec(spec)
    spec.loader.exec_module(merge)
    args = [str(first), str(supplement), str(out), "--expected-total", "7"]
    for rows in ["D1\ta\t1\n", "D3\tb\t0\nD3\tc\t1\n", "D3\tb\t0\nD3\tb\t0\n"]:
        supplement.write_text(HEADER + rows)
        with pytest.raises(SystemExit):
            merge.main(args)
        assert not out.exists()
    supplement.write_text(HEADER + "D3\tb\t0\n")
    merge.main(args)
    assert read_first(out) == {**read_first(first), ("D3", "b"): "0"}
