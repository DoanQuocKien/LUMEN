# Báo cáo, mục 3 "Dữ liệu" (bản nháp, W4-3)

> Nháp để nhóm sửa. Số về corpus lấy từ `docs/data_stats.md` (corpus dựng lại ngày 06/12/2026, `docs.jsonl` sha256 `4c30bd38009fef59`) và từ các lần kiểm tay; số ở mục 3.7 lấy từ `experiments/results/w4_judged_coverage.md`; ví dụ ở mục 3.6 lấy từ `w4_term_ablation.md` và `w4_model_compare_main.md` (tệp sau nằm trên nhánh `w4-c-main-rerun`, chưa merge). Chỗ có thể đổi khi có số mới được đánh dấu **[CẬP NHẬT]**.

## 3.1 Thu thập dữ liệu

Nguồn chính là `ctsv.uit.edu.vn` (Phòng Công tác Sinh viên); nguồn thứ hai là `daa.uit.edu.vn` (Phòng Đào tạo Đại học), thêm vào vì khoảng một phần ba câu hỏi thật của sinh viên thuộc về học vụ mà ctsv không có (30 câu hỏi thật, `docs/decisions.md`). Chúng tôi chỉ truy cập trong phạm vi `robots.txt` cho phép: đặt khoảng cách tối thiểu 10 giây giữa hai yêu cầu theo `Crawl-delay: 10`, một luồng duy nhất, không vào `/search/` và các đường dẫn bị cấm. Bộ thu thập từ chối URL mà `robots.txt` cấm. Diễn đàn `forum.uit.edu.vn` không được lập chỉ mục.

Phạm vi corpus (chốt ngày 10/12/2026, ghi trong `docs/decisions.md`): các bài có ngày từ 22/11/2024 cùng các mục tham chiếu (quy định, thủ tục, biểu mẫu, hướng dẫn) của mọi năm. Cửa sổ hẹp giữ thời gian OCR ở mức chấp nhận được.

## 3.2 Thống kê corpus

| Chỉ số | Giá trị |
|---|---|
| Bài liệt kê / tải thành công (HTTP 200) | ctsv 2.502 / 622; daa 1.234 / 235 (phần còn lại ngoài cửa sổ hoặc lỗi) |
| Bài trong corpus | **857** (27 bản trùng không được chia đoạn; vẫn nằm trong `docs.jsonl` và được gộp khi chấm điểm; còn 830 bài chính): ctsv 622, daa 235 |
| Bài có tệp PDF đính kèm | **46,4%** (398 bài; 568 liên kết PDF, 557 tải được) |
| PDF là bản scan (cần OCR) | **80,4%** số tệp đính kèm PDF tải được (448/557)[^scan] |
| Nguồn nội dung | chỉ HTML 428, HTML + tệp đính kèm 429 |
| Trang OCR (PDF) / ảnh | 2.429 trang, 0 trang lỗi / 48 tệp ảnh |
| Độ tin cậy OCR trung bình (PDF scan) | 81,8 |
| Thời gian OCR | **0,87 giờ** thời gian thực (2 tiến trình song song); tổng thời gian từng trang 1,82 giờ (khoảng 2,7 giây/trang) |
| Đoạn văn (passage) được lập chỉ mục | 14.154 |

[^scan]: Tỉ lệ đếm theo lượt đính kèm (một tệp gắn vào hai bài được đếm hai lần), tính bằng `scripts/corpus_stats.py`; "scan" gồm cả tệp hỗn hợp. Đếm theo URL không trùng thì là 429/530 = 80,9% (411 tệp scan hoàn toàn, 18 hỗn hợp). Báo cáo dùng con số 80,4%.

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

## 3.6 Vì sao cần văn bản trong tệp đính kèm: ví dụ từ corpus

Một nửa số bài (429/857) có văn bản lấy từ tệp đính kèm. Với S2 (BM25F [2]), độ dài trung bình của trường đính kèm là 1.808 âm tiết, so với 633,5 của thân bài và 18,1 của tiêu đề, nên phần lớn chữ được lập chỉ mục nằm trong tệp.

**D021** (gõ tắt, không dấu): "bhyt mua o que r co can nop minh chung ko". Bài liên quan "Thông báo mua BHYT 2025 (đợt bổ sung - lần 2)" đứng hạng 1 ở S2. Các âm tiết `can`, `minh`, `chung` của câu hỏi **chỉ có trong tệp đính kèm** (tần suất ở tiêu đề/thân/đính kèm lần lượt là 0/0/8, 0/0/8, 0/0/1). S4 (dense, mô hình bge-m3 [4]) không đưa bài này vào top 100.

**D009**: "Em nhập sai bệnh viện khi đăng ký BHYT thì sửa ở đâu?" Cùng bài trên đứng hạng 1 ở S2; âm tiết `sua` chỉ xuất hiện trong tệp đính kèm (0/0/1). Ở truy vấn này S4 tốt hơn (nDCG@10 0,972 so với 0,570).

**D023** (không dấu): "nop don phuc khao o dau v". Khi bỏ dấu ở cả truy vấn và văn bản, bài "Một số quy trình dành cho sinh viên" (chứa "Phúc khảo") đứng hạng 1 ở S1; khi giữ dấu, bài này không vào top 100.

**D014**: "Sinh viên có thể xin giấy xác nhận để tạm hoãn nghĩa vụ quân sự ở đâu?" là ca khó. Trên S1 (tiêu đề và thân bài), bỏ dấu làm `tâm` trùng với `tạm`, "cơ quan" trùng với "quân sự", nên một bài cảnh báo lừa đảo không liên quan lên hạng 2; giữ dấu thì bài đó xuống hạng 12. Trên S2 (thêm tệp đính kèm) và S4, không bài liên quan nào vào top 10 (hạng đầu tiên lần lượt là 66 và 54).

Các ví dụ này minh họa cơ chế, không phải bằng chứng thống kê. D021, D009 và D014 được chọn theo quy tắc cố định (S2 thắng đậm nhất, S4 thắng đậm nhất, cả hai cùng yếu); D023 và phần S1 của D014 được chọn sau khi xem kết quả.

## 3.7 Bộ nhãn và giới hạn độ phủ

Mục này nói về hai bộ nhãn. Kết quả chính dùng bản W2 sau phân xử (50 truy vấn, 1.135 cặp), trình bày ở cuối mục. Phần ngay dưới đây nói về bộ nhãn nháp ban đầu, dùng cho thí nghiệm OCR, so sánh cách chọn term (`w4_term_ablation.md`), so sánh chỉ mục (`w4_index_compare_main.md`) và so sánh mô hình trên corpus đã OCR (`w4_model_compare_main.md`).

Bộ nhãn nháp có 50 truy vấn, 756 dòng nhãn; 39 truy vấn có ít nhất một tài liệu liên quan và được dùng khi tính trung bình. Nhãn là nhãn nháp, tạo bằng cách gộp (pooling [1]) top 10 của S0/S1/S2 trên một bản corpus cũ và chưa được gán nhãn kép. Khóa của nhãn là đường dẫn URL, nên phải ánh xạ sang `doc_id` và gộp bản trùng trước khi chấm.

Trên corpus hiện tại, phần lớn kết quả mới **chưa được chấm** và bị tính là không liên quan:

| Hệ | Tỉ lệ top 10 đã chấm | nDCG@10 | nDCG@10 chỉ tính tài liệu đã chấm |
|---|---|---|---|
| S1 (cấu hình mặc định) | 93,1% | 0,509 | 0,5331 |
| S2 | 49,0% | 0,508 | 0,6680 |
| S4 | 29,5% | 0,435 | 0,7145 |

Nguồn: `experiments/results/w4_judged_coverage.md` (39 truy vấn). Cột "chỉ tính tài liệu đã chấm" là kiểm tra độ nhạy (sensitivity check): lọc 100 ứng viên đầu sau khi gộp trùng để chỉ giữ tài liệu đã có nhãn, rồi lấy 10 tài liệu đầu còn lại.

Vì vậy nDCG@10 của S2 và S4 chỉ là ước lượng dưới bộ nhãn chưa đầy đủ, chiều lệch của sai số chưa biết, và so sánh giữa hai hệ chưa kết luận được: chênh lệch 0,073 không có ý nghĩa thống kê (khoảng tin cậy 95% từ -0,024 đến +0,172, kiểm định hoán vị p = 0,16; 10.000 lần lặp, seed 0), còn khi chỉ tính tài liệu đã chấm thì thứ tự đảo lại. Cách tính sau phụ thuộc vào những tài liệu nào đã được chấm, chiều lệch cũng chưa biết, nên không chứng minh điều ngược lại. Top 10 của S2 và S4 đã được chấm đủ trên bản W2, xem đoạn dưới.

**Đánh giá W2 sau phân xử.** Bản W2 gồm 857 bài với mã theo đường dẫn, chưa gộp OCR. Sau khi thay D040 và D048, nhóm loại 49 cặp và thêm 43 cặp vào bộ 1.141 cặp của #64. Bản vòng một có 1.135 cặp gồm 1.124 cặp khác nhau trong top 10 của S0/S1/S2/S4 và 11 cặp ngoài pool. Hai đợt rà soát có AI hỗ trợ thay đổi 16 điểm trên sáu câu. Trên cả 50 truy vấn, nDCG@10 sau phân xử của S2 đạt 0,4762 và S4 đạt 0,4486. Chênh lệch S4 trừ S2 là −0,0275 với khoảng tin cậy bootstrap ghép cặp 95% [−0,1257, +0,0724] và p = 0,59464. Chưa đủ bằng chứng kết luận hệ nào tốt hơn. Bảng 39 truy vấn phía trên dùng cấu hình và bộ nhãn khác nên không so sánh trực tiếp.

Mẫu 240 cặp ở #58 nằm trong vòng một. Loại ba điểm tạm D016 trước khi tính đồng thuận, nhóm chấm tay còn 26 cặp, trùng 18 điểm, κ = 0,538. Phiếu được nhóm theo điểm AI gợi ý. Xem [phương pháp và giới hạn](report_evaluation_section.md#judgment-quality-and-agreement).

## 3.8 Những khoảng trống đã biết

- 8 PDF chưa được tải về: 6 tệp thuộc `ctsv.uel.edu.vn` (trường khác, ngoài phạm vi) và 2 tệp trên `daa.uit.edu.vn` chưa thu thập (cần điền email vào `user_agent` trước khi tải lại).
- 31 tệp `.doc` nhị phân (28 đã tải, 3 chưa tải) chưa có văn bản vì máy dựng chưa có bộ chuyển đổi.
- 13 ảnh bị loại do OCR độ tin cậy thấp (poster, ảnh chụp); nếu cần chữ trong đó phải dùng mô hình thị giác.
- Ngày văn bản chỉ là xấp xỉ (ngày đăng) ở 457 bài; 65 bài không có ngày.
- Chưa đo ảnh hưởng của metadata lên kết quả truy hồi. **[CẬP NHẬT]**
- Bộ nhãn dev chưa phủ phần văn bản mới có nhờ OCR (mục 3.7).

## Tài liệu tham khảo

[1] C. D. Manning, P. Raghavan, H. Schütze. *Introduction to Information Retrieval*. Cambridge University Press, 2008. https://doi.org/10.1017/CBO9780511809071

[2] S. Robertson, H. Zaragoza. "The Probabilistic Relevance Framework: BM25 and Beyond". *Foundations and Trends in Information Retrieval*, 3(4), 333–389, 2009. https://doi.org/10.1561/1500000019

[4] J. Chen, S. Xiao, P. Zhang, K. Luo, D. Lian, Z. Liu. "M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation". arXiv:2402.03216, 2024. https://arxiv.org/abs/2402.03216
