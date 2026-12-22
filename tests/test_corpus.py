import json

from lumen.corpus.build import build_corpus, make_passages, split_passages


def test_split_passages():
    text = " ".join(f"w{i}" for i in range(500))
    ps = split_passages(text, 200, 30)
    assert [len(p.split()) for p in ps] == [200, 200, 160]
    assert ps[1].split()[:30] == ps[0].split()[-30:]
    assert split_passages("a b c") == ["a b c"] and split_passages("") == []


def _post(i, title, body, atts=()):
    return {"url": f"https://ctsv.uit.edu.vn/bai-viet/p{i}", "title": title, "date": "2025-03-14",
            "body_text": body, "attachments": list(atts), "related": [], "external_links": []}


def test_build_corpus_end_to_end(tmp_path, text_pdf):
    posts = [_post(1, "Thông báo số 2 học bổng", "Nội dung " * 300),
             _post(2, "Quyết định", "", [{"url": "https://ctsv.uit.edu.vn/f/a.pdf", "name": "a.pdf", "ext": "pdf"}]),
             _post(3, "Thông báo số 2 học bổng", "Nội dung " * 300),  # exact duplicate of p1
             _post(4, "Mẫu đơn", "x", [{"url": "https://ctsv.uit.edu.vn/f/missing.pdf", "name": "m.pdf", "ext": "pdf"}])]
    pj = tmp_path / "posts.jsonl"
    pj.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in posts), encoding="utf-8")
    fp = lambda u: text_pdf if u.endswith("a.pdf") else None  # noqa: E731
    args = (pj, tmp_path, tmp_path / "ocr", tmp_path / "docs.jsonl", tmp_path / "pass.jsonl", fp)
    res = build_corpus(*args)
    res2 = build_corpus(*args)
    assert res == res2 and res["docs"] == 4 and res["duplicates"] == 1
    docs = {json.loads(l)["url"][-2:]: json.loads(l) for l in (tmp_path / "docs.jsonl").read_text(encoding="utf-8").splitlines()}
    assert docs["p2"]["content_source"] == "pdf" and docs["p2"]["attachments"][0]["has_text_layer"] is True
    assert docs["p1"]["content_source"] == "html" and docs["p3"]["duplicate_of"] == docs["p1"]["doc_id"]
    assert docs["p4"]["attachments"][0]["status"] == "not_downloaded"
    assert docs["p1"]["meta"]["notice_seq"] == 2
    passages = [json.loads(l) for l in (tmp_path / "pass.jsonl").read_text(encoding="utf-8").splitlines()]
    assert not any(p["doc_id"] == docs["p3"]["doc_id"] for p in passages)
    assert sum(1 for p in passages if p["field"] == "title" and p["doc_id"] == docs["p1"]["doc_id"]) == 1
    assert any(p["source"] == "pdf" for p in passages)


def test_dup_map_scrubbing_and_atomic_write(tmp_path):
    import pytest

    body = "Danh sách\n1 21520001 Nguyễn Văn An KHMT2021 8.5\n" + "Nội dung " * 50
    posts = [{"url": f"https://ctsv.uit.edu.vn/bai-viet/q{i}", "title": "Kết quả", "date": "2025-03-14",
              "body_text": body, "attachments": [], "related": [], "external_links": []} for i in (1, 2)]
    pj = tmp_path / "posts.jsonl"
    pj.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in posts), encoding="utf-8")
    docs, passages = tmp_path / "docs.jsonl", tmp_path / "pass.jsonl"
    res = build_corpus(pj, tmp_path, tmp_path / "ocr", docs, passages, lambda u: None)
    rows = [json.loads(line) for line in docs.read_text(encoding="utf-8").splitlines()]
    text = docs.read_text(encoding="utf-8") + passages.read_text(encoding="utf-8")
    assert "Nguyễn" not in text and "21520001" not in text and "KHMT2021" in text
    dup_map = json.loads((tmp_path / "dup_map.json").read_text(encoding="utf-8"))
    assert res["duplicates"] == 1 and dup_map == {rows[1]["doc_id"]: rows[0]["doc_id"]}
    # a crash in the middle must leave the previous good corpus untouched and no half-written final file
    before = docs.read_text(encoding="utf-8")
    pj.write_text(json.dumps(posts[0], ensure_ascii=False) + "\n{not json", encoding="utf-8")
    with pytest.raises(ValueError):
        build_corpus(pj, tmp_path, tmp_path / "ocr", docs, passages, lambda u: None)
    assert docs.read_text(encoding="utf-8") == before


def test_attachment_text_docx_xlsx_image_and_unsupported(tmp_path):
    import docx
    import openpyxl
    from PIL import Image, ImageDraw

    from lumen.ocr.attachments import attachment_text

    d = docx.Document()
    d.add_paragraph("Hạn nộp hồ sơ học bổng")
    t = d.add_table(rows=1, cols=2)
    t.rows[0].cells[0].text, t.rows[0].cells[1].text = "Mức", "5 triệu"
    d.save(tmp_path / "a.docx")
    r = attachment_text(tmp_path / "a.docx", "docx", "tesseract", tmp_path)
    assert r["status"] == "ok" and "Hạn nộp" in r["text"] and "Mức | 5 triệu" in r["text"]
    wb = openpyxl.Workbook()
    wb.active.append(["STT", "Nội dung"])
    wb.active.append([1, "Khen thưởng"])
    wb.save(tmp_path / "b.xlsx")
    assert "1 | Khen thưởng" in attachment_text(tmp_path / "b.xlsx", "xlsx", "tesseract", tmp_path)["text"]
    assert attachment_text(tmp_path / "b.xlsx", "xlsx", "tesseract", tmp_path)["status"] == "ok"
    assert attachment_text(tmp_path / "c.doc", "doc", "tesseract", tmp_path)["status"] == "unsupported"
    assert attachment_text(None, "png", "tesseract", tmp_path)["status"] == "not_downloaded"
    # image: read-only engine name and nothing cached -> "missing", never invents text
    Image.new("RGB", (50, 50), "white").save(tmp_path / "i.png")
    assert attachment_text(tmp_path / "i.png", "png", "tesseract", tmp_path)["status"] == "missing"
