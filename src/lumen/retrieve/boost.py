"""Recency, series-number, academic-year and intent boosts (S7). [W3-A1, W3-C2]

This file implements the metadata part (A's W3-A1). The intent boost is B/C's (W3-B1/C2):
`apply_metadata_boost` returns a new score you can add the intent term to.

final = norm(base) + w_recency*recency + w_seq*seq_match + w_year*year_match
  recency   = 0.5 ** (age_days / half_life_days)           in (0, 1]; 0 when the date is missing/unparsable
  seq_match = +1 query asks 'thông báo số N' and doc.notice_seq == N, -1 if different, else 0;
              'đợt N' / 'lần N' is compared with doc.batch_seq only (never against notice_seq)
Recency is ON by default (w_recency=0.10): it reorders every query, also those without metadata. Set
w_recency=0 for a pure metadata-match boost. Docs missing from `docs` get no boost (no crash).
boost.date_field: "date" (post date, default) | "doc_date" (meta.doc_date, falls back to the post date when empty).
  year_match= +1 same academic year, -1 different (and +0.5 / -0.5 for semester), else 0
Tune the weights on DEV ONLY (plan §10), then freeze.
"""
from __future__ import annotations

import datetime as dt

from lumen.meta.extract import _academic_year, _batch_seq, _notice_seq, _semesters
from lumen.text.normalize import fold

# date_field: 'date' = post date (default, keeps existing results); 'doc_date' = date on the document itself
# (meta.doc_date), falling back to the post date when it is empty.
DEFAULTS = {"w_recency": 0.10, "w_seq": 0.30, "w_year": 0.30, "half_life_days": 365.0, "date_field": "date"}


def parse_query_meta(query: str) -> dict:
    q = fold(query)
    sems = _semesters(q)
    return {"notice_seq": _notice_seq(q), "batch_seq": _batch_seq(q), "academic_year": _academic_year(q),
            "semester": sems[0] if sems else None}


def recency(date: str | None, today: dt.date, half_life_days: float) -> float:
    if not date:
        return 0.0
    try:
        d = dt.date.fromisoformat(str(date)[:10])  # also accepts '2026-11-19T15:02:02+07:00'
    except ValueError:
        return 0.0
    age = max(0, (today - d).days)
    return 0.5 ** (age / half_life_days)


def doc_date_for_boost(doc: dict, date_field: str = "date") -> str | None:
    """Date used for recency. 'doc_date' prefers meta.doc_date and falls back to the post date when empty."""
    if date_field == "doc_date":
        dd = (doc.get("meta") or {}).get("doc_date")
        if dd:
            return dd
    elif date_field != "date":
        raise ValueError(f"boost.date_field must be 'date' or 'doc_date', got {date_field!r}")
    return doc.get("date")


def metadata_features(qmeta: dict, doc: dict, today: dt.date, half_life_days: float, date_field: str = "date") -> dict:
    m = doc.get("meta") or {}
    seq = 0.0
    for key in ("notice_seq", "batch_seq"):
        if qmeta.get(key) is not None and m.get(key) is not None:
            seq += 1.0 if qmeta[key] == m[key] else -1.0
    seq = max(-1.0, min(1.0, seq))
    yr = 0.0
    if qmeta["academic_year"] and m.get("academic_year"):
        yr += 1.0 if qmeta["academic_year"] == m["academic_year"] else -1.0
    if qmeta["semester"] and m.get("semester"):
        yr += 0.5 if qmeta["semester"] == m["semester"] else -0.5
    return {"recency": recency(doc_date_for_boost(doc, date_field), today, half_life_days), "seq": seq, "year": yr}


def apply_metadata_boost(ranked: list[tuple[str, float]], docs: dict[str, dict], query: str,
                         today: dt.date | None = None, **params) -> list[tuple[str, float]]:
    """ranked: [(doc_id, base_score)] best first. Returns re-ranked [(doc_id, final_score)]."""
    p = {**DEFAULTS, **params}
    today = today or dt.date.today()
    if not ranked:
        return []
    scores = [s for _, s in ranked]
    lo, hi = min(scores), max(scores)
    qmeta = parse_query_meta(query)
    out = []
    for doc_id, s in ranked:
        base = (s - lo) / (hi - lo) if hi > lo else 1.0
        f = metadata_features(qmeta, docs.get(doc_id, {}), today, p["half_life_days"], p["date_field"])
        out.append((doc_id, base + p["w_recency"] * f["recency"] + p["w_seq"] * f["seq"] + p["w_year"] * f["year"]))
    return sorted(out, key=lambda x: (-x[1], x[0]))
