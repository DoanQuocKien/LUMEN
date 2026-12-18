import pytest

from lumen.eval.corpus_map import collapse_ids, judged_share, to_main_qrels

DOCS = [{"doc_id": "aaa", "url": "https://ctsv.uit.edu.vn/bai-viet/x"},
        {"doc_id": "bbb", "url": "https://daa.uit.edu.vn/thong-bao-y/"},
        {"doc_id": "ccc", "url": "https://ctsv.uit.edu.vn/bai-viet/x-ban-sao"}]
DUP = {"ccc": "aaa"}


def test_url_paths_become_doc_ids_and_duplicates_keep_the_best_grade():
    qrels = {"Q1": {"bai-viet/x": 1, "bai-viet/x-ban-sao": 2, "daa/thong-bao-y": 0}}
    assert to_main_qrels(qrels, DOCS, DUP) == {"Q1": {"aaa": 2, "bbb": 0}}


def test_unknown_judged_id_is_an_error_not_a_silent_zero():
    with pytest.raises(ValueError):
        to_main_qrels({"Q1": {"bai-viet/khong-co": 2}}, DOCS, DUP)


def test_collapse_keeps_order_and_first_occurrence():
    assert collapse_ids(["ccc", "bbb", "aaa"], DUP) == ["aaa", "bbb"]
    assert collapse_ids(["ccc", "bbb", "aaa"], {}) == ["ccc", "bbb", "aaa"]


def test_judged_share_counts_grade_zero_as_judged():
    assert judged_share({"Q1": ["aaa", "bbb", "zzz"]}, {"Q1": {"aaa": 2, "bbb": 0}}, ["Q1"], k=4) == 0.5
