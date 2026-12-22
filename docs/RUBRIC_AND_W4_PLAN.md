# Yêu cầu đồ án (rubric) và kế hoạch W4

Cập nhật: 2026-12-10. Tài liệu này tóm tắt yêu cầu giảng viên, đối chiếu với hiện trạng dự án và phân công việc còn lại.
Nguồn yêu cầu: thông báo của giảng viên do thành viên A (Data & OCR) cung cấp; chưa có bản gốc trong repo.

## 1. Yêu cầu của giảng viên

| Mục | Nội dung | Điểm cơ bản | Điểm nếu chọn tập trung |
|---|---|---|---|
| 1 | Giới thiệu | 1 | - |
| 2 | Chọn term và lý giải | 1,5 | 3 (so sánh 2 cách chọn term) |
| 3 | Mô hình và công thức xếp hạng | 2 | 3,5 (2 mô hình, 2 công thức) |
| 4 | Chỉ mục và xử lý truy vấn | 2 | 3,5 (so sánh inverted và positional, hoặc IVF và HNSW) |
| 5 | Đánh giá, diễn giải ca tốt và xấu | 2 | - |

Ràng buộc chung:
- Ví dụ ở các mục 2-4 phải lấy từ dữ liệu thật của dự án.
- **Bắt buộc** báo MAP, P, R, F1 trên Cranfield (tính trên toàn bộ danh sách kết quả trả về), ngoài ngữ liệu của nhóm.
- Báo cáo có các chương riêng cho phương pháp, cài đặt chương trình và thực nghiệm.
- Phải có tài liệu tham khảo được trích dẫn; thiếu hoặc không có nghĩa bị trừ 1 điểm.

Đã xác nhận trong nhóm (10/12):
- Phải dùng **bản Cranfield chuẩn**. Bộ `devkit` của IR-Starting-Kit là bộ dữ liệu khác, không dùng cho mục này.
- Nhóm chọn **tập trung cả mục 2, 3 và 4** (mỗi mục +1,5 điểm).
- Đánh giá Cranfield trên **toàn bộ 225 truy vấn**. Tính AP, P, R và F1 cho từng truy vấn trên toàn bộ danh sách thực trả, kể cả tài liệu có điểm 0 hoặc âm, rồi lấy trung bình từng chỉ số. Các bảng lọc điểm dương và top-N dùng để phân tích bổ sung.

## 2. Hiện trạng so với rubric

| Mục | Đã có | Còn thiếu |
|---|---|---|
| 1 | Đặc tả dự án, dàn ý báo cáo | Viết thành phần Giới thiệu |
| 2 | Chuẩn hoá: NFC, chữ thường, bỏ dấu, âm tiết, stopword | Chưa có bằng chứng so sánh cách chọn term |
| 3 | S1 BM25, S2 BM25F, S3 LSI, S4 dense, S5 RRF, S6 rerank | Chưa có ví dụ tính điểm từng bước trên dữ liệu thật |
| 4 | Chỉ mục ngược tự cài, dense brute-force | Chưa có positional index, HNSW/IVF |
| 5 | Dev 50 truy vấn, [MAP, P, R, F1 trên Cranfield cho S1–S4](../experiments/results/w4_cranfield.md), [phân tích từng trường hợp](report_cranfield_analysis.md) | Chờ kết quả test UIT sau khi chốt giao thức |
| Báo cáo | Phần Dữ liệu | Chương Cài đặt, tài liệu tham khảo |

## 3. Phân công

| Issue | Việc | Người nhận (vai trò) | Hạn |
|---|---|---|---|
| #45 | Cranfield chuẩn: loader, F1, MAP/P/R, chạy S1-S4 | bdgbao (B, đánh giá) | 11/12 |
| #46 | So sánh cách chọn term (mục 2) | PinKem253 (A, dữ liệu) | 12/12 |
| #47 | BM25F và dense với ví dụ thật (mục 3) | DoanQuocKien (C, truy hồi) | 12/12 |
| #48 | Positional và inverted; brute-force và HNSW/IVF (mục 4) | DoanQuocKien (C) | 14/12 |
| #49 | Báo cáo: ca tốt/xấu, chương cài đặt, giới thiệu, tham khảo | cả ba | 16/12 |

Phụ thuộc: #45 cung cấp hạ tầng Cranfield và F1 cho #46-#48 nên cần xong trước; #49 cần kết quả của #45-#48.
Gợi ý chia #49: A viết phần Dữ liệu và Cài đặt; B viết phân tích ca tốt/xấu; C viết phần Mô hình và Chỉ mục.

## 4. Mốc thời gian

- 13/12: đóng băng W3
- 16/12: bản nháp báo cáo
- 17/12: đóng băng code
- 18/12: tập dượt slide

## 5. Tài liệu tham khảo cần kiểm chứng trước khi đưa vào báo cáo

BM25/BM25F (Robertson và Zaragoza), LSI (Deerwester và cộng sự), RRF (Cormack và cộng sự), bge-m3 (Chen và cộng sự), HNSW (Malkov và Yashunin), Manning, Raghavan, Schütze, *Introduction to Information Retrieval*. Mỗi tài liệu phải được đối chiếu với nguồn gốc, không ghi từ trí nhớ.

## 6. Quy ước

- Mọi số liệu do chạy thật; ghi rõ cấu hình nào không chạy được.
- Không commit dữ liệu thô, không ghi tên sinh viên hay MSSV.
- Sử dụng AI phải ghi vào `genai_usage.md`; nhãn do AI đề xuất phải được người xem lại.
