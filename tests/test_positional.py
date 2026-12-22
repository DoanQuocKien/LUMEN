from lumen.index.positional import PositionalIndex

DOCS = [
    {"doc_id": "a", "title": "Học bổng khuyến khích", "body": "xét học bổng cho sinh viên"},
    {"doc_id": "b", "title": "Bổng lộc", "body": "học sinh được bổng"},
    {"doc_id": "c", "title": "Thông báo", "body": "bổng học"},
]
ix = PositionalIndex(DOCS)


def test_and_vs_phrase():
    assert ix.and_docs("học bổng") == ["a", "b", "c"]
    assert ix.phrase("học bổng") == ["a"]          # b and c have both words but not adjacent in order


def test_phrase_does_not_cross_fields():
    assert ix.phrase("khuyến khích xét") == []     # title end + body start


def test_near():
    assert ix.near("học bổng", 2) == ["a", "c"]
    assert ix.near("học bổng", 1) == []
    assert "b" in ix.near("học bổng", 4)


def test_missing_term():
    assert ix.phrase("học zzz") == [] and ix.and_docs("zzz") == []
