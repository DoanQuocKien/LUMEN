# Báo cáo, mục 3 "Dữ liệu" (bản nháp, W4-3)

> Nháp để nhóm sửa. Mọi số lấy từ `docs/data_stats.md` (corpus dựng lại ngày 06/12/2026) và từ các lần kiểm tay thật. Chỗ có thể đổi khi có số mới được đánh dấu **[CẬP NHẬT]**.

## 3.1 Thu thập dữ liệu

Nguồn chính là `ctsv.uit.edu.vn` (Phòng Công tác Sinh viên); nguồn thứ hai là `daa.uit.edu.vn` (Phòng Đào tạo Đại học), thêm vào vì khoảng một phần ba câu hỏi thật của sinh viên thuộc về học vụ mà ctsv không có. Chúng tôi chỉ truy cập trong phạm vi `robots.txt` cho phép: đặt khoảng cách tối thiểu 10 giây giữa hai yêu cầu theo `Crawl-delay: 10`, một luồng duy nhất, không vào `/search/` và các đường dẫn bị cấm. Bộ thu thập từ chối URL mà `robots.txt` cấm. Diễn đàn `forum.uit.edu.vn` không được lập chỉ mục.

Phạm vi corpus (đề xuất, **[CẬP NHẬT]** khi nhóm chốt trong `decisions.md`): các bài có ngày từ 22/11/2024 cùng các mục tham chiếu (quy định, thủ tục, biểu mẫu, hướng dẫn) của mọi năm. Cửa sổ hẹp giữ thời gian OCR ở mức chấp nhận được.

## 3.2 Thống kê corpus

| Chỉ số | Giá trị |
|---|---|
| Bài liệt kê / tải thành công (HTTP 200) | ctsv 2.502 / 622; daa 1.234 / 235 (phần còn lại ngoài cửa sổ hoặc lỗi) |
| Bài trong corpus | **857** (27 bản trùng không được lập chỉ mục, còn 830 bài chính): ctsv 622, daa 235 |
| Bài có tệp PDF đính kèm | **46,4%** (398 bài; 568 liên kết PDF, 557 tải được) |
| PDF là bản scan (cần OCR) | **80,4%** số PDF tải được |
| Nguồn nội dung | chỉ HTML 428, HTML + tệp đính kèm 429 |
| Trang OCR (PDF) / ảnh | 2.429 trang, 0 trang lỗi / 48 tệp ảnh |
| Độ tin cậy OCR trung bình (PDF scan) | 81,8 |
| Thời gian OCR | **0,87 giờ** thời gian thực (2 tiến trình song song); tổng thời gian từng trang 1,82 giờ (khoảng 2,7 giây/trang) |
| Đoạn văn (passage) được lập chỉ mục | 14.154 |

## 3.3 Quy trình OCR và chọn engine

Mỗi PDF được phân loại bằng bộ dò: có lớp chữ (`text`), chỉ ảnh (`ocr`) hoặc hỗn hợp (`mixed`); chỉ trang không có chữ mới chạy OCR. Ảnh (png/jpg) cũng được OCR; docx và xlsx được trích bằng `python-docx` và `openpyxl`.

Chúng tôi so ba engine trên 15 trang đầu của PDF scan (300 dpi). **Chỉ 3 trang có bản tham chiếu gõ tay**, nên CER/WER chỉ mang tính chỉ báo, không đủ để kết luận chắc chắn; bản tham chiếu cũng chưa được người khác kiểm lại.

| Engine | giây/trang | CER | WER |
|---|---|---|---|
| Tesseract `vie` (tessdata_fast) | 1,87 | **0,104** | **0,166** |
| VietOCR (khung dòng của Tesseract) | 36,3 | 0,209 | 0,265 |
| PaddleOCR (vi) | 97,0 | 0,214 | 0,621 |

Tesseract được chọn (CER thấp nhất, nhanh hơn 19 đến 52 lần); chỉ Tesseract chạy trọn corpus, hai engine còn lại chỉ đo trên 3 trang. **[CẬP NHẬT]** nếu bổ sung thêm trang tham chiếu.

## 3.4 Trích metadata và độ chính xác đã đo

Từ tiêu đề, thân bài và văn bản PDF, bộ trích bằng quy tắc (regex) lấy: loại văn bản, số văn bản, ngày văn bản (kèm nguồn: văn bản, tên tệp hoặc ngày đăng), năm học, học kỳ, số thứ tự thông báo và số đợt. Số liệu phủ trên 857 bài: loại văn bản 663, số văn bản 329, năm học 294, học kỳ 252, ngày văn bản 792 (tên tệp 306, ngày đăng 457, văn bản 29). **[CẬP NHẬT]** nếu dựng lại corpus.

Độ chính xác đo bằng cách kiểm tay từng mẫu (một bài đúng khi mọi trường đã điền đều khớp với tiêu đề, thân bài và PDF):

| Mẫu | Trạng thái mã | Đúng |
|---|---|---|
| v2 | trước khi sửa | 32/50 = 64% |
| v3 | sau vòng sửa 1 | 27/50 = 54% |
| v4 (mẫu dễ, 28/50 là `post_date`) | sau vòng sửa 2 | 48/50 = 96% |
| v5 (mẫu khó, 30 bài) | trước vòng sửa 3 | 26/30 = 86,7% |
| v6 (mẫu khó, 30 bài, mẫu mới) | sau vòng sửa 3 | 26/30 = 86,7% (thước chặt); 29/30 nếu chỉ tính giá trị đã điền mà sai |

**Giới hạn khi đọc các số này.** Tiêu chí ≥ 90% trên 50 bài chỉ đạt ở v4, vốn là mẫu dễ. v5 và v6 khó hơn (bản scan quyết định và kế hoạch có tệp đính kèm) và chỉ có 30 bài, nên sai số khoảng ±10 điểm; không so trực tiếp với v4 được. Sau khi sửa lỗi của v5, chúng tôi đo lại trên mẫu mới v6 nhưng không cải thiện số đo, và vì không còn vòng sửa thứ tư nên các lỗi của v6 được ghi là giới hạn đã biết. Cả hai mẫu v5, v6 đều do cùng một người chấm (Claude), chưa có người trong nhóm kiểm lại. **[CẬP NHẬT]** nếu thành viên nhóm kiểm tay lại.

Giới hạn đã biết: số của kế hoạch (KH) ghép từ tiền tố tên tệp khi PDF mất số có thể sai; `doc_number` có thể trống khi OCR mất số; bài đính kèm quy định cũ có thể mang số của quy định đó; `batch_seq` có thể sai khi thông báo nêu nhiều đợt (chi tiết trong `docs/data_stats.md`).

## 3.5 Quyền riêng tư

Danh sách của sinh viên (kết quả, trợ cấp, bảng điểm) xuất hiện trong tệp đính kèm. Trước khi lập chỉ mục, mã số sinh viên (MSSV) bị che và tên trong các dòng danh sách bị xóa (`scrub_student_rows`), kể cả với văn bản trích từ xlsx. Trước khi che, 31 bài còn mã giống MSSV; trên corpus hiện tại là **0**. Bộ nháp này, nhật ký và PR không chứa họ tên hay MSSV của sinh viên.

## 3.6 Những khoảng trống đã biết

- 8 PDF chưa được tải về: 6 tệp thuộc `ctsv.uel.edu.vn` (trường khác, ngoài phạm vi) và 2 tệp trên `daa.uit.edu.vn` chưa thu thập (cần điền email vào `user_agent` trước khi tải lại).
- 31 tệp `.doc` nhị phân (28 đã tải, 3 chưa tải) chưa có văn bản vì máy dựng chưa có bộ chuyển đổi.
- 13 ảnh bị loại do OCR độ tin cậy thấp (poster, ảnh chụp); nếu cần chữ trong đó phải dùng mô hình thị giác.
- Ngày văn bản chỉ là xấp xỉ (ngày đăng) ở 457 bài; 65 bài không có ngày.
- Chưa có bộ nhãn (qrels) nên chưa đo được ảnh hưởng của metadata lên kết quả truy hồi. **[CẬP NHẬT]** khi có qrels_dev.
