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


# ---- regression tests from the 50-doc hand check v2 (W2-A2 fix); texts shortened, no personal data ----
def test_doc_number_skips_cited_documents():
    head = "ĐẠI HỌC QUỐC GIA TP.HCM\nSố: 851/QĐ-ĐHCNTT TP. Hồ Chí Minh, ngày 14 tháng 8 năm 2024\nQUYẾT ĐỊNH\n"
    cited = "Căn cứ Quyết định số 134/2006/QĐ-TTg ngày 08/6/2006 của Thủ tướng Chính phủ;\n"
    assert extract_meta("Quy định về liêm chính", pdf_text=head + cited)["doc_number"] == "851/QĐ-ĐHCNTT"
    # only citations in the text: no number rather than a wrong one
    assert extract_meta("Quy định đào tạo", pdf_text=cited)["doc_number"] is None
    assert extract_meta("Thông báo lễ khai giảng", body="Thực hiện Kế hoạch số 859/KH-ĐHCNTT ngày 1/8/2025")["doc_number"] is None
    assert extract_meta("Thông báo hoạt động", pdf_text="theo Nghị định số 238/2025/NĐ-CP ngày 3/9/2025")["doc_number"] is None
    assert extract_meta("Hướng dẫn học bổng", pdf_text="Quy định ban hành kèm theo Quyết định số 804/QĐ-ĐHCNTT")["doc_number"] is None
    # higher-authority numbers are never the document's own, even after "Số:"
    assert extract_meta("Công văn", pdf_text="Số: 134/2006/QĐ-TTg")["doc_number"] is None


def test_doc_number_from_title_even_without_so():
    assert extract_meta("Quyết định 1183/2025 - Quyết định về việc cấp máy tính", pdf_text="Số: 02/NQ-HDTDHCNTT")["doc_number"] == "1183/2025"
    assert extract_meta("Kế hoạch số 859/2025 - Lễ khai giảng")["doc_number"] == "859/2025"
    assert extract_meta("Quyết định số 1196/2025 - Tặng giấy khen", pdf_text="134/2006/QĐ-TTs")["doc_number"] == "1196/2025"


def test_event_series_number_is_not_a_document_number():
    assert extract_meta("WeTalk Số 04/2026 – Chậm một nhịp", body="WeTalk Số 04/2026")["doc_number"] is None
    assert extract_meta("Thông báo", pdf_text="Số: 04/2026")["doc_number"] == "04/2026"  # with a colon it is a header


def test_doc_number_repaired_from_attachment_file_name():
    ocr = "Số : 5 /QĐ-ĐHCNTT Tp. Hồ Chí Minh, ngày 19 tháng 2 năm 2019"
    assert extract_meta("Quyết định", pdf_text=ocr, file_names=["53_qd_dhcntt_19_2_2019.pdf"])["doc_number"] == "53/QĐ-ĐHCNTT"
    # digits unreadable ("24 J") but the header shows a number was printed: take the file name
    assert extract_meta("Quy định", pdf_text="Số: 24 J/QĐ-ĐHCNTT Thành phố", file_names=["547-qd-dhcntt_1-6-23.pdf"])["doc_number"] == "547/QĐ-ĐHCNTT"
    # a clean OCR number that merely differs from the file name is kept; a number is never invented
    assert extract_meta("Quy định", pdf_text="Số: 422/QĐ-ĐHCNTT TP.HCM", file_names=["451-qd-dhcntt_10-04-2025.pdf"])["doc_number"] == "422/QĐ-ĐHCNTT"
    assert extract_meta("Thông báo", pdf_text="không có số", file_names=["22_tb_ctsv_drl.pdf"])["doc_number"] is None


def test_doc_date_only_from_issue_line_and_plausible():
    # event / period dates are not issue dates
    assert extract_meta("Dạy bù", pdf_text="Dạy bù vào ngày 02/01/2026", post_date="2025-12-26")["doc_date"] == "2025-12-26"
    assert extract_meta("Điểm rèn luyện", pdf_text="tính từ ngày 01/08/2024 đến ngày 31/01/2025", post_date="2025-02-20")["date_source"] == "post_date"
    # impossible dates are refused, then the post date takes over
    m = extract_meta("Thông báo", pdf_text="TP.HCM, ngày 1 tháng 1 năm 1945", post_date="2025-10-02")
    assert (m["doc_date"], m["date_source"]) == ("2025-10-02", "post_date")
    m = extract_meta("Quy định", pdf_text="TP.HCM, ngày 4 tháng 10 năm 2022", post_date="2026-04-14")  # years before the post
    assert m["doc_date"] is None or m["date_source"] == "post_date"
    m = extract_meta("Thông báo", pdf_text="TP.HCM, ngày 4 tháng 10 năm 2026", post_date="2026-03-01")  # after the post
    assert m["date_source"] != "text"
    # noisy day/month: never glued together, year agrees -> post date
    m = extract_meta("Kế hoạch", pdf_text="TP.HCM, ngày 9( tháng 9 năm 2024", post_date="2024-12-30")
    assert (m["doc_date"], m["date_source"]) == ("2024-12-30", "post_date")
    assert extract_meta("Quy định", pdf_text="TP.HCM, ngày ÔÍ tháng Õ năm 2023")["doc_date"] is None
    # a good place line still wins
    assert extract_meta("QĐ", pdf_text="Số: 851/QĐ-ĐHCNTT TP. Hồ Chí Minh, ngày 14 tháng 8 năm 2024", post_date="2024-08-20")["doc_date"] == "2024-08-14"


def test_academic_year_needs_context():
    assert extract_meta("Cử nhân ngành Kỹ thuật Máy tính", body="chuẩn ABET 2021-2022 áp dụng")["academic_year"] is None
    assert extract_meta("Học bổng", body="Học kỳ 1 năm học 2025-2026 sinh viên nộp")["academic_year"] == "2025-2026"
    assert extract_meta("Học bổng", body="HK2 2024-2025 nộp hồ sơ")["academic_year"] == "2024-2025"
    assert extract_meta("Thông báo năm học 2025-2026")["academic_year"] == "2025-2026"


def test_batch_seq_not_contest_edition():
    assert extract_meta("Tặng giấy khen thành tích Hội thi Olympic lần thứ 2")["batch_seq"] is None
    assert extract_meta("Xét học bổng đợt 3")["batch_seq"] == 3
    assert extract_meta("Nộp hồ sơ xét tốt nghiệp lần 2")["batch_seq"] == 2
    assert extract_meta("Đại hội đại biểu lần thứ 5")["batch_seq"] is None


def test_correct_v2_cases_unchanged():
    m = extract_meta("Quyết định số 1410/2024 - Cấp hỗ trợ chi phí", pdf_text="Số: 1410/QĐ-ĐHCNTT TP.HCM, ngày 20 tháng 11 năm 2024", post_date="2024-11-22")
    assert (m["doc_number"], m["doc_date"], m["date_source"], m["doc_type"]) == ("1410/2024", "2024-11-20", "text", "quyet_dinh")
    m = extract_meta("Thông báo số 2 về học bổng HK1 năm học 2024-2025", post_date="2024-10-01")
    assert (m["notice_seq"], m["semester"], m["academic_year"], m["doc_date"], m["date_source"]) == (2, "HK1", "2024-2025", "2024-10-01", "post_date")
    assert extract_meta("Xét học bổng đợt 2 HK2")["batch_seq"] == 2
    assert extract_meta("Công văn", body="Số: 2523/ĐHQG-ĐN ngày 6/11/2025")["doc_number"] is None
    assert extract_meta("Thông báo", body="Số 45/2024/TB-CTSV")["doc_number"] == "45/2024/TB-CTSV"
    assert extract_meta("Học phí học kỳ 2 năm học 2023 - 2024")["academic_year"] == "2023-2024"
    assert extract_meta("Thông báo số 3 về việc")["notice_seq"] == 3
    m = extract_meta("Kế hoạch tuần lễ", body="Số: 77/KH-ĐHCNTT\nTP.HCM, ngày 5 tháng 3 năm 2026", post_date="2026-03-06")
    assert (m["doc_number"], m["doc_date"], m["date_source"]) == ("77/KH-ĐHCNTT", "2026-03-05", "text")
    m = extract_meta("Thông báo", pdf_text="Số: 12/TB-ĐHCNTT\nTP.HCM, ngày 3 tháng 4 năm 2025", post_date="2025-04-03")
    assert m["doc_number"] == "12/TB-ĐHCNTT" and m["doc_year"] is None


def test_round2_cases():
    # a cited document number containing "tp" letters must not look like a place line (Công văn 295/TTPTCNTT ngày 22/5/2025)
    pdf = "Căn cứ Công văn số 295/TTPTCNTT ngày 22 tháng 5 năm 2025 của Trung tâm\nTp. Hô Chí Min, ngày j tháng (2` năm 2025"
    m = extract_meta("Quyết định số 608/2025 - Tặng giấy khen", pdf_text=pdf, post_date="2025-06-10")
    assert (m["doc_date"], m["date_source"], m["doc_number"]) == ("2025-06-10", "post_date", "608/2025")
    # a post that attaches a regulation issued years earlier is dated by the post, and takes no number from the attachment
    old = "Số: ⁄2# QĐ-ĐHCNTT Tp. Hồ Chí Minh, ngày 04 tháng 10 năm 2022 QUYẾT ĐỊNH"
    m = extract_meta("Cập nhật kết quả xét miễn anh văn", pdf_text=old, post_date="2025-02-17", file_names=["828_qd-dhcntt_04-10-2022_x.pdf"])
    assert (m["doc_date"], m["date_source"]) == ("2025-02-17", "post_date")
    # a bundle of several numbered decisions has no single number; "05" and "5" are the same number (no file repair)
    pdf = "Số: 141/QĐ-ĐHCNTT TP.HCM"
    assert extract_meta("Hướng dẫn", pdf_text=pdf, file_names=["141-qd-dhcntt_a.pdf", "108-qd-dhcntt_b.pdf"], ocr_used=True)["doc_number"] is None
    assert extract_meta("Thông báo", pdf_text="Số: 05/TB-CTSV Tp.HCM", file_names=["5_tb_ctsv.pdf"])["doc_number"] == "05/TB-CTSV"


def test_round3_file_name_evidence():
    # v3 #26/#47: OCR could not read the day/month; the number and date typed in the file name are the issue date
    ocr = "Số: 4ÍWf/QĐÐ-ĐHCNTT Tp.Hồ Chí Minh, ngày sÈÖ tháng ` năm 2024 QUYÉT ĐỊNH"
    f = ["1097_qd_dhcntt23_09_2024_scan.pdf"]
    m = extract_meta("Quyết định số 1097/2024 - Cấp học bổng", pdf_text=ocr, post_date="2024-11-19", file_names=f, ocr_used=True)
    assert (m["doc_number"], m["doc_date"], m["date_source"]) == ("1097/2024", "2024-09-23", "file_name")
    m = extract_meta("Thông báo", pdf_text="Số: 42^/TB-ĐHCNTT-CTSV Tp.Hồ Chí Minh, ngày Ù tháng + năm 2014",
                     post_date="2017-03-31", file_names=["12_tb_dhcntt_ctsv_07_4_2014.pdf"], ocr_used=True)
    assert (m["doc_number"], m["doc_date"], m["date_source"]) == ("12/TB-ĐHCNTT", "2014-04-07", "file_name")
    # year garbled in the text and no file date: no invention
    assert extract_meta("Thông báo", pdf_text="TP.HCM, ngày Ù tháng + năm 2014", post_date="2017-03-31")["doc_date"] is None
    # an old regulation of another kind attached to a newer notice does not date the notice
    m = extract_meta("Thông báo kết quả xét miễn", pdf_text="QUYẾT ĐỊNH", post_date="2025-02-17", file_names=["828_qd-dhcntt_04-10-2022_quy_dinh.pdf"])
    assert (m["doc_date"], m["date_source"]) == ("2025-02-17", "post_date")
    # scanned header "4042" vs file name 1012: the file name wins for scans, a clean text layer is kept
    p = "Số: 4042/QĐ-ĐHCNTT TP. Hô Chí Minh, ngày ,9Ƒ tháng 8 năm 2025"
    f = ["1012-qd-dhcntt-27-8-2025.pdf"]
    assert extract_meta("Quy định", pdf_text=p, file_names=f, ocr_used=True)["doc_number"] == "1012/QĐ-ĐHCNTT"
    assert extract_meta("Quy định", pdf_text="Số: 422/QĐ-ĐHCNTT TP.HCM", file_names=["451-qd-dhcntt_10-04-2025.pdf"])["doc_number"] == "422/QĐ-ĐHCNTT"
    # dropped digit: "Số: 2 /TB-CTSV" with file 54_tb_ctsv
    assert extract_meta("Thông báo", pdf_text="Số: 2 /TB-CTSV Tp.HCM", file_names=["54_tb_ctsv_11_05_2026.pdf"])["doc_number"] == "54/TB-CTSV"


def test_bundles_and_forms_have_no_own_number():
    pdf = "\f".join(f"Số: {n}/QĐ-ĐHCNTT TP.HCM" for n in (141, 108, 547))
    assert extract_meta("Hướng dẫn quy định", pdf_text=pdf)["doc_number"] is None
    pdf = "Số: 141/QĐ-ĐHCNTT TP.HCM\fSố: 108/QĐ-ĐHCNTT TP.HCM"
    assert extract_meta("Hướng dẫn quy định", pdf_text=pdf)["doc_number"] is None
    assert extract_meta("Biểu mẫu, mẫu đơn vay vốn", body="Mẫu 01. Số 01/TD")["doc_number"] is None


def test_internal_number_with_tt_in_suffix_is_kept():
    assert extract_meta("Thông báo khảo sát", pdf_text="PHÒNG TT – PC - ĐBCL\nSố: 10/TB-TT-PC-ĐBCL\nTP. Hồ Chí Minh")["doc_number"] == "10/TB-TT-PC-ĐBCL"
    assert extract_meta("Thông tư", pdf_text="Số: 10/2016/TT-BGDĐT Hà Nội")["doc_number"] is None


def test_v4_regressions():
    # list marker "thông báo 3." in a body is not "thông báo số 3"
    assert extract_meta("Cách vay vốn", body="năm học 2025-2026 chưa có thông báo 3. Chương trình vay")["notice_seq"] is None
    assert extract_meta("Thông báo số 3 học bổng")["notice_seq"] == 3
    assert extract_meta("Học bổng", body="Thông báo số 2 về việc")["notice_seq"] == 2
    # file name without a type word ("441_dhcntt_ctsv25_04_2025_scan.pdf"): type read from the garbled header
    pdf = "Số:/J.‡ KH-ĐHCNTT Tp. Hồ Chí Minh, ngàw¿§ tháng } năm 2025"
    m = extract_meta("Kế hoạch tổ chức Lễ tốt nghiệp đợt 1 năm 2025", pdf_text=pdf, post_date="2025-04-25",
                     file_names=["441_dhcntt_ctsv25_04_2025_scan.pdf"], ocr_used=True)
    assert (m["doc_number"], m["doc_date"], m["date_source"]) == ("441/KH-ĐHCNTT", "2025-04-25", "file_name")


def test_v5_regressions():
    # (a) typo "sô" in a title still gives the number
    assert extract_meta("Quyết định sô 936/2025 - Thành lập Ban tổ chức Lễ khai giảng năm học 2025-2026")["doc_number"] == "936/2025"
    assert extract_meta("Quyết định so 12/2025 - Học bổng")["doc_number"] == "12/2025"
    # (b) a readable KH header number beats the file-name prefix; an unreadable one is still repaired from it (v4 #41)
    f = ["1276_kh_dhcntt30_10_2025_scan.pdf"]
    m = extract_meta("Kế hoạch tổ chức Lễ tốt nghiệp đợt 2 năm 2025", pdf_text="Số: 479 /KH-ĐHCNTT Tp. Hồ Chí Minh, ngày 20 tháng 10 năm 2025",
                     post_date="2025-10-31", file_names=f, ocr_used=True)
    assert m["doc_number"] == "479/KH-ĐHCNTT"
    # a decision keeps the file-name repair
    m = extract_meta("Quyết định cấp học bổng", pdf_text="Số: 4J2/QĐ-ĐHCNTT Tp. Hồ Chí Minh, ngày 12 tháng 11 năm 2025",
                     post_date="2025-11-20", file_names=["1422_qd_dhcntt12_11_2025_scan.pdf"], ocr_used=True)
    assert m["doc_number"] == "1422/QĐ-ĐHCNTT"
    # (c) year/semester of a cited document ("Căn cứ ... từ học kỳ 1 năm học 2023-2024") is not this document's
    pdf = ("QUYẾT ĐỊNH Về việc trao học bổng UIT Global tháng 2, 3 năm 2025 Căn cứ Thông báo số 93/TB-ĐHCNTT về việc triển /© leo.\nkhai "
           "học bổng UIT Global từ học kỳ 1 năm học 2023-2024; Căn cứ Biên bản số 11/BB-HĐ")
    m = extract_meta("Quyết định số 507/2025 - Trao học bổng UIT Global tháng 02, 03 năm 2025", pdf_text=pdf, post_date="2025-06-10")
    assert m["academic_year"] is None and m["semester"] is None and m["semesters"] == []
    # an academic year that ended over a year before the post, found only in the text, is dropped; in the title it stays
    assert extract_meta("Thông báo", body="Kết quả năm học 2022-2023", post_date="2025-06-10")["academic_year"] is None
    assert extract_meta("Thông báo năm học 2022-2023", post_date="2025-06-10")["academic_year"] == "2022-2023"
    # the document's own year in its text is still read (Điều 1 of a decision)
    m = extract_meta("Quyết định cấp học bổng", pdf_text="Điều 1. Xét và cấp học bổng học kỳ 2 năm học 2024-2025 cho học viên", post_date="2025-04-25")
    assert (m["academic_year"], m["semester"]) == ("2024-2025", "HK2")
    # (d) OCR "HKI"/"HK I"/"học kỳ I" is HK1; "học kỳ 1 của năm nhất" is no semester
    assert extract_meta("Thông báo HKI năm học 2025-2026")["semester"] == "HK1"
    assert extract_meta("Thông báo HK I năm học 2025-2026")["semester"] == "HK1"
    assert extract_meta("Thông báo học kỳ I năm học 2025-2026")["semester"] == "HK1"
    pdf = "Quyết định có hiệu lực từ năm học 2026-2027. Đối với học kỳ 1 của năm nhất, học bổng được cấp ngay sau khi nhập học."
    m = extract_meta("Quy định xét cấp học bổng sinh viên Đông Nam Á", pdf_text=pdf, post_date="2026-04-17")
    assert (m["academic_year"], m["semester"], m["semesters"]) == ("2026-2027", None, [])
    # a text that spans HK1 and HK2 (Olympic notice): both listed, no single semester
    pdf = ("Quyền lợi môn Toán đang theo học ở HKI năm học 2025-2026 ... đang theo học ở HK2 năm học 2025-2026. "
           "Kế hoạch chọn đội tuyển năm học 2025-2026")
    m = extract_meta("Thông báo Kỳ thi Olympic Toán học sinh viên năm học 2025-2026", pdf_text=pdf, post_date="2025-09-29")
    assert m["semesters"] == ["HK1", "HK2"] and m["semester"] is None and m["academic_year"] == "2025-2026"


def test_citing_sentence_stops_at_operative_part():
    # no ';' between the last "Căn cứ" and "QUYẾT ĐỊNH: Điều 1": the year/semester of Điều 1 is the document's own
    pdf = ("Căn cứ Quyết định số 18/QĐ-ĐHCNTT của Hiệu trưởng; Căn cứ Thông báo số 9/TB-ĐHCNTT về việc xét học bổng "
           "Theo đề nghị của Trưởng phòng Công tác Sinh viên. QUYẾT ĐỊNH: Điều 1. Cấp học bổng học kỳ 2 năm học 2024-2025 cho học viên")
    m = extract_meta("Quyết định 502/2025 - Cấp học bổng khuyến khích", pdf_text=pdf, post_date="2025-04-25")
    assert (m["academic_year"], m["semester"]) == ("2024-2025", "HK2")
