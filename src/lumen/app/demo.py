"""Streamlit demo: one query, two systems side by side (S0 vs S7 by default). [W4-2]

Run from the repo root (see scripts/README.md):  python -m streamlit run src/lumen/app/demo.py
Corpus: paths.docs in configs/default.yaml, or the file named by the LUMEN_DOCS environment variable.
A prefilled query can be passed in the address: http://localhost:8501/?q=bao+luu

Rankings are cached on disk per corpus, settings, system and query, so a query run during rehearsal shows at once later,
without loading the models. The page says when a result comes from that cache and how long the first run took.

The reranker runs in half precision here to fit a 6 GB laptop GPU; the reported runs use full precision. On 16 W2 dev
queries both gave the same first post and the same ten posts, in a different order for two (both models halved).

Privacy (docs/PROJECT_SPECIFICATION.md PR2). Snippets are built only from lines that are safe to show: each body or
attachment text is split into lines first, every line holding an MSSV is dropped (not just masked), and so are lines
that are only a person-style name (a student-list row wrapped onto its own line). Windows never cross an attachment
boundary. Names that start with a common Vietnamese surname are replaced by [tên], also inside sentences, in titles and
snippets. Limits: lowercase names, names whose surname OCR misread, and rare surnames are not recognised. Results link to
the public post, not to the PDF, because award lists carry names.
"""
import csv
import functools
import hashlib
import html
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))   # so `streamlit run` finds the lumen package

from lumen.index.boolean import BooleanIndex
from lumen.text.normalize import fold, tokens
from lumen.text.pii import has_mssv, looks_like_name_row, mask_mssv, scrub_student_rows

# Names as on the slides: S0 Boolean, S2 BM25F, S5 Hybrid, S7 Rerank+.
SYSTEMS = {
    "S0": ("Boolean", "Bài phải có đủ mọi từ trong câu, giống ô tìm kiếm trên trang của trường. Bài mới xếp trước."),
    "S2": ("BM25F", "Chấm điểm theo từng từ, từ nằm ở tiêu đề được tính nặng hơn."),
    "S5": ("Hybrid", "Hợp nhất hai bảng xếp hạng: theo từ (BM25F) và theo nghĩa (Dense)."),
    "S7": ("Rerank+", "Lấy kết quả của Hybrid, chấm lại 50 bài đầu bằng cross-encoder, rồi cộng điểm theo ngày đăng và chủ đề."),
}
# From the W2 dev set, chosen to show different cases: abbreviations, an answer inside a PDF, a query where S0 also works, no answer.
EXAMPLES = {
    "Viết tắt, không dấu": "bao luu 1 hk can giay to gi",
    "Câu hỏi đầy đủ": "Em muốn phúc khảo điểm thi thì cần nộp giấy tờ gì?",
    "Đáp án trong PDF": "Trong hướng dẫn đăng ký học phần, muốn xóa môn đã chọn thì bấm vào đâu?",
    "Boolean cũng tìm được": "thời gian đăng ký ở lại ký túc xá dịp Tết 2026",
    "Không có đáp án": "Muon su dung phong in tranh khac go can dk truoc ko?",
}
GRADES = {2: "Trả lời đúng câu hỏi", 1: "Có liên quan"}
DEV = ROOT / "data/eval/w2_dev_adjudicated"
HOSTS = {"ctsv.uit.edu.vn", "daa.uit.edu.vn"}
_PATH_ID = re.compile(r"^(?:daa/)?[a-z0-9][a-z0-9_.%/-]*$")
_HASH_ID = re.compile(r"^[0-9a-f]{12}$")
_SURNAMES = ("Nguyễn|Trần|Lê|Phạm|Huỳnh|Hoàng|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Đinh|Trịnh|Trương|Lâm|Mai|Hà|Cao|Châu|Tạ|"
             "Thái|Phùng|Vương|Lương|Lưu|Đào|Đoàn|Tô|Tống|Quách|Lã|Kiều|Tăng|Thân|Nông|Triệu|Khổng|Hứa|Thạch|Chu|Doãn|Nghiêm|Tôn|Diệp|"
             "Nguyen|Tran|Pham|Huynh")
# ordinary phrases that start like a surname; anything missing here is only masked too much, never too little
_NOT_NAMES = r"(?:Hồ Chí Minh|Hồ Sơ|Hà Nội|Cao Đẳng|Cao Học|Đoàn Thanh Niên|Đoàn TNCS|Đoàn Khoa|Đoàn Trường|Đoàn Hội|Thái Độ|Thái Bình|Lý Lịch|Lý Đại|Lý Thuyết|Châu Âu|Châu Á|Lâm Đồng)"
_CAP = r"(?:[A-ZÀ-ỸĐ][a-zà-ỹđ]+|[A-ZÀ-ỸĐ]{2,})"
_PERSON = re.compile(rf"(?<!\w)(?!(?i:{_NOT_NAMES})(?!\w))(?:{_SURNAMES}|{_SURNAMES.upper()})(?:\s+{_CAP}){{1,4}}(?!\w)")


def url_of(doc: dict) -> str | None:
    """Stored source URL if it is https on a UIT host; else a link built from a recognised path id; else None."""
    u = doc.get("url") or ""
    sp = urlsplit(u)
    if sp.scheme == "https" and sp.hostname in HOSTS:
        return u
    did = doc.get("doc_id") or ""
    if _HASH_ID.match(did) or not _PATH_ID.match(did):
        return None
    return "https://daa.uit.edu.vn/" + did[4:] if did.startswith("daa/") else "https://ctsv.uit.edu.vn/" + did


def mask_names(text: str) -> str:
    return _PERSON.sub("[tên]", text)


def safe(text: str) -> str:
    return mask_names(mask_mssv(scrub_student_rows(text or "")))


def _safe_words(text: str) -> list[str]:
    """Words of the lines that may be shown: student rows (raw, or already masked in the corpus) and bare names are dropped."""
    keep = [ln for ln in (text or "").splitlines()
            if not has_mssv(ln) and "********" not in ln and "[ten]" not in ln and not looks_like_name_row(ln)]
    return mask_names(" ".join(keep)).split()


def _segments(doc: dict) -> list[tuple[str | None, str]]:
    """(source label, text); label None for the body, 'PDF'/'PDF scan'/'DOCX'/... per attachment, 'tệp' if unknown."""
    segs = [(None, doc.get("body") or "")]
    atts = doc.get("attachments")
    if atts:
        for a in atts:
            kind = (a.get("ext") or a.get("type") or "").lstrip(".").upper() or "tệp"
            if kind == "PDF" and a.get("has_text_layer") is False:
                kind = "PDF scan"
            segs.append((kind, a.get("text") or ""))
    elif doc.get("attachment"):
        segs.append(("tệp", doc["attachment"]))
    return segs


def snippet(doc: dict, query: str, width: int = 240) -> tuple[str, str | None]:
    """Best 40-word window for the query inside one body or attachment text; second value is its source label."""
    q = set(tokens(query, stop=True))
    best, best_score, label = "", -1, None
    for lab, text in _segments(doc):
        words = _safe_words(text)
        for s in range(0, max(len(words), 1), 30):
            win = words[s:s + 40]
            score = len(q & set(tokens(" ".join(win))))
            if score > best_score:
                best, best_score, label = " ".join(win), score, lab
    if len(best) > width:
        best = best[:width].rsplit(" ", 1)[0] + "…"
    return mask_mssv(best), label


def highlight(text: str, query: str) -> str:
    """HTML-escape, then bold whole words that match a query term (accent-insensitive). A stop word is bolded only beside
    the same word as in the query: "bao" is one (from "bao nhiêu"), but "bảo lưu" should be bold as a whole."""
    q, words = set(tokens(query, stop=True)), tokens(query)
    pairs = {p for p in zip(words, words[1:]) if q & set(p)}
    parts = re.split(r"(\W+)", text)   # words at even positions; splits on punctuation too: "lưu/Chuyển" is two words
    w = [fold(p) for p in parts[::2]]
    hit = [x in q or (i > 0 and (w[i - 1], x) in pairs) or (x, "".join(w[i + 1:i + 2])) in pairs for i, x in enumerate(w)]
    return "".join(f"<b>{html.escape(p)}</b>" if i % 2 == 0 and p and hit[i // 2] else html.escape(p)
                   for i, p in enumerate(parts))


def results(hits, docs_by_id: dict, query: str) -> list[dict]:
    rows = []
    for rank, (doc_id, score) in enumerate(hits, 1):
        d = docs_by_id[doc_id]
        snip, source = snippet(d, query)
        rows.append({"rank": rank, "doc_id": doc_id, "url": url_of(d), "title": safe(d.get("title", "")),
                     "date": (d.get("date") or "")[:10], "snippet": snip, "source": source, "score": score})
    return rows


def why_empty(post: dict, query: str) -> str:
    """Why Boolean AND found nothing: which query words are in no post at all."""
    words = list(dict.fromkeys(tokens(query)))
    missing = [w for w in words if not post.get(w)]
    if missing:
        listed = ", ".join(f"“{w}”" for w in missing)
        return f"Câu có {len(words)} từ khác nhau. Không bài nào chứa {listed}."
    return f"Câu có {len(words)} từ khác nhau. Từ nào cũng có trong kho bài, nhưng không bài nào chứa đủ cả {len(words)}."


def dev_grades() -> dict[str, dict[str, int]]:
    """Dev query text -> {doc_id: adjudicated W2 grade}."""
    with open(DEV / "queries_dev.tsv", encoding="utf-8", newline="") as f:
        text = {r["qid"]: r["query"] for r in csv.DictReader(f, delimiter="\t")}
    out = {q: {} for q in text.values()}
    for line in (DEV / "qrels_dev.txt").read_text(encoding="utf-8").splitlines():
        qid, _, doc_id, grade = line.split()
        out[text[qid]][doc_id] = int(grade)
    return out


def about(docs: list[dict]) -> str:
    """Corpus size and what it knows about scanned PDFs, counted from the loaded file: the W2 snapshot has no OCR text."""
    scans = [a for d in docs for a in d.get("attachments") or [] if a.get("has_text_layer") is False]
    read = sum(bool((a.get("text") or "").strip()) for a in scans)
    out = f"Kho bài gồm {len(docs)} bài đăng."
    if read:
        out += f" Đã đọc chữ bằng OCR trong {read} trên {len(scans)} tệp PDF scan."
    elif scans:
        out += f" {len(scans)} tệp PDF scan chưa qua OCR, nên các bài đó chỉ tìm được qua tiêu đề và nội dung bài đăng."
    return out


def seconds(ms: float) -> str:
    if ms < 1:
        return "chưa đến 1 mili giây"
    return f"{ms:.0f} mili giây" if ms < 1000 else f"{ms / 1000:.1f} giây".replace(".", ",")


def card(r: dict, query: str, grade: int | None) -> str:
    """One result as HTML; every corpus string is escaped."""
    title = html.escape(r["title"])
    if r["url"]:
        title = f'<a href="{html.escape(r["url"])}" target="_blank" rel="noopener">{title}</a>'
    y, m, d = r["date"].split("-") if r["date"].count("-") == 2 else ("", "", "")
    meta = [f"<span>{d}/{m}/{y}</span>" if y else "<span>Không rõ ngày đăng</span>"]
    if r["source"]:
        meta.append(f'<span class="tag">Trích từ {html.escape(r["source"])}</span>')
    if grade in GRADES:
        meta.append(f'<span class="tag g{grade}">{GRADES[grade]}</span>')
    snip = highlight(r["snippet"], query) or "<i>Bài này không có phần chữ để trích.</i>"
    return (f'<li><div class="rank">{r["rank"]}</div><div><div class="title">{title}</div><div class="meta">{"".join(meta)}</div>'
            f'<div class="snip">{snip}</div></div></li>')


CSS = """<style>
.block-container{max-width:1500px;padding-top:1.4rem}
.head{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 1.2rem}
.head h1{font-family:Cambria,Georgia,serif;font-size:2.2rem;padding:0;margin:0;letter-spacing:.02em}
.head p{color:#4A5F63;margin:0}
.how{color:#4A5F63;font-size:.92rem;min-height:2.9em;margin:0;line-height:1.45}
.took{color:#4A5F63;font-size:.9rem;margin:0 0 .5rem}
ol.res{list-style:none;margin:0!important;padding:0!important}
.res li{display:grid;grid-template-columns:1.7rem 1fr;gap:.5rem;padding:.9rem 0;margin:0;border-top:1px solid #D7E2E3}
.rank{font-family:Cambria,Georgia,serif;font-size:1.5rem;line-height:1.3;color:#4A5F63}
.title{font-weight:600;font-size:1.08rem;line-height:1.4}
.title a{color:#12343B;text-decoration:none}
.title a:hover,.title a:focus-visible{text-decoration:underline}
.meta{display:flex;flex-wrap:wrap;gap:.35rem .6rem;align-items:center;font-size:.88rem;color:#4A5F63;margin:.2rem 0 .3rem}
.tag{background:#EAF3F2;color:#12343B;border-radius:4px;padding:.05rem .45rem}
.tag.g2{background:#0A6F69;color:#fff}
.tag.g1{background:#fff;box-shadow:inset 0 0 0 1px #0A6F69;color:#0A6F69}
.snip{line-height:1.55;overflow-wrap:anywhere}
.snip i{color:#4A5F63}
.snip b{background:#FBE3D2;color:#17282D;font-weight:600;border-radius:2px;padding:0 .1em}
.stElementContainer:has(.stButton),.stButton,.stButton button{width:100%!important}
.none{background:#EAF3F2;border-radius:6px;padding:1rem 1.1rem;line-height:1.55}
.none strong{display:block;font-size:1.08rem}
</style>"""


def _load():
    import streamlit as st
    from lumen.config import load_config, resolve
    from lumen.index.dense import Dense
    from lumen.retrieve.systems import build, load_docs

    if not hasattr(Dense._load, "cache_info"):   # S5 next to S7 shares one bge-m3 instead of loading it twice
        Dense._load = staticmethod(functools.lru_cache(maxsize=1)(Dense._load))

    @st.cache_resource(show_spinner="Đang đọc kho bài")
    def corpus():
        cfg = load_config()
        path = resolve(os.environ.get("LUMEN_DOCS") or cfg["paths"]["docs"])
        cfg["paths"]["docs"] = str(path)
        cfg["rerank"]["half"] = True
        docs = load_docs(cfg)
        settings = {k: cfg.get(k) for k in ("bm25", "dense", "fusion", "rerank", "boost", "intent")}
        # ponytail: code changes are not in the key; delete the cache (streamlit cache clear) after editing a system
        key = hashlib.sha256(path.read_bytes() + json.dumps(settings, sort_keys=True, default=str).encode()).hexdigest()
        return cfg, docs, {d["doc_id"]: d for d in docs}, BooleanIndex(docs).post, key

    @st.cache_resource(show_spinner="Đang nạp hệ thống, lần đầu có thể mất một đến hai phút")
    def engine(system):
        cfg, docs, *_ = corpus()
        search = build(system, docs, cfg)
        search("khởi động", 1)   # the first GPU call is slow; do it here, not on the first question
        return search

    @st.cache_data(persist="disk", show_spinner=False)
    def ranking(system, query, k, key):
        search = engine(system)
        t = time.perf_counter()
        hits = search(query, k)
        return hits, (time.perf_counter() - t) * 1000, time.time()

    return st, corpus, engine, ranking


def main():
    st, corpus, engine, ranking = _load()
    st.set_page_config(page_title="LUMEN", layout="wide")
    st.html(CSS)
    st.html('<div class="head"><h1>LUMEN</h1><p>Tìm thông báo, quy định và biểu mẫu trên ctsv.uit.edu.vn và daa.uit.edu.vn</p></div>')
    _, docs, by_id, post, key = corpus()
    st.session_state.setdefault("q", st.query_params.get("q", ""))
    query = st.text_input("Câu hỏi", key="q", label_visibility="collapsed", placeholder="Ví dụ: bao luu 1 hk can giay to gi").strip()
    for col, (label, text) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
        col.button(label, help=text, on_click=st.session_state.update, args=({"q": text},))

    grades = dev_grades().get(query, {})
    picked = []
    columns = st.columns(2, gap="large")
    for col, side, default in zip(columns, ("trái", "phải"), ("S0", "S7")):
        with col:
            system = st.selectbox(f"Hệ bên {side}", list(SYSTEMS), index=list(SYSTEMS).index(default),
                                  format_func=lambda s: SYSTEMS[s][0])
            st.html(f'<p class="how">{SYSTEMS[system][1]}</p>')
            picked.append(system)
    slots = [col.empty() for col in columns]
    if query:
        for slot in slots:   # clear the last results first, so they never stand under another system's name
            slot.html('<p class="took">Đang tìm…</p>')
    for col, slot, system in zip(columns, slots, picked):
        with col:
            if not query:
                engine(system)   # warm up while nobody is waiting for an answer
                continue
            hits, ms, ran_at = ranking(system, query, 10, key)
            saved = " (đã lưu từ lần chạy trước)" if time.time() - ran_at > 5 else ""
            if not hits:
                slot.html(f'<div class="none"><strong>Không tìm thấy bài nào</strong>{html.escape(why_empty(post, query))}</div>')
                continue
            cards = "".join(card(r, query, grades.get(r["doc_id"])) for r in results(hits, by_id, query))
            slot.html(f'<p class="took">{len(hits)} bài đầu, tìm trong {seconds(ms)}{saved}</p><ol class="res">{cards}</ol>')

    note = about(docs) + " Tên người và mã số sinh viên đã được che."
    if grades:
        note += " Nhãn “Trả lời đúng câu hỏi” và “Có liên quan” lấy từ tập dev W2 sau phân xử, phần lớn câu trong tập này do AI soạn nháp."
    st.caption(note)


if __name__ == "__main__":
    main()
