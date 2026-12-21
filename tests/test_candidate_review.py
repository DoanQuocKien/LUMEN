"""Check the review release independently of private working files."""
import csv
from collections import Counter
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "data" / "eval"


def keyed(name):
    with (EVAL / name).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    result = {r["qid"]: r for r in rows}
    assert len(result) == len(rows)
    return result


def test_candidate_lineage():
    peer = keyed("test_peer_review.tsv")
    decisions = keyed("test_candidate_decisions.tsv")
    current = keyed("test_candidates_142.tsv")
    assert peer.keys() == decisions.keys() == {f"T{i:03}" for i in range(1, 151)}
    dropped = set("T008 T012 T016 T036 T037 T049 T064 T071".split())
    assert current.keys() == peer.keys() - dropped
    assert Counter(d["action"] for d in decisions.values()) == dict(
        KEEP=79, EDIT=22, REPLACE=35, RELABEL=6, DROP=8
    )
    for qid, original in peer.items():
        decision = decisions[qid]
        assert decision["original_style"] == original["style"]
        assert decision["source"] == original["source"]
        if qid in dropped:
            assert decision["action"] == "DROP" and not decision["style"]
            continue
        row = current[qid]
        expected_source = {"T015": "AI-generated replacement", "T055": "student post"}
        assert row["source"] == expected_source.get(qid, original["source"])
        assert row["style"] == decision["style"]
        assert row["group"] == ("AI" if row["source"].startswith("AI-") else row["source"])
        assert (row["query"] != original["query"]) == (decision["action"] in {"EDIT", "REPLACE"})
        if decision["action"] in {"KEEP", "RELABEL"}:
            assert (row["style"] != original["style"]) == (decision["action"] == "RELABEL")


def test_candidate_distribution_and_uit_replacements():
    rows = keyed("test_candidates_142.tsv")
    decisions = keyed("test_candidate_decisions.tsv")
    assert Counter(r["group"] for r in rows.values()) == {
        "AI": 128, "student post": 10, "human proposed": 4
    }
    assert Counter(r["style"] for r in rows.values()) == dict(K=27, Q=29, N=22, T=22, A=27, X=15)
    texts = {r["query"].strip().casefold() for r in rows.values()}
    assert len(texts) == 142 and "" not in texts
    assert rows["T013"]["style"] == "N" and rows["T063"]["style"] == "A"
    for qid in ("T129", "T130", "T131", "T132", "T133"):
        assert decisions[qid]["action"] == "REPLACE"
        assert rows[qid]["style"] == decisions[qid]["original_style"] == "X"
        assert "UIT" in rows[qid]["query"]
    assert decisions["T134"]["action"] == "KEEP"


def test_final_review_decisions():
    rows = keyed("test_candidates_142.tsv")
    decisions = keyed("test_candidate_decisions.tsv")
    assert rows["T031"]["query"] == "cự ly chạy việt dã nam và nữ giải UIT năm 2025"
    assert rows["T043"]["query"] == "Nếu thông tin cá nhân bị sai thì liên hệ ai?"
    assert decisions["T031"]["action"] == decisions["T043"]["action"] == "REPLACE"
    assert decisions["T121"]["action"] == "RELABEL"
    assert decisions["T121"]["original_style"] == "A" and rows["T121"]["style"] == "Q"


def test_student_posts_replaced_without_changing_style_or_source():
    rows = keyed("test_candidates_142.tsv")
    decisions = keyed("test_candidate_decisions.tsv")
    for qid, style in (("T002", "N"), ("T010", "T")):
        assert decisions[qid]["action"] == "REPLACE"
        assert rows[qid]["style"] == style
        assert rows[qid]["source"] == rows[qid]["group"] == "student post"
    legacy = keyed("queries_test.tsv")
    assert len({r["query"] for r in rows.values()} & {r["query"] for r in legacy.values()}) == 11


def test_t015_replacement():
    row = keyed("test_candidates_142.tsv")["T015"]
    decision = keyed("test_candidate_decisions.tsv")["T015"]
    assert row["style"] == "T" and row["group"] == "AI"
    assert decision["source"] == "student post" and decision["action"] == "REPLACE"
    assert row["query"] == "Đợt 3 học kỳ 2 năm học 2025–2026, khi nào sinh viên được xem kết quả xét miễn Anh văn ạ?"


def test_t055_verbatim_student_replacement():
    row = keyed("test_candidates_142.tsv")["T055"]
    decision = keyed("test_candidate_decisions.tsv")["T055"]
    assert row["query"] == "Em có dự định vay sinh viên để đóng học phí kì sau thì cần xin giấy xác nhận từ trường như nào ạ"
    assert row["style"] == "Q"
    assert row["group"] == row["source"] == "student post"
    assert decision["action"] == "REPLACE"
    assert decision["source"] == "AI-generated draft"  # Original peer worksheet


def test_w2_html_replacements_preserve_styles():
    rows = keyed("test_candidates_142.tsv")
    decisions = keyed("test_candidate_decisions.tsv")
    for qid, style in (("T023", "K"), ("T027", "K"), ("T044", "Q"), ("T074", "N")):
        assert rows[qid]["style"] == style
        assert decisions[qid]["action"] == ("KEEP" if qid == "T074" else "REPLACE")
    assert rows["T074"]["query"] == "nop tre hp co bi huy lop k"


def test_reviewer_evidence_is_separate_from_current_wording():
    peer = keyed("test_peer_review.tsv")
    confirmed = set("T013 T019 T031 T045 T046 T057 T059 T063 T068 T069".split())
    for qid, row in keyed("test_candidate_decisions.tsv").items():
        reviewer = peer[qid]["reviewer"]
        if qid >= "T076":
            assert reviewer == "Kien"
        elif qid in confirmed or row["action"] == "DROP" or not row["source"].startswith("AI-"):
            reviewer = "Hoang"
        else:
            reviewer = "unconfirmed"
        assert row["reviewer"] == reviewer
        if row["action"] == "DROP":
            expected = "n/a"
        elif qid in confirmed and qid != "T031":
            expected = "Hoang"
        elif "T129" <= qid <= "T133" or qid in {
            "T002", "T010", "T015", "T023", "T027", "T044", "T055", "T074"
        }:
            expected = "Bao"
        else:
            expected = "bdgb"
        assert row["wording_confirmed_by"] == expected
