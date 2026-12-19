import datetime as dt

from lumen.retrieve.boost import apply_metadata_boost, parse_query_meta


def test_boost_series_and_year_and_recency():
    docs = {"d1": {"date": "2025-01-01", "meta": {"notice_seq": 1, "academic_year": "2024-2025", "semester": "HK1"}},
            "d2": {"date": "2025-02-01", "meta": {"notice_seq": 2, "academic_year": "2024-2025", "semester": "HK1"}},
            "d3": {"date": "2020-02-01", "meta": {"notice_seq": 2, "academic_year": "2019-2020", "semester": "HK1"}}}
    assert parse_query_meta("thong bao so 2 hoc bong nam hoc 2024-2025") == {"notice_seq": 2, "batch_seq": None, "academic_year": "2024-2025", "semester": None}
    ranked = [("d1", 10.0), ("d3", 9.9), ("d2", 9.8)]
    # min-max normalised base scores span 0..1, so the weights decide whether metadata can flip the order
    out = apply_metadata_boost(ranked, docs, "Thông báo số 2 học bổng năm học 2024-2025", dt.date(2025, 6, 1),
                               w_seq=1.0, w_year=1.0)
    assert [d for d, _ in out] == ["d2", "d1", "d3"]
    plain = apply_metadata_boost(ranked, docs, "học bổng", dt.date(2025, 6, 1), w_recency=0.0)
    assert [d for d, _ in plain] == ["d1", "d3", "d2"]  # no metadata in query -> order unchanged


def test_recency_accepts_iso_datetime_and_bad_dates():
    from lumen.retrieve.boost import recency

    today = dt.date(2026, 11, 28)
    assert recency("2026-11-19T15:02:02+07:00", today, 365) == recency("2026-11-19", today, 365) > 0.9
    assert recency("not a date", today, 365) == 0.0 and recency(None, today, 365) == 0.0


def test_missing_doc_does_not_crash():
    out = apply_metadata_boost([("d1", 1.0), ("ghost", 0.5)], {"d1": {"date": "2025-01-01", "meta": {}}}, "học bổng",
                               dt.date(2025, 6, 1))
    assert {d for d, _ in out} == {"d1", "ghost"}


def test_batch_query_does_not_penalise_notice_series():
    docs = {"n1": {"date": "2025-01-01", "meta": {"notice_seq": 1}},
            "b2": {"date": "2025-01-01", "meta": {"batch_seq": 2}},
            "b3": {"date": "2025-01-01", "meta": {"batch_seq": 3}}}
    out = dict(apply_metadata_boost([("n1", 1.0), ("b2", 1.0), ("b3", 1.0)], docs, "đợt 2 gia hạn", dt.date(2025, 6, 1),
                                    w_recency=0.0, w_seq=1.0))
    assert out["b2"] > out["n1"] > out["b3"]  # n1 has no batch number: neutral, b3 is a mismatch


def _recency_only(docs, **kw):
    ranked = [(d, 1.0) for d in docs]
    return dict(apply_metadata_boost(ranked, docs, "học bổng", dt.date(2026, 6, 1), w_recency=1.0, **kw))


def test_date_field_default_is_post_date():
    docs = {"a": {"date": "2026-05-01", "meta": {"doc_date": "2020-01-01"}},
            "b": {"date": "2026-05-01", "meta": {}}}
    out = _recency_only(docs)
    assert out["a"] == out["b"]  # doc_date ignored by default
    assert out == _recency_only(docs, date_field="date")


def test_date_field_doc_date_selected_and_falls_back():
    docs = {"old": {"date": "2026-05-01", "meta": {"doc_date": "2020-01-01"}},
            "none": {"date": "2026-05-01", "meta": {"doc_date": None}},
            "nometa": {"date": "2026-05-01"}}
    out = _recency_only(docs, date_field="doc_date")
    assert out["old"] < out["none"] == out["nometa"]  # empty doc_date -> post date


def test_date_field_bad_doc_date_does_not_crash():
    docs = {"bad": {"date": "2026-05-01", "meta": {"doc_date": "31/13/2020"}}}
    assert _recency_only(docs, date_field="doc_date")["bad"] == 1.0  # base 1.0 + 1.0*0.0


def test_date_field_invalid_value_rejected():
    import pytest
    with pytest.raises(ValueError):
        _recency_only({"a": {"date": "2026-05-01"}}, date_field="nope")


def test_boost_ranked_ignores_unscored_tail_length():
    from lumen.retrieve.systems import boost_ranked
    docs = {"old": {"date": "2025-01-01"}, "new": {"date": "2026-12-01"}}
    for i in range(60):
        docs[f"t{i}"] = {"date": "2020-01-01"}
    head = [("old", 0.8), ("new", 0.6)]
    short = head + [(f"t{i}", 0.2 - 0.001 * i) for i in range(2)]
    long = head + [(f"t{i}", 0.2 - 0.001 * i) for i in range(60)]
    a = boost_ranked(short, docs, "q", {}, head=2)
    b = boost_ranked(long, docs, "q", {}, head=2)
    assert [d for d, _ in a[:2]] == [d for d, _ in b[:2]]            # same top order whatever the tail length
    assert [d for d, _ in b[2:]] == [f"t{i}" for i in range(60)]     # tail kept below, in order


def test_tune_rejects_bad_inputs():
    import pytest
    from lumen.eval.tune import check_inputs
    with pytest.raises(SystemExit):
        check_inputs([("D1", "q")], {"D2": {"x": 1}}, {"x"})                 # empty overlap
    with pytest.raises(SystemExit):
        check_inputs([("T001", "q")], {"T001": {"x": 1}}, {"x"})             # test query id
    with pytest.raises(SystemExit):
        check_inputs([("D1", "q")], {"D1": {"other": 1}}, {"x"})             # qrels on another corpus
    assert check_inputs([("D1", "q"), ("D2", "q")], {"D1": {"x": 1}}, {"x"}) == [("D1", "q")]
