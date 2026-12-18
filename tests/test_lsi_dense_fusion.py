import numpy as np

from lumen.index.dense import Dense, passages_of
from lumen.index.lsi import LSI
from lumen.retrieve.fusion import rrf, weighted

DOCS = [
    {"doc_id": "a", "title": "Học bổng khuyến khích học tập", "body": "xét học bổng học kỳ 1 cho sinh viên"},
    {"doc_id": "b", "title": "Bảo hiểm y tế", "body": "đăng ký bảo hiểm y tế sinh viên năm học mới"},
    {"doc_id": "c", "title": "Thông báo nghỉ lễ", "body": "lịch nghỉ lễ quốc khánh toàn trường"},
]


def test_lsi_ranks_matching_doc_first_and_is_deterministic():
    r1 = LSI(DOCS, k=2).search("học bổng", 3)
    assert r1[0][0] == "a" and r1 == LSI(DOCS, k=2).search("học bổng", 3)
    assert LSI(DOCS, k=2).search("zzzz", 3) == []                  # unknown terms: no ranking
    assert LSI(DOCS, k=500).k <= 2                                  # k is capped by the corpus


def test_rrf_and_weighted_fusion():
    a, b = [("x", 3), ("y", 2), ("z", 1)], [("y", 9), ("x", 8), ("w", 1)]
    out = dict(rrf([a, b], k=60))
    assert out["x"] == out["y"] and out["x"] > out["z"] and out["z"] == out["w"] * (61 / 63) * (63 / 61)
    assert rrf([a, b], weights=[1, 0])[0][0] == "x"
    assert weighted([a, b], [0, 1])[0][0] == "y"


def test_dense_maxp_and_cache(tmp_path):
    vocab = {"học": 0, "bổng": 1, "bảo": 2, "hiểm": 3}

    def enc(texts, bs):                                             # bag of 4 words, unit length
        m = np.zeros((len(texts), 4), dtype=np.float32)
        for i, t in enumerate(texts):
            for w in t.lower().split():
                if w in vocab:
                    m[i, vocab[w]] += 1
        return m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)

    d = Dense(DOCS, cache_dir=tmp_path, encoder=enc)
    assert d.search("học bổng", 3)[0][0] == "a" and d.search("bảo hiểm", 3)[0][0] == "b"
    calls = []
    Dense(DOCS, cache_dir=tmp_path, encoder=lambda t, b: calls.append(1) or enc(t, b))
    assert not calls                                                # second build reads the cache
    assert len(passages_of({"title": "t", "body": "x " * 450}, 200, 30)) == 1 + 3


def test_pool_is_blind_deterministic_and_masks_ids():
    from lumen.eval.pool import build_pool, snippet
    runs = {"S0": {"q": ["a", "b", "c"]}, "S2": {"q": ["b", "d", "e"]}}
    p1, p2 = build_pool(runs, n=2), build_pool(runs, n=2)
    assert list(p1["q"]) == list(p2["q"]) and set(p1["q"]) == {"a", "b", "d"}      # top-2 of each, unioned
    assert p1["q"]["b"] == ["S0", "S2"]
    assert snippet({"body": "SV 21520001 và 215200012 nhận"}) == "SV [MSSV] và 215200012 nhận"


def test_abbreviation_learning_and_expansion():
    from lumen.text.abbrev import expand, learn
    docs = [{"title": "Đăng ký bảo hiểm y tế (BHYT)", "body": "Mua bảo hiểm y tế (BHYT) năm 2026; nhân viên (NV) khác"}]
    table = learn(docs)
    assert table == {"bhyt": "bảo hiểm y tế"}                   # "(NV)" does not match the words before it
    assert expand("mua BHYT 2026", table) == "mua BHYT 2026 bảo hiểm y tế"
    assert expand("bảo hiểm y tế BHYT", table) == "bảo hiểm y tế BHYT"   # already spelled out


def test_title_prefix_goes_on_body_windows_only():
    p = passages_of({"title": "T", "body": "a b c"}, 200, 30, title_prefix=True)
    assert p == ["T", "T. a b c"]
    assert passages_of({"title": "T", "body": "a b c"}) == ["T", "a b c"]


def test_rerank_reorders_head_keeps_tail_below():
    from lumen.retrieve.rerank import Reranker
    docs = [{"doc_id": c, "title": c, "body": ""} for c in "abcd"]
    rr = Reranker(docs, depth=2, scorer=lambda pairs: [1.0 if p[1].startswith("b") else 0.0 for p in pairs])
    out = rr.rerank("q", [("a", 3.0), ("b", 2.0), ("c", 1.0), ("d", 0.5)])
    assert [d for d, _ in out] == ["b", "a", "c", "d"]
    assert out[1][1] > out[2][1]


def test_rerank_keeps_every_id_and_validates():
    import pytest
    from lumen.retrieve.rerank import Reranker, doc_passage
    docs = [{"doc_id": d, "title": d, "body": "x"} for d in "abc"]
    ranked = [("a", 3.0), ("b", 2.0), ("c", 1.0)]
    assert Reranker(docs, depth=0, scorer=lambda p: []).rerank("q", ranked) == ranked          # no-op, nothing dropped
    out = Reranker(docs, depth=2, scorer=lambda p: [0.0, 1.0]).rerank("q", ranked)
    assert sorted(d for d, _ in out) == ["a", "b", "c"] and out[0][0] == "b"
    with pytest.raises(ValueError):
        Reranker(docs, depth=-1, scorer=lambda p: [])
    with pytest.raises(ValueError):                                                           # one score for two candidates
        Reranker(docs, depth=2, scorer=lambda p: [1.0]).rerank("q", ranked)
    # whitespace-only body no longer hides the attachment; short referral wins unless short_body is set
    assert "pdf text" in doc_passage({"title": "t", "body": "  \n", "attachment": "pdf text"})
    assert "pdf text" not in doc_passage({"title": "t", "body": "Xem PDF", "attachment": "pdf text"})
    assert "pdf text" in doc_passage({"title": "t", "body": "Xem PDF", "attachment": "pdf text"}, short_body=50)


def test_effective_rerank_records_defaults():
    from lumen.retrieve.rerank import effective
    e = effective({"rerank": {"depth": 20}})
    assert e["depth"] == 20 and e["max_len"] == 512 and e["chars"] == 1500 and e["model"].endswith("bge-reranker-v2-m3")
