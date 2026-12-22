"""Use only synthetic second ratings."""
import pytest

from lumen.eval.agreement_methods import summarize


@pytest.fixture
def sample(tmp_path):
    first = {("D", str(i)): str(i % 3) for i in range(6)}
    blank = tmp_path / "template.tsv"
    filled = tmp_path / "returned.tsv"
    header = "qid\tdoc_id\tquery\turl\tgrade"
    blank.write_text(header + "\n" + "".join(f"D\t{i}\tQ\tu{i}\t\n" for i in range(6)))
    methods = ["manual", "manual", "rule", "ai_reviewed", "ai_unread", "manual"]
    filled.write_text(header + "\tmethod\tstatus\tfirst_seen\tai_seen\n" + "".join(
        f"D\t{i}\tQ\tu{i}\t{grade}\t{methods[i]}\t{'final' if grade else 'pending'}\tnone\tunknown\n"
        for i, grade in enumerate(["0", "1", "1", "0", "0", ""])))
    return first, blank, filled, 1, 6


def test_counts_and_undefined(sample):
    report = summarize(*sample)
    assert report["manual"]["kappa"] == 1
    assert report["manual"]["pending"] == 1
    assert report["ai_reviewed"]["kappa"] is None
    assert report["mixed"]["n"] == 5
    assert report["mixed"]["disagreements_by_query"] == {"D": 2}
    assert report["mixed"]["exposure"]["ai_seen"] == {"unknown": 5}


@pytest.mark.parametrize("old,new", [
    ("u1", "wrong"), ("manual", "other"), ("pending", "final"),
    ("final", "pending"), ("unknown", "maybe"), ("D\t2", "D\t1"),
    ("D\t1", "D\t7"), ("\tQ\t", "\tq\t"), ("\t0\tmanual", "\t9\tmanual")])
def test_bad_return(sample, old, new):
    path = sample[2]
    path.write_text(path.read_text().replace(old, new))
    with pytest.raises(ValueError):
        summarize(*sample)


def test_no_final_grades(sample):
    path = sample[2]
    lines = path.read_text().splitlines()
    for i in range(1, len(lines)):
        cols = lines[i].split("\t")
        cols[4], cols[6] = "", "pending"
        lines[i] = "\t".join(cols)
    path.write_text("\n".join(lines))
    assert summarize(*sample)["mixed"]["kappa"] is None


def test_cli_rejects_other_release(tmp_path, capsys):
    from lumen.eval.agreement_methods import main

    path = tmp_path / "other.txt"
    path.write_text("D001 0 doc 2\n")
    with pytest.raises(SystemExit):
        main([str(path), "unused.tsv"])
    assert "first round from #70" in capsys.readouterr().err


def test_issue58_excludes_only_pending_placeholders(sample):
    first, blank, path, _, _ = sample
    rows = [("hand", "pending"), ("hand", "final"), ("rule", "final"),
            ("ai_screen", "ai_screened_confirmed"), ("ai_screen", "ai_screened_unread"),
            ("hand", "final")]
    header = "qid\tdoc_key\titem\tgrade\tprovenance\tstatus\tnote\n"
    body = "".join(f"D\t{i}\t0.{i}\t0\t{m}\t{s}\t\n" for i, (m, s) in enumerate(rows))
    path.write_text(header + body)
    report = summarize(first, blank, path, 1, 6, issue58=True)
    assert report["mixed"]["n"] == 5
    assert report["manual"]["pending"] == 1
    assert report["manual"]["exposure"]["ai_seen"] == {"seen": 2}
    assert report["ai_unread"]["n"] == 1
    for bad in (body.replace("0.1", "0.0"), body.replace("0\thand\tpending", "1\thand\tpending"),
                body.replace("ai_screened_unread", "unknown"), body.splitlines(True)[0]):
        path.write_text(header + bad)
        with pytest.raises(ValueError):
            summarize(first, blank, path, 1, 6, issue58=True)
