import pytest

from lumen.index.bm25 import BM25F
from lumen.text.normalize import terms, tokens

DOCS = [
    {"doc_id": "a", "title": "Học bổng khuyến khích học tập", "body": "Xét học bổng học kỳ 1"},
    {"doc_id": "b", "title": "Đăng ký học phần", "body": "Hướng dẫn đăng ký môn học"},
]


def test_default_modes_match_tokens():
    s = "Học bổng khuyến khích, đạt 1.487.000 đồng"
    assert terms(s, "fold") == tokens(s)
    assert terms(s, "accent") == tokens(s, folded=False)
    assert terms(s, "fold", stop=True) == tokens(s, stop=True)


def test_unknown_mode():
    with pytest.raises(ValueError):
        terms("x", "bogus")


def test_word_modes_join_compounds():
    pytest.importorskip("pyvi")
    w = terms("học bổng khuyến khích học tập", "word")
    assert any("_" in t for t in w)
    assert all(t == t.lower() for t in w)
    assert "học_bổng" not in terms("học bổng", "word_fold")  # diacritics removed
    assert "hoc_bong" in terms("học bổng", "word_fold")


def test_bm25_default_term_unchanged():
    base = BM25F(DOCS)
    assert base.term == "fold"
    assert base.search("hoc bong") == BM25F(DOCS, term="fold").search("hoc bong")
    assert base.search("hoc bong")[0][0] == "a"


def test_bm25_accent_mode_needs_diacritics():
    idx = BM25F(DOCS, term="accent")
    assert idx.search("học bổng")[0][0] == "a"
    assert idx.search("hoc bong") == []          # unaccented query cannot match
    assert BM25F(DOCS).search("hoc bong")[0][0] == "a"
