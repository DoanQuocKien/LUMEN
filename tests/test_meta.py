from lumen.meta.extract import extract_meta, series_key
from lumen.text.dates import parse_date
from lumen.text.pii import has_mssv, mask_mssv


def test_extract_meta_notice_and_year():
    m = extract_meta("Thông báo số 2 về học bổng khuyến khích học tập HK1 năm học 2024-2025")
    assert (m["doc_type"], m["notice_seq"], m["academic_year"], m["semester"]) == ("thong_bao", 2, "2024-2025", "HK1")


def test_extract_meta_decision_number_not_notice_seq():
    m = extract_meta("Quyết định khen thưởng", "ĐẠI HỌC CNTT\nSố: 123/QĐ-ĐHCNTT\nTP.HCM, ngày 5 tháng 11 năm 2025")
    assert m["doc_type"] == "quyet_dinh" and m["doc_number"] == "123/QĐ-ĐHCNTT" and m["notice_seq"] is None
    assert m["doc_date"] == "2025-11-05"
    m2 = extract_meta("Thông báo", "Số 45/2024/TB-CTSV")
    assert m2["doc_number"] == "45/2024/TB-CTSV" and m2["doc_year"] == 2024 and m2["notice_seq"] is None


def test_extract_meta_semester_forms_and_no_diacritics():
    assert extract_meta("Học phí học kỳ 2")["semester"] == "HK2"
    assert extract_meta("hoc phi hoc ky II nam hoc 2023 - 2024")["academic_year"] == "2023-2024"
    assert extract_meta("Lịch thi HK1/HK2")["semesters"] == ["HK1", "HK2"]
    assert extract_meta("Điểm rèn luyện năm 2020-2024")["academic_year"] is None  # not consecutive years


def test_series_key_ignores_numbers_and_years():
    a = series_key("Thông báo số 1 về học bổng HK1 năm học 2023-2024", "thong_bao")
    b = series_key("Thông báo số 2 về học bổng HK2 năm học 2024-2025", "thong_bao")
    c = series_key("Thông báo về học phí", "thong_bao")
    assert a == b != c


def test_dates_and_pii():
    assert parse_date("hạn 05/11/2025") == "2025-11-05" and parse_date("31/02/2025") is None
    assert has_mssv("SV Nguyen A 21520001") and not has_mssv("so 2152000123")
    assert mask_mssv("21520001 va 21520002") == "******** va ********"


def test_issue_date_prefers_place_line_over_cited_regulations():
    from lumen.meta.extract import issue_date

    text = "Căn cứ Quyết định số 12/QĐ ngày 01/02/2020 của ĐHQG;\nTP. Hồ Chí Minh, ngày 25 tháng 10 năm 2025\n"
    assert issue_date(text) == "2025-10-25"
    assert issue_date("Căn cứ ngày 01/02/2020\nHạn nộp 05/06/2025") == "2025-06-05"  # cited line skipped
    assert issue_date("Thành phố Hồ Chí Minh, ngày 7/3/2026") == "2026-03-07"
    assert issue_date("") is None


def test_batch_seq_is_not_notice_seq():
    m = extract_meta("Thông báo gia hạn học phí Học kỳ 2 - Đợt 2")
    assert m["notice_seq"] is None and m["batch_seq"] == 2
    m = extract_meta("Thông báo số 3 về học bổng")
    assert m["notice_seq"] == 3 and m["batch_seq"] is None


def test_mssv_ignores_amounts_and_phones():
    from lumen.text.pii import scrub_student_rows

    assert mask_mssv("21520001, 19521234") == "********, ********"
    for ok in ("10000000", "50000000", "20500000", "0912345678", "1.000.000", "123456789"):
        assert mask_mssv(ok) == ok and not has_mssv(ok)


def test_scrub_student_rows_removes_names_but_keeps_other_lines():
    from lumen.text.pii import scrub_student_rows

    out = scrub_student_rows("1 21520001 Nguyễn Văn An KHMT2021 8.5\n2 TRẦN THỊ BÌNH 22520002 9.0\n"
                             "Hạn nộp trước 05/06/2025 tại Phòng Công tác Sinh viên")
    assert "Nguyễn" not in out and "TRẦN" not in out and "21520001" not in out and "22520002" not in out
    assert "KHMT2021" in out and "8.5" in out
    assert out.splitlines()[-1] == "Hạn nộp trước 05/06/2025 tại Phòng Công tác Sinh viên"


def test_issue_date_skips_inline_citations_and_web_body_deadlines():
    from lumen.meta.extract import issue_date

    assert issue_date("Công văn số 2523/ĐHQG-ĐN ngày 06/11/2025 của Đại học\nTP.HCM, ngày 2 tháng 1 năm 2026") == "2026-01-02"
    assert issue_date("Công văn số 2523/ĐHQG ngày 06/11/2025 của Đại học Quốc gia") is None
    m = extract_meta("Kết quả gia hạn", body="hạn cuối cùng là ngày 25/10/2025")  # a deadline, not the issue date
    assert m["doc_date"] is None


def test_doc_date_fallback_to_post_date_with_source():
    # OCR garbled day/month but the year is readable and agrees with the post date -> post date, labelled
    garbled = "TP.Hồ Chí Minh, ngày 3u tháng ` năm 2025\nQUYẾT ĐỊNH về việc"
    m = extract_meta("Quyết định", pdf_text=garbled, post_date="2025-10-28")
    assert (m["doc_date"], m["date_source"]) == ("2025-10-28", "post_date")
    # the document's own year contradicts the post date -> do not invent one
    m = extract_meta("Quyết định", pdf_text=garbled, post_date="2019-03-20")
    assert (m["doc_date"], m["date_source"]) == (None, None)
    # a readable date in the text always wins
    m = extract_meta("Quyết định", pdf_text="TP.HCM, ngày 5 tháng 11 năm 2025", post_date="2025-12-01")
    assert (m["doc_date"], m["date_source"]) == ("2025-11-05", "text")
    # no post date, no text date: stays empty
    assert extract_meta("Thông báo")["date_source"] is None
