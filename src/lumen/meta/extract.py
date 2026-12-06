"""Regex metadata: 'Quyết định số X/YYYY', 'Thông báo số N', HK1/HK2, năm học, doc type. [W2-A2]

Everything except `doc_number` runs on fold()ed text (lowercase, no diacritics), so the same
functions also parse queries typed without diacritics (used by retrieve/boost.py).
"""
from __future__ import annotations

import hashlib
import re

from lumen.text.dates import parse_date
from lumen.text.normalize import fold, normalize

# (label, folded keyword). Earliest keyword in the title wins; then the first 300 chars of the body.
DOC_TYPES = [
    ("quyet_dinh", "quyet dinh"), ("thong_bao", "thong bao"), ("ke_hoach", "ke hoach"),
    ("huong_dan", "huong dan"), ("the_le", "the le"), ("quy_che", "quy che"),
    ("quy_dinh", "quy dinh"), ("cong_van", "cong van"), ("danh_sach", "danh sach"),
    ("to_trinh", "to trinh"), ("bien_ban", "bien ban"), ("ket_qua", "ket qua"),
]
_DOC_NUMBER = re.compile(r"\b[Ss]ố\s*[:：]?\s*(\d{1,5}(?:\s*/\s*[0-9A-ZĐ][0-9A-ZĐa-z\-\.]*){1,3})")
# 'Thông báo số N' (a numbered notice in a series) is kept apart from 'đợt N' / 'lần N' (a batch/round): a query for
# "đợt 2" must not penalise a doc that is merely "thông báo số 1" (and vice versa).
_NOTICE_SEQ = re.compile(r"thong bao\s*(?:so\s*)?(\d{1,3})(?![\d/])")
_BATCH_SEQ = re.compile(r"\blan\s*(?:thu\s*)?(\d{1,2})\b|\bdot\s*(\d{1,2})\b")
_PLACE_DATE = re.compile(r"(?:ho chi minh|thu duc|di an|tp\.?|thanh pho)[^\n\d]{0,20}?,?\s*(ngay\s*\d{1,2}\s*thang\s*\d{1,2}\s*nam\s*\d{4}|ngay\s*\d{1,2}\s*[/\-.]\s*\d{1,2}\s*[/\-.]\s*\d{4})")
# a date that belongs to another document: "số 130/QĐ-… ngày 10/4/2012", "ngày 06/11/2025 của Đại học …"
_CITED_INLINE = re.compile(r"\bso\s+[\w/\-&.]+\s*,?\s*ngay\b|\bngay\b[^\n]{0,30}?\d{4}\s+(?:cua|ve viec|ban hanh)\b")
_CITED = re.compile(r"^\s*(?:[-+*•]\s*)?(?:can cu|theo|xet|thuc hien|thay the|sua doi)\b")
_ACAD_YEAR = re.compile(r"(?<!\d)(20\d{2})\s*[-–—/]\s*(20\d{2})(?!\d)")
_SEMESTER = re.compile(r"\bhk\s*([123])\b|\bhoc\s*k[yi]\s*(1|2|3|i{1,2}\b|he\b)")


def _doc_type(title_f: str, body_f: str) -> str:
    best = None
    for label, kw in DOC_TYPES:
        i = title_f.find(kw)
        if i >= 0 and (best is None or i < best[0]):
            best = (i, label)
    if best:
        return best[1]
    head = body_f[:300]
    for label, kw in DOC_TYPES:
        if kw in head:
            return label
    return "khac"


def _notice_seq(text_f: str) -> int | None:
    m = _NOTICE_SEQ.search(text_f)
    return int(m.group(1)) if m else None


def _batch_seq(text_f: str) -> int | None:
    m = _BATCH_SEQ.search(text_f)
    return int(next(g for g in m.groups() if g)) if m else None


def issue_date(text: str, scan_lines: bool = True) -> str | None:
    """Issue date of a document, not a cited one.

    1. the date after the place line ('TP. Hồ Chí Minh, ngày 5 tháng 11 năm 2025');
    2. if `scan_lines`: else the first date on a line that is not a citation ('Căn cứ ...', 'số X ngày ...').
       Web posts pass scan_lines=False: their body dates are deadlines/events, the post's own date is the issue date."""
    if not text:
        return None
    m = _PLACE_DATE.search(fold(text))
    if m:
        d = parse_date(m.group(1))  # parse_date accepts the folded 'ngay .. thang .. nam ..' form
        if d:
            return d
    if not scan_lines:
        return None
    for line in text.splitlines():
        lf = fold(line)
        if _CITED.match(lf) or _CITED_INLINE.search(lf):
            continue
        d = parse_date(line)
        if d:
            return d
    return None


_PLACE_YEAR = re.compile(r"(?:ho chi minh|thu duc|di an|tp\.?|thanh pho)[^\n]{0,25}?ngay[^\n]{0,30}?nam\s*(20\d{2})")


def _place_line_year(text: str) -> int | None:
    """Year on the place-date line even when OCR garbled the day/month ('ngày 3u thang ` năm 2025')."""
    m = _PLACE_YEAR.search(fold(text))
    return int(m.group(1)) if m else None


def _academic_year(text_f: str) -> str | None:
    for m in _ACAD_YEAR.finditer(text_f):
        a, b = int(m.group(1)), int(m.group(2))
        if b == a + 1:
            return f"{a}-{b}"
    return None


def _semesters(text_f: str) -> list[str]:
    out: list[str] = []
    for m in _SEMESTER.finditer(text_f):
        v = (m.group(1) or m.group(2)).lower()
        label = {"1": "HK1", "i": "HK1", "2": "HK2", "ii": "HK2", "3": "HK3", "he": "HKH"}[v]
        if label not in out:
            out.append(label)
    return out


def extract_meta(title: str, body: str = "", pdf_text: str = "", post_date: str | None = None) -> dict:
    """Metadata for one document. Title evidence is tried first, then the start of the body/PDF.

    `doc_date` comes from the document text (date_source="text"). When the text has none, or OCR garbled the day/month,
    the web post date is used (date_source="post_date") unless the document's own year contradicts it; else None."""
    title_f = fold(title)
    head = (body[:3000] + "\n" + pdf_text[:3000])
    head_f = fold(head)
    dn = _DOC_NUMBER.search(title) or _DOC_NUMBER.search(head)
    doc_number = re.sub(r"\s*/\s*", "/", dn.group(1)).strip() if dn else None
    doc_year = None
    if doc_number:
        y = next((p for p in doc_number.split("/") if re.fullmatch(r"(19|20)\d{2}", p)), None)
        doc_year = int(y) if y else None
    sems = _semesters(title_f) or _semesters(head_f)
    doc_date = issue_date(pdf_text[:2500]) or issue_date(body[:1500], scan_lines=False)
    date_source = "text" if doc_date else None
    if not doc_date and post_date:
        y = _place_line_year(pdf_text[:3000])
        if y is None or str(y) == post_date[:4]:
            doc_date, date_source = post_date, "post_date"
    return {
        "doc_type": _doc_type(title_f, fold(body)),
        "doc_number": doc_number,
        "doc_year": doc_year,
        "notice_seq": _notice_seq(title_f) or _notice_seq(head_f[:600]),
        "batch_seq": _batch_seq(title_f) or _batch_seq(head_f[:600]),
        "academic_year": _academic_year(title_f) or _academic_year(head_f),
        "semester": sems[0] if sems else None,
        "semesters": sems,
        "doc_date": doc_date,
        "date_source": date_source,
    }


# ---- series grouping and de-duplication ---------------------------------------------------
_SERIES_NOISE = re.compile(
    r"thong bao\s*(so\s*)?\d*|\blan\s*(thu\s*)?\d+|\bdot\s*\d+|\bso\s*[:]?\s*\d+(/[\w\-\.]+)*|"
    r"\bhk\s*[123]\b|hoc\s*k[yi]\s*\w+|nam hoc\s*\d{4}\s*[-–—/]\s*\d{4}|\d{4}\s*[-–—/]\s*\d{4}|\d+"
)


def series_key(title: str, doc_type: str) -> str:
    """Same series = same doc type + same title once numbers, years and semesters are removed."""
    core = _SERIES_NOISE.sub(" ", fold(title))
    core = re.sub(r"[^a-z\s]", " ", core)
    core = " ".join(core.split())
    return hashlib.sha1(f"{doc_type}|{core}".encode()).hexdigest()[:10]


def body_fingerprint(text: str) -> str:
    return hashlib.sha1(normalize(text).encode()).hexdigest()[:16]
