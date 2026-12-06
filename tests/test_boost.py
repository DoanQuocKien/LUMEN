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
