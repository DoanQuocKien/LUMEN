# Đối chiếu D040 và D048 trước khi phân xử

Bản kiểm tra ngày 19/12/2026 dùng 857 bài W2, SHA-256 `2c22fdd0138e946c156bc4dc7bcd1acf981d64ab9e2f86faf0d04e8839b50f4b`. Hai câu thuộc tập dev. Giữ riêng bộ gốc để đối chiếu. Không gửi bản này kèm phiếu chấm độc lập.

## Bản sửa local · [Hai dòng dev mới](w2_dev_revisions.tsv)

- **D040_v2 · T** — Theo lịch thi HK1 2025–2026 của lớp liên thông khóa 2025, môn Đại số tuyến tính MA003.Q11.LT thi ca mấy?
- **D048_v3 · X** — Ở Thư viện Trung tâm ĐHQG-HCM, mỗi lần em được đặt phòng học nhóm tối đa mấy tiếng?

D040_v2 hỏi ca thi của đúng khóa và học kỳ, có đáp án **ca 5** trong HTML. D048_v3 hỏi giới hạn thời lượng đặt phòng. Không tìm thấy quy định này trong phần văn bản W2 đã tra cứu. Đối chiếu 15 lượt tệp đính kèm của 4 bài trong pool bằng OCR (12 PDF riêng, 146 trang) cũng không cho thấy đáp án. Kết luận X chỉ áp dụng trong phạm vi dữ liệu đã kiểm tra.

Đã chấm riêng 17 cặp cho D040_v2 và 26 cặp cho D048_v3. Cả 26 cặp của câu X có điểm 0. Bộ dev 50 câu giữ 1.092 cặp của 48 câu khác, tổng cộng 1.135 cặp. Bảo đã chốt cả 43 điểm do AI hỗ trợ cho vòng một ngày 20/12/2026, giữ nguyên toàn bộ điểm. Không đưa đáp án hoặc gợi ý này vào phiếu độc lập.

## Lý do thay hai câu gốc

### D040 · Lịch thi Đại số tuyến tính

Câu gốc hỏi buổi thi của lớp liên thông nhưng thiếu khóa. Hai bảng HTML đều cho đáp án trực tiếp, ngay cả khi bỏ hết tệp đính kèm.

| Khóa tuyển | Mã lớp | Ngày thi | Nội dung cột ca thi |
|---|---|---|---|
| [2024](https://daa.uit.edu.vn/lich-thi-cuoi-ky-hoc-phan-2-hoc-ky-1-nam-hoc-2024-2025-lop-lien-thong-chinh-quy-khoa-2024) | MA003.P11.LT | 08/03/2025 | Tối |
| [2025](https://daa.uit.edu.vn/lich-thi-cuoi-ky-hoc-phan-2-hoc-ky-1-nam-hoc-2025-2026-lop-lien-thong-chinh-quy-khoa-2025) | MA003.Q11.LT | 06/03/2026 | 5 |

Không quy đổi ca 5 thành một buổi khi chưa có bảng giờ. [Thời khóa biểu học phần 2](https://daa.uit.edu.vn/thong-bao-ve-thoi-khoa-bieu-hoc-phan-2-hk1-nam-hoc-2025-2026-cua-lop-lien-thong-chinh-quy-khoa-2025) có mã lớp nhưng là lịch học. Không dùng D040 làm ví dụ chứng minh hiệu quả đọc PDF.

### D048 · Hoãn thi cầu lông do chấn thương

Ghi chú cũ tìm theo môn múa. Đã tìm lại theo cụm từ trọn vẹn trong từng trường tiêu đề, HTML đã trích, tên tệp giải mã từ URL và văn bản đính kèm. Chuẩn hóa chữ thường, bỏ dấu, đổi đ thành d, thay chuỗi ngoài a–z và 0–9 bằng dấu cách. Mỗi bài chỉ tính một lần cho mỗi cụm, kể cả khi nhiều tệp khớp.

| Phép kiểm tra | Số bài | Nhận xét |
|---|---:|---|
| cầu lông | 6 | Bốn bài hoạt động thể thao, một mẫu đăng ký và một kế hoạch GDQP&AN nhắc dụng cụ |
| hoãn thi | 8 | Hai sổ tay, hai bài chứa Quyết định 790, ba lịch đăng ký thi lại và một trang quy trình |
| badminton, chấn thương, hoãn kiểm tra, vắng thi, thi bù, bảo lưu điểm thi, thi cầu lông | 0 mỗi cụm | Không thấy hướng dẫn riêng theo các cụm này |
| Cùng một bài có cả “cầu lông” và “hoãn thi” | 0 | Không suy ra rằng không có quy định chung |

[Điều 22 của Quyết định 790](https://daa.uit.edu.vn/sites/daa/files/202309/790-qd-dhcntt_28-9-22_quy_che_dao_tao.pdf) nêu thủ tục xin điểm I. Theo văn bản này, đơn nêu lý do và minh chứng gửi giảng viên và Phòng Đào tạo Đại học trước khi kết thúc học kỳ. Trường hợp đột xuất có lý do chính đáng được xem xét nếu nộp trong vòng ba ngày kể từ ngày thi kết thúc học phần. Thi giữa kỳ có cơ chế riêng ở khoản 4. Đây là bằng chứng về quy trình chung, không đủ để khẳng định trường hợp cụ thể được chấp thuận.

Đối chiếu [bài quy chế](https://daa.uit.edu.vn/01-quyet-dinh-ve-viec-ban-hanh-quy-che-dao-tao-theo-hoc-che-tin-chi) và [bài nhận đơn](https://daa.uit.edu.vn/thong-bao-nhan-don-nhap-hoc-lai-bao-luu-chuyen-nganh-song-nganh-thoi-hoc-hk-1-2026-2027) để nhận ra cùng văn bản. [Trang quy trình](https://daa.uit.edu.vn/mot-so-quy-trinh-danh-cho-sinh-vien) có mục hoãn thi. [Lịch thi đấu](https://ctsv.uit.edu.vn/bai-viet/uit-sport-2025-mon-cau-long-chinh-thuc-cong-bo-lich-thi-dau) và [đăng ký hội thao](https://ctsv.uit.edu.vn/bai-viet/hoi-thao-sinh-vien-dhqg-hcm-nam-2026-mo-dang-ky-tham-gia-mon-bong-ro-va-cau-long-dot-3) không trả lời về hoãn thi học phần.

Câu gốc có thể được hiểu là hỏi thủ tục chung hoặc ngoại lệ riêng. Thay bằng câu thư viện để tránh nhập nhằng này. Không chuyển điểm của câu gốc sang câu mới.
