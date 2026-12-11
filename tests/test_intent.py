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
