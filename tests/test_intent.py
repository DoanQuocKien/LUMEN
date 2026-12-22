import json

import pytest

from lumen.classify.intent import IntentClassifier, intent_boost, weak_label

TITLES = ["Thông báo thu học phí học kỳ 2", "Gia hạn học phí HK1", "Cấp học bổng khuyến khích học tập HK1",
          "Danh sách nhận học bổng HK2", "Thông báo mua bảo hiểm y tế năm 2026", "BHYT đợt bổ sung",
          "Xét tốt nghiệp đợt 2", "Tặng giấy khen sinh viên", "UIT Sports 2026"] * 3


def test_weak_label_rules_and_accents():
    assert weak_label("Thông báo mua bảo hiểm y tế") == "bhyt"
    assert weak_label("Cấp học bổng HK1") == "hoc_bong"
    assert weak_label("Xet tot nghiep dot 2") == "tot_nghiep"  # no accents
    assert weak_label("Thông báo chung") == "khac"


def test_classifier_maps_query_to_topic():
    c = IntentClassifier(TITLES)
    assert c.predict("đóng học phí khi nào")[0] == "hoc_phi"
    assert c.predict("mua bảo hiểm y tế")[0] == "bhyt"


def test_intent_boost_only_when_confident():
    r = [("a", 1.0), ("b", 0.95)]
    lab = {"a": "hoc_phi", "b": "hoc_bong"}
    assert [d for d, _ in intent_boost(r, lab, "hoc_bong", 1.0)] == ["b", "a"]
    assert [d for d, _ in intent_boost(r, lab, "hoc_bong", 0.1)] == ["a", "b"]  # low margin: unchanged
    assert [d for d, _ in intent_boost(r, lab, "khac", 5.0)] == ["a", "b"]


def test_binary_intent_margin():
    classifier = IntentClassifier(["hoc phi", "hoc bong"] * 3)
    for query, expected in [("hoc phi", "hoc_phi"), ("hoc bong", "hoc_bong")]:
        label, margin = classifier.predict(query)
        assert label == expected
        assert margin > 0


def test_s7_before_cutoff(monkeypatch):
    from lumen.retrieve import systems
    build = systems.build
    docs = [{"doc_id": str(i), "title": title} for i, title in enumerate(TITLES)]
    monkeypatch.setattr(systems, "build", lambda *args: lambda q, k: [("2", 1), ("0", .99), ("1", 0)])
    cfg = {"bm25": {}, "intent": {"w": .1, "min_margin": 0}}
    assert build("S7", docs, cfg)("hoc phi", 1)[0][0] == "0"
    cfg["intent"]["w"] = 0
    assert build("S7", docs, cfg)("hoc phi", 1)[0][0] == "2"


def test_s7_preserves_unscored_tail(monkeypatch):
    from lumen.retrieve import systems

    build = systems.build
    docs = [{"doc_id": str(i), "title": title} for i, title in enumerate(TITLES)]
    # Both 0 and 1 match the query, but only 0 was scored by the reranker.
    hits = [("2", 1.0), ("0", .99), ("3", 0.0), ("1", -1.0)]
    monkeypatch.setattr(systems, "build", lambda *args: lambda q, k: hits)
    cfg = {"bm25": {}, "rerank": {"depth": 3}, "intent": {"w": .1, "min_margin": 0}}
    search = build("S7", docs, cfg)
    ranked = search("hoc phi", 5)
    assert ranked[0] == ("0", pytest.approx(1.09))
    assert ranked[3:] == [("1", -1.0)]
    hits.append(("4", -2.0))
    assert search("hoc phi", 5) == ranked + [("4", -2.0)]


@pytest.mark.parametrize("rerank", [{"depth": 0}, {"mode": "rrf", "depth": 1}])
def test_s7_all_candidates_have_scores(monkeypatch, rerank):
    from lumen.retrieve import systems

    build = systems.build
    docs = [{"doc_id": str(i), "title": title} for i, title in enumerate(TITLES)]
    hits = [("2", .7), ("0", .69), ("3", .3)]
    monkeypatch.setattr(systems, "build", lambda *args: lambda q, k: hits)
    cfg = {"bm25": {}, "rerank": rerank, "intent": {"w": .1, "min_margin": 0}}
    assert systems.s6_scored_head(cfg) is None
    assert build("S7", docs, cfg)("hoc phi", 1)[0][0] == "0"
    cfg["intent"]["w"] = 0
    assert build("S7", docs, cfg)("hoc phi", 1) == [("2", 1.0)]


def test_s7_run_records_effective_settings(monkeypatch, tmp_path):
    from lumen.retrieve import systems

    monkeypatch.setattr(systems, "load_docs", lambda cfg: [])
    monkeypatch.setattr(systems, "load_queries", lambda path: [("D1", "hoc phi")])
    monkeypatch.setattr(systems, "build", lambda *args: lambda q, k: [])
    systems.main(["--system", "S7", "--set", f"paths.runs={tmp_path.as_posix()}",
                  "--set", "rerank.depth=7", "--set", "intent.w=0", "--set", "boost.today=2026-12-06"])
    path = next(tmp_path.glob("*.trec"))
    run = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    assert run["rerank"]["depth"] == 7
    assert run["rerank"]["max_len"] == 512
    assert run["boost"]["today"] == "2026-12-06"
    assert run["intent"]["w"] == 0
