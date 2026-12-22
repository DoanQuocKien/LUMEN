import pytest

from lumen.index.bm25 import BM25F
from lumen.index.boolean import BooleanIndex
from lumen.text.normalize import normalize_numbers, tokens

DOCS = [
    {"doc_id": "a", "date": "2026-01-01", "title": "Học bổng khuyến khích học tập HK1", "body": "danh sách"},
    {"doc_id": "b", "date": "2026-03-01", "title": "Học bổng Glao", "body": "học bổng học bổng học bổng"},
    {"doc_id": "c", "date": "2026-02-01", "title": "Điểm rèn luyện", "body": "học kỳ 1"},
]


def test_numbers_and_dates():
    assert normalize_numbers("1.487.000 đồng, hạn 1/9/2026") == "1487000 đồng, hạn 2026-09-01"


def test_stopwords_removed():
    assert tokens("Em cần nộp gì?", stop=True) == ["nop"]


def test_boolean_and_folding_and_date_order():
    idx = BooleanIndex(DOCS)
    assert idx.search("hoc bong") == ["b", "a"]            # no diacritics, newest first
    assert idx.search("học bổng glao") == ["b"]
    assert idx.search("học bổng xyz") == []                # AND: one unknown term kills it
    assert idx.search("em cần học bổng") == []             # stopwords break the AND (S0)
    assert idx.search("em cần học bổng", stop=True) == ["b", "a"]  # S0s: stopwords dropped


def test_bm25_ranks_and_title_boost():
    plain = BM25F(DOCS, {"title": 1.0, "body": 1.0})
    assert plain.search("học bổng")[0][0] == "b"           # more occurrences
    boosted = BM25F(DOCS, {"title": 5.0, "body": 1.0})
    assert [d for d, _ in boosted.search("khuyến khích")] == ["a"]
    assert plain.search("zzz") == []


def test_cli_stops_on_missing_corpus_and_unknown_setting(tmp_path, capsys):
    from lumen.retrieve.systems import main
    args = ["--system", "S2", "--set", f"paths.docs={(tmp_path / 'none.jsonl').as_posix()}"]
    with pytest.raises(FileNotFoundError):        # never a silent title-only run
        main(args)
    with pytest.raises(SystemExit):
        main(args + ["--set", "bm25.k_1=9"])
    assert "bm25.k_1: no such setting" in capsys.readouterr().err


def test_default_config_lists_the_code_defaults():
    import yaml
    from lumen.retrieve.rerank import DEFAULTS
    cfg = yaml.safe_load(open("configs/default.yaml", encoding="utf-8"))
    assert cfg["rerank"] == {**DEFAULTS, "mode": "replace"}
    assert (cfg["lsi"]["title_weight"], cfg["lsi"]["attachment"], cfg["dense"]["title_prefix"]) == (1, True, False)
