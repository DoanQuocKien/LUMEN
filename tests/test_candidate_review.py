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
        KEEP=104, EDIT=20, REPLACE=13, RELABEL=5, DROP=8
    )
    for qid, original in peer.items():
        decision = decisions[qid]
        assert decision["original_style"] == original["style"]
        assert decision["source"] == original["source"]
        if qid in dropped:
            assert decision["action"] == "DROP" and not decision["style"]
            continue
        row = current[qid]
        assert row["source"] == original["source"]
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
    assert Counter(r["style"] for r in rows.values()) == dict(K=27, Q=28, N=22, T=22, A=28, X=15)
    texts = {r["query"].strip().casefold() for r in rows.values()}
    assert len(texts) == 142 and "" not in texts
    assert rows["T013"]["style"] == "N" and rows["T063"]["style"] == "A"
    for qid in ("T129", "T130", "T131", "T132", "T133"):
        assert decisions[qid]["action"] == "REPLACE"
        assert rows[qid]["style"] == decisions[qid]["original_style"] == "X"
        assert "UIT" in rows[qid]["query"]
    assert decisions["T134"]["action"] == "KEEP"
