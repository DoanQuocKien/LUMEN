from lumen.app.demo import highlight, results, snippet, url_of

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
    r = results(lambda q, k: [("bai-viet/x", 1.0)], {"bai-viet/x": DOC}, "học bổng")[0]
    shown = r["title"] + r["snippet"]
    assert "21520001" not in shown and "Nguyễn" not in shown and r["date"] == "2026-11-19"
    assert r["source"] is None                # the only attachment line holds an ID, so it is dropped, not shown masked
    flat = {"doc_id": "a/b", "body": "", "attachment": "học bổng"}
    assert snippet(flat, "học bổng")[1] == "attachment"   # flat text: type unknown, never claimed to be a PDF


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
