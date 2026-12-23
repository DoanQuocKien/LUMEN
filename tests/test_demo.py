import json

import pytest

from lumen.app.demo import (EXAMPLES, ROOT, about, card, dev_grades, highlight, mask_names, results, snippet, url_of,
                            why_empty)

DOC = {"doc_id": "bai-viet/x", "title": "Học bổng 21520001 Nguyễn Văn An", "date": "2026-11-19T15:02:02+07:00",
       "body": "thông báo chung", "attachment": "danh sách học bổng khuyến khích học tập 21520001 Nguyễn Văn An"}


def test_url_prefers_stored_uit_url_and_never_invents_one():
    assert url_of({"doc_id": "daa/y"}) == "https://daa.uit.edu.vn/y"
    assert url_of({"doc_id": "bai-viet/x"}) == "https://ctsv.uit.edu.vn/bai-viet/x"
    assert url_of({"doc_id": "0123456789ab", "url": "https://daa.uit.edu.vn/p/1"}) == "https://daa.uit.edu.vn/p/1"
    assert url_of({"doc_id": "0123456789ab"}) is None                                   # hash id, no URL: plain text
    assert url_of({"doc_id": "0123456789ab", "url": "http://ctsv.uit.edu.vn/p"}) is None   # not https
    assert url_of({"doc_id": "0123456789ab", "url": "https://evil.example/p"}) is None     # not a UIT host
    assert url_of({"doc_id": "bai-viet/x", "url": "https://ctsv.uit.edu.vn.evil.example/p"}) == "https://ctsv.uit.edu.vn/bai-viet/x"


def test_mask_title_and_attachment_flat_text():
    r = results([("bai-viet/x", 1.0)], {"bai-viet/x": DOC}, "học bổng")[0]
    shown = r["title"] + r["snippet"]
    assert "21520001" not in shown and "Nguyễn" not in shown and r["date"] == "2026-11-19"
    assert r["source"] is None                # the only attachment line holds an ID, so it is dropped, not shown masked
    flat = {"doc_id": "a/b", "body": "", "attachment": "học bổng"}
    assert snippet(flat, "học bổng")[1] == "tệp"   # flat text: type unknown, never claimed to be a PDF


def test_name_cannot_survive_window_cut_after_its_id():
    # ID at word 30, name at 31-33, query match at 43: the 40-word window starts after the ID, so masking per window failed.
    words = ["tu"] * 29 + ["21520001", "Nguyễn", "Văn", "An"] + ["x"] * 9 + ["học", "bổng"]
    doc = {"doc_id": "a/b", "title": "t", "body": "\n".join(" ".join(words[i:i + 1]) for i in range(0, 0)) or "",
           "attachments": [{"ext": "pdf", "text": " ".join(words[:29]) + "\n21520001 Nguyễn Văn An\n" + " ".join(words[33:])}]}
    snip, label = snippet(doc, "học bổng")
    assert "Nguyễn" not in snip and "21520001" not in snip and label == "PDF"


def test_wrapped_name_line_and_attachment_boundary():
    doc = {"doc_id": "a/b", "title": "t", "body": "mở đầu\nLê Văn Bình\nhọc bổng",
           "attachments": [{"ext": "docx", "text": "học"}, {"ext": "pdf", "text": "bổng"}]}
    snip, label = snippet(doc, "học bổng")
    assert "Bình" not in snip and label is None            # the body holds both query words; windows do not mix files
    only = {"doc_id": "a/b", "body": "", "attachments": [{"ext": "docx", "text": "học bổng"}, {"ext": "pdf", "text": "khác"}]}
    assert snippet(only, "học bổng")[1] == "DOCX"           # DOCX is not labelled PDF


def test_highlight_accent_insensitive_and_escaped():
    assert highlight("Học <i> bổng", "hoc bong") == "<b>Học</b> &lt;i&gt; <b>bổng</b>"


def test_badge_reads_both_corpus_formats():
    def label(att):
        return snippet({"doc_id": "a/b", "body": "", "attachments": [{**att, "text": "học bổng"}]}, "học bổng")[1]
    assert label({"type": "pdf", "has_text_layer": False}) == "PDF scan"     # the W2 snapshot says `type`, build.py `ext`
    assert label({"type": "pdf", "has_text_layer": True}) == label({"ext": ".pdf"}) == "PDF"


def test_names_masked_inside_sentences_but_places_kept():
    assert mask_names("trao cho sinh viên Nguyễn Văn An và TRẦN THỊ BÌNH, khoa") == "trao cho sinh viên [tên] và [tên], khoa"
    for text in ("Đại học Quốc gia Thành phố Hồ Chí Minh", "ĐOÀN THANH NIÊN", "Hồ sơ gồm", "trình độ Cao đẳng", "Hà Nội"):
        assert mask_names(text) == text


def test_why_empty_names_the_missing_words():
    post = {"bao": {"a"}, "luu": {"b"}}
    said = why_empty(post, "bảo lưu ko")
    assert "“ko”" in said and "“bao”" not in said
    assert "không bài nào chứa đủ cả 2" in why_empty(post, "bảo lưu")


def test_card_escapes_corpus_text():
    r = {"rank": 1, "title": "<script>x</script>", "url": 'https://ctsv.uit.edu.vn/a"b', "date": "", "snippet": "<img>", "source": None}
    h = card(r, "x", 2)
    assert "<script>" not in h and "<img>" not in h and 'a"b' not in h and "Trả lời đúng câu hỏi" in h


def test_rows_masked_in_the_corpus_are_not_shown_and_slashes_split_words():
    d = {**DOC, "body": "******** [ten] MTIC2025 học bổng\nNộp đơn Bảo lưu/Chuyển ngành", "attachments": []}
    text, _ = snippet(d, "học bổng bảo lưu")
    assert "[ten]" not in text and "*" not in text and "MTIC2025" not in text
    assert "<b>Bảo</b> <b>lưu</b>/Chuyển" in highlight(text, "bao luu")
    assert "<b>" not in highlight("Báo giá", "bao luu")   # a stop word alone is not a match


def test_about_never_claims_ocr_the_corpus_does_not_have():
    scan = {"type": "pdf", "has_text_layer": False, "text": ""}
    assert "chưa qua OCR" in about([{"attachments": [scan]}])
    assert "OCR trong 1 trên 2" in about([{"attachments": [scan, {**scan, "text": "chữ"}]}])
    assert "OCR" not in about([{"attachments": []}])


def test_examples_are_dev_queries():
    assert set(EXAMPLES.values()) <= set(dev_grades())


def test_page_runs_with_two_systems(tmp_path, monkeypatch):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    import lumen.retrieve.systems as systems
    docs = [{"doc_id": "bai-viet/a", "title": "Bảo lưu kết quả học tập", "date": "2026-01-02", "body": "đơn xin bảo lưu", "attachments": []},
            {"doc_id": "bai-viet/b", "title": "Học bổng", "date": "2026-01-03", "body": "sinh viên Nguyễn Văn An 21520001", "attachments": []}]
    path = tmp_path / "docs.jsonl"
    path.write_text("\n".join(json.dumps(d) for d in docs), encoding="utf-8")
    monkeypatch.setenv("LUMEN_DOCS", str(path))
    for home in ("HOME", "USERPROFILE"):          # keep the on-disk result cache inside tmp_path
        monkeypatch.setenv(home, str(tmp_path))
    real = systems.build
    monkeypatch.setattr(systems, "build", lambda s, d, c: real("S2" if s == "S7" else s, d, c))   # no models in tests
    at = AppTest.from_file(str(ROOT / "src/lumen/app/demo.py"), default_timeout=60).run()
    assert not at.exception
    at.text_input(key="q").set_value("bảo lưu học bổng ko").run()
    shown = " ".join(h.proto.body for h in at.get("html"))
    assert not at.exception and "Không tìm thấy bài nào" in shown and "“ko”" in shown      # S0, left
    assert "bai-viet/a" in shown and "Nguyễn" not in shown and "21520001" not in shown      # S7 stand-in, right
