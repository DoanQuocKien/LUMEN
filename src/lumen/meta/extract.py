"""Regex metadata: 'Quyết định số X/YYYY', 'Thông báo số N', HK1/HK2, năm học, doc type. [W2-A2]

Everything except `doc_number` runs on fold()ed text (lowercase, no diacritics), so the same
functions also parse queries typed without diacritics (used by retrieve/boost.py).
"""
from __future__ import annotations

import datetime as dt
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
# 'Thông báo số N' (a numbered notice in a series) is kept apart from 'đợt N' / 'lần N' (a batch/round): a query for
# "đợt 2" must not penalise a doc that is merely "thông báo số 1" (and vice versa).
_NOTICE_SEQ_SO = re.compile(r"thong bao\s*so\s*(\d{1,3})(?![\d/])")
_NOTICE_SEQ = re.compile(r"thong bao\s*(?:so\s*)?(\d{1,3})(?![\d/])")
_BATCH_SEQ = re.compile(r"\blan\s*(?:thu\s*)?(\d{1,2})\b|\bdot\s*(\d{1,2})\b")
# "lần N" counts as a batch only beside an application/award word; "lần thứ 2" of a contest or congress is not one
_LAN_CONTEXT = re.compile(r"\b(?:xet|cap|nop|ho so|tuyen|dang ky|nhan|gia han|bo sung)\b")
_PLACE_DATE = re.compile(r"(?:ho chi minh|thu duc|di an|(?<![a-z])tp\.?|thanh pho)[^\n\d]{0,20}?,?\s*(ngay\s*\d{1,2}\s*thang\s*\d{1,2}\s*nam\s*\d{4}|ngay\s*\d{1,2}\s*[/\-.]\s*\d{1,2}\s*[/\-.]\s*\d{4})")
# a date that belongs to another document: "số 130/QĐ-… ngày 10/4/2012", "ngày 06/11/2025 của Đại học …"
_CITED_INLINE = re.compile(r"\bso\s+[\w/\-&.]+\s*,?\s*ngay\b|\bngay\b[^\n]{0,30}?\d{4}\s+(?:cua|ve viec|ban hanh)\b")
_CITED = re.compile(r"^\s*(?:[-+*•]\s*)?(?:can cu|theo|xet|thuc hien|thay the|sua doi)\b")
_ACAD_YEAR = re.compile(r"(?<!\d)(20\d{2})\s*[-–—/]\s*(20\d{2})(?!\d)")
# OCR writes the letter I for the digit 1: 'HKI', 'HK I', 'học kỳ I'
_SEMESTER = re.compile(r"\bhk\s*(1|2|3|i{1,2})\b|\bhoc\s*k[yi]\s*(1|2|3|i{1,2}\b|he\b)")
# 'học kỳ 1 của năm nhất': a semester of a student's study year, not of an academic year ('năm học' would follow)
_SEM_OF_STUDY_YEAR = re.compile(r"\s*cua\s+nam\s+(?!hoc\b)")
# a sentence that cites or implements another document: its years and semesters are not this document's
# 'Căn cứ ...' runs to the next ';' or to the 'QUYẾT ĐỊNH:' / 'Điều 1' operative part (OCR puts stray full stops inside it); 'thực hiện' / 'theo' end at a full stop too
_CITING_SENTENCE = re.compile(r"\bcan cu\b(?:(?!quyet\s*dinh\s*:|\bdieu\s*1\b)[^;]){0,600}|\b(?:thuc hien|theo(?!\s+hoc\b))\b(?:(?!\.\s)[^;\n]){0,200}")


def drop_citing_sentences(text_f: str) -> str:
    return _CITING_SENTENCE.sub(" ", text_f)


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


def _notice_seq(text_f: str, need_so: bool = False) -> int | None:
    """'thông báo số N' (title: also 'thông báo N'). In body text a bare 'thông báo 3.' is a list marker."""
    m = _NOTICE_SEQ_SO.search(text_f) if need_so else _NOTICE_SEQ.search(text_f)
    return int(m.group(1)) if m else None


def _batch_seq(text_f: str) -> int | None:
    for m in _BATCH_SEQ.finditer(text_f):
        if m.group(2) or _LAN_CONTEXT.search(text_f[max(0, m.start() - 25):m.end() + 25]):
            return int(m.group(1) or m.group(2))
    return None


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


_AY_BEFORE = re.compile(r"(?:nam hoc|\bnh|\bhk\s*[123]|hoc k[yi]\s*\w*)\W{0,4}$")
_AY_NOT = re.compile(r"(?:abet|chuan dau ra|khung|ctdt|chuong trinh)\W{0,6}$")


def _academic_year(text_f: str, anywhere: bool = True) -> str | None:
    """Consecutive-year span. `anywhere` (titles, queries): any such span; otherwise (document text) only after
    'năm học' / NH / HKn, never after ABET / chuẩn đầu ra / khung."""
    for m in _ACAD_YEAR.finditer(text_f):
        a, b = int(m.group(1)), int(m.group(2))
        if b != a + 1:
            continue
        before = text_f[max(0, m.start() - 24):m.start()]
        if _AY_NOT.search(before) or not (anywhere or _AY_BEFORE.search(before)):
            continue
        return f"{a}-{b}"
    return None


def _semesters(text_f: str) -> list[str]:
    out: list[str] = []
    for m in _SEMESTER.finditer(text_f):
        if _SEM_OF_STUDY_YEAR.match(text_f, m.end()):
            continue
        v = (m.group(1) or m.group(2)).lower()
        label = {"1": "HK1", "i": "HK1", "2": "HK2", "ii": "HK2", "3": "HK3", "he": "HKH"}[v]
        if label not in out:
            out.append(label)
    return out


_NUM_BODY = re.compile(r"\b[Ss]ố\s*([:：])?\s*(\d{1,5}(?:\s*/\s*[0-9A-ZĐ][0-9A-ZĐa-z\-\.]*){1,3})")
_NUM_TITLE = re.compile(r"(?:quyết định|kế hoạch|thông báo|công văn|hướng dẫn|nghị quyết|tờ trình|quy định|quy chế)"
                        r"\s*(?:s[ốôóo])?\s*[:：]?\s*(\d{1,5}\s*/\s*[0-9A-ZĐ][0-9A-ZĐa-z\-\.]*(?:\s*/\s*[0-9A-ZĐ][0-9A-ZĐa-z\-\.]*){0,2})", re.I)
# a number that follows a document-type word or a citing verb belongs to ANOTHER document
_CITED_TYPE = re.compile(r"(?:quyet dinh|ke hoach|nghi dinh|nghi quyet|thong tu|cong van|thong bao|chi thi|huong dan|luat|"
                         r"quy dinh|quy che|phuong an|de an|van ban)\W*$")
_CITING = re.compile(r"\b(?:can cu|thuc hien|theo|thay the|sua doi|ban hanh kem|quy dinh tai|bai bo)\b")
# issued by a higher authority: only ever cited in a university document
_HIGHER = re.compile(r"TT[GS]\b|NĐ-CP|NQ-CP|(?:^|[/-])CP\b|TTLT|BGD|BLĐ|BLD|UBND|UBDT|ĐHQG|DHQG|QH\d|BTC\b|BTP\b|BYT\b")
_FILE_NUM = re.compile(r"(?<!\d)(\d{1,5})[-_ ](?:(qd|tb|kh|cv|hd)[-_ ]?)?(dhcntt|ctsv|hdt)")
_GARBLED_HEADER = re.compile(r"\bS[ốo]\s*[:：]?[^\n]{0,14}?(QĐ|QD|TB|KH|CV)\s*[-–]\s*(?:ĐHCNTT|DHCNTT|CTSV|BM)")
_FILE_TYPE = {"qd": "QĐ", "tb": "TB", "kh": "KH", "cv": "CV", "hd": "HD"}
_HDR_TYPE = {"QĐ": "QĐ", "QD": "QĐ", "TB": "TB", "KH": "KH", "CV": "CV"}


def _near(ocr: str, name: str) -> bool:
    """OCR digits differ from the file-name digits by a dropped/added/changed single character (not just any other number)."""
    if ocr == name or (ocr.isdigit() and name.isdigit() and int(ocr) == int(name)):
        return False
    if len(ocr) == len(name):
        return sum(x != y for x, y in zip(ocr, name)) == 1
    short, long_ = sorted((ocr, name), key=len)
    return len(long_) - len(short) == 1 and any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def _clean_num(raw: str) -> str:
    return re.sub(r"\s*/\s*", "/", raw).strip()


def _own_number(text: str) -> str | None:
    """First 'Số: N/...' of the document header, skipping numbers it cites or that a higher authority issued."""
    for m in _NUM_BODY.finditer(text):
        num = _clean_num(m.group(2))
        prev = fold(text[max(0, m.start() - 70):m.start()])
        if _CITED_TYPE.search(prev) or _CITING.search(prev) or _HIGHER.search(num.upper()):
            continue
        if re.fullmatch(r"\d+/(?:19|20)\d{2}", num) and not m.group(1):
            continue  # "Số 04/2026" of a talk series, not a document number
        return num
    return None


def _doc_number(title: str, body: str, pdf_text: str, file_names: list[str], ocr_used: bool = False) -> str | None:
    t = _NUM_TITLE.search(title)
    if t:
        return _clean_num(t.group(1))
    chunks = [c for c in pdf_text.split("\f") if c.strip()]  # one chunk per attachment (build.py joins with form feeds)
    if len(chunks) >= 3:  # a bundle of documents has no single number of its own
        return None
    own = [n for n in (_own_number(c[:3000]) for c in chunks) if n]
    if len(set(own)) >= 2:
        return None
    num = own[0] if own else None
    if num is None and not re.search(r"bieu mau|mau don|\bmau\b", fold(title)):
        num = _own_number(body[:3000])  # web posts that quote their own number
    files = {int(m.group(1)): m for m in (_FILE_NUM.search(fold(n)) for n in file_names) if m}
    if len(files) >= 2:  # several numbered decisions attached: keep only a clean text-layer header number
        return None if (num is None or ocr_used) else num
    if len(files) == 1:  # one numbered attachment: its name repairs an OCR-damaged number
        (fnum, m), = files.items()
        hdr = _GARBLED_HEADER.search(pdf_text[:3000])  # the header "Số: ... /QĐ-ĐHCNTT" with unreadable digits
        ftype = _FILE_TYPE.get(m.group(2)) or (_HDR_TYPE.get(hdr.group(1)) if hdr else None)
        if ftype == "KH" and num is not None and not _near(num.split("/")[0], str(fnum)):
            # for a plan (KH) the file-name prefix is a portal index, not its number; a readable header number
            # wins (the name only repairs an unreadable or one-character-off number). QĐ/TB prefixes are numbers.
            return num
        composed = f"{fnum}/{ftype}-{'CTSV' if m.group(3) == 'ctsv' else 'ĐHCNTT'}" if ftype else None
        if composed is None:
            return num
        if num is None:
            if hdr:
                return composed
        else:
            lead = num.split("/")[0]
            if lead.isdigit() and int(lead) != fnum and (ocr_used or len(lead) < len(str(fnum)) or _near(lead, str(fnum))):
                return composed  # scanned header or dropped digit: the file name wins
    return num


_FILE_DATE = re.compile(r"(?<!\d)(\d{1,2})[-_](\d{1,2})[-_]((?:19|20)\d{2})(?!\d)")
_FILE_TYPE_TITLE = {"qd": "quyet_dinh", "tb": "thong_bao", "kh": "ke_hoach", "cv": "cong_van", "hd": "huong_dan"}


def _file_date(file_names: list[str], post_date: str | None, doc_type: str) -> str | None:
    """Issue date typed into the name of the one numbered attachment ('1629_qd_dhcntt26_12_2025_scan.pdf')."""
    found = {}
    for n in file_names:
        f = fold(n)
        m, d = _FILE_NUM.search(f), _FILE_DATE.search(f)
        if m and d:
            found[(m.group(1), m.group(2))] = (parse_date(f"{d.group(1)}/{d.group(2)}/{d.group(3)}"), m.group(2))
    dates = {v[0] for v in found.values() if v[0]}
    if len(found) != 1 or len(dates) != 1:
        return None
    (date, ftype), = ((v[0], v[1]) for v in found.values())
    if not date or not _plausible(date, None):
        return None
    if post_date:
        p = dt.date.fromisoformat(post_date[:10])
        d = dt.date.fromisoformat(date)
        if d > p + dt.timedelta(days=30):
            return None
        if d < p - dt.timedelta(days=365) and _FILE_TYPE_TITLE.get(ftype) != doc_type:
            return None  # an old regulation attached to a newer notice of another kind
    return date


def _plausible(date: str | None, post_date: str | None) -> str | None:
    """An issue date cannot be before 2005, after next year, more than a year before the post (a post attaching an old regulation is dated by the post), or after it was posted."""
    if not date:
        return None
    d = dt.date.fromisoformat(date)
    if not 2005 <= d.year <= dt.date.today().year + 1:
        return None
    if post_date:
        p = dt.date.fromisoformat(post_date[:10])
        if d > p + dt.timedelta(days=30) or d < p - dt.timedelta(days=365):
            return None
    return date


def extract_meta(title: str, body: str = "", pdf_text: str = "", post_date: str | None = None,
                 file_names: list[str] | None = None, ocr_used: bool = False) -> dict:
    """Metadata for one document. Title evidence is tried first, then the start of the body/PDF.

    `doc_date` comes from the document text (date_source="text"). When the text has none, or OCR garbled the day/month,
    the web post date is used (date_source="post_date") unless the document's own year contradicts it; else None."""
    title_f = fold(title)
    head = (body[:3000] + "\n" + pdf_text[:3000])
    head_f = fold(head)
    doc_number = _doc_number(title, body, pdf_text, file_names or [], ocr_used)
    doc_year = None
    if doc_number:
        y = next((p for p in doc_number.split("/") if re.fullmatch(r"(19|20)\d{2}", p)), None)
        doc_year = int(y) if y else None
    own_f = drop_citing_sentences(head_f)  # years/semesters of cited or implemented documents are not ours
    sems = _semesters(title_f)
    sem_single = bool(sems)
    if not sems:
        sems = _semesters(own_f)
        sem_single = len(sems) == 1  # a text spanning several semesters has no single one; `semesters` keeps them all
    ay = _academic_year(title_f)
    if not ay:
        ay = _academic_year(own_f, anywhere=False)
        if ay and post_date:  # an academic year that ended over a year before the post is a cited, older one
            if dt.date(int(ay[-4:]), 8, 31) < dt.date.fromisoformat(post_date[:10]) - dt.timedelta(days=365):
                ay = None
    # only the issuing-place line ("TP.HCM, ngày D tháng M năm Y") counts: other dates are events, periods, citations
    cand = issue_date(pdf_text[:2500], scan_lines=False) or issue_date(body[:1500], scan_lines=False)
    doc_date = _plausible(cand, post_date)
    date_source = "text" if doc_date else None
    doc_type = _doc_type(title_f, fold(body))
    if not doc_date:
        doc_date = _file_date(file_names or [], post_date, doc_type)
        date_source = "file_name" if doc_date else None
    if not doc_date and post_date:
        y = _place_line_year(pdf_text[:3000])
        # the attachment is an older regulation (valid date, year long before the post): date the post itself
        old_attachment = bool(cand) and cand < post_date[:10] and int(post_date[:4]) - int(cand[:4]) >= 1
        if y is None or str(y) == post_date[:4] or old_attachment:
            doc_date, date_source = post_date, "post_date"
    return {
        "doc_type": doc_type,
        "doc_number": doc_number,
        "doc_year": doc_year,
        "notice_seq": _notice_seq(title_f) or _notice_seq(head_f[:600], need_so=True),
        "batch_seq": _batch_seq(title_f) or _batch_seq(head_f[:600]),
        "academic_year": ay,
        "semester": sems[0] if sems and sem_single else None,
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
