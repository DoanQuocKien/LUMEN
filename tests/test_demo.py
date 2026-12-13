from lumen.app.demo import highlight, results, snippet, url_of

DOC = {"doc_id": "bai-viet/x", "title": "Học bổng 21520001 Nguyễn Văn An", "date": "2026-11-19T15:02:02+07:00",
       "body": "thông báo chung", "attachment": "danh sách học bổng khuyến khích học tập 21520001 Nguyễn Văn An"}


def test_url_and_mask():
    assert url_of("daa/y") == "https://daa.uit.edu.vn/y" and url_of("bai-viet/x") == "https://ctsv.uit.edu.vn/bai-viet/x"
    r = results(lambda q, k: [("bai-viet/x", 1.0)], {"bai-viet/x": DOC}, "học bổng")[0]
    assert "21520001" not in r["title"] + r["snippet"] and "Nguyễn" not in r["title"] + r["snippet"]
    assert r["from_pdf"] and r["date"] == "2026-11-19"


def test_highlight_accent_insensitive_and_escaped():
    assert highlight("Học <i> bổng", "hoc bong") == "<b>Học</b> &lt;i&gt; <b>bổng</b>"
