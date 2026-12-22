# LUMEN: dàn ý slide thuyết trình (bản nháp để nhóm xác nhận)

Cập nhật: 22/12/2026. Bản đề xuất, chưa chốt. Phân công theo vai trò (Hoàng: Dữ liệu và OCR; Bảo: Đánh giá và nhãn; Kiên: Truy hồi) và theo bảng phân công trong `docs/RUBRIC_AND_W4_PLAN.md` mục 3, có điều chỉnh ngày 22/12 để tiện thuyết trình: Giới thiệu chuyển cho Hoàng; Demo, kết luận và hạn chế chuyển cho Bảo.
Quy định chung: tên người đảm nhận chỉ ghi trong file nội bộ này; slide thuyết trình không ghi tên hay MSSV sinh viên (PROJECT_SPECIFICATION, PR2). Ví dụ ở mục 2, 3, 4 phải lấy từ dữ liệu thật của dự án.

## 1. Yêu cầu của giảng viên áp vào slide (II.1 Thuyết trình)

- Tập trung vào nhận xét, lập luận và cách tiếp cận tại thời điểm hiện tại.
- Kiến thức nền nói ngắn gọn nhưng không bỏ (ví dụ: mô hình biểu diễn tài liệu và truy vấn thế nào, công thức xếp hạng từ đâu ra, vì sao dùng công thức đó).
- Bắt buộc có: MAP, P, R, F1 trên Cranfield chuẩn (tính trên toàn bộ danh sách kết quả), ngoài đánh giá trên corpus của nhóm.
- Kết quả giữ đúng như nhóm đã có; chỗ chưa đủ bằng chứng thì nêu ở slide hạn chế.

## 2. Bảng tổng quan

| Phần | Nội dung | Slide | Điểm rubric | Người đảm nhận | Việc/PR liên quan |
|---|---|---|---|---|---|
| 0 | Bìa, đề tài, phân công | 1 | | Cả nhóm | |
| 1 | Giới thiệu | 2 | 1 | Hoàng | báo cáo #49 |
| 2 | Dữ liệu làm nền | 2 | (nền cho mục 2) | Hoàng | #65, `report_data_section.md` |
| 3 | Chọn term và lý giải | 5 | 1,5 + 1,5 | Hoàng | #46, PR #53 |
| 4 | Mô hình và công thức xếp hạng | 4 | 2 + 1,5 | Kiên | #47 |
| 5 | Lập chỉ mục và xử lý truy vấn | 3 | 2 + 1,5 | Kiên | #48 |
| 6 | Đánh giá: Cranfield và corpus UIT | 3 | 2 (cùng mục 5) | Bảo | #45, #70 |
| 7 | Ca tốt và ca xấu | 2 | | Bảo | phân tích lỗi W4-1 |
| 8 | Demo, kết luận, hạn chế | 2 | | Bảo | W4-2 |
| 9 | Tài liệu tham khảo và công bố GenAI | 1 | tránh bị trừ 1 | Cả nhóm | `docs/genai_usage.md` |

Tổng khoảng 25 slide. Nếu thời lượng ngắn, gộp phần 2 vào phần 3 và rút phần 4, 5 còn 2 slide mỗi phần.

## 3. Nội dung từng phần

### Phần 1. Giới thiệu (Hoàng)
- Slide 2: Bài toán: sinh viên cần tìm thông báo, quy định, biểu mẫu trên ctsv.uit.edu.vn và daa.uit.edu.vn; tìm theo từ khóa chính xác (Boolean) hay bỏ sót. Một ví dụ truy vấn thật mà Boolean không trả kết quả đúng.
- Slide 3: Mục tiêu và các hệ thống S0 đến S7 (S0 Boolean, S1 BM25, S2 BM25F, S3 LSI, S4 dense bge-m3, S5 RRF, S6 cross-encoder, S7 boost theo metadata/ý định). Sơ đồ một dòng.

### Phần 2. Dữ liệu làm nền (Hoàng)
- Slide 4: Corpus: 857 bài (ctsv 622, daa 235; 27 bản trùng không lập chỉ mục), 46,4% bài có PDF đính kèm, 80,4% PDF là bản scan. Thu thập đúng `robots.txt` (Crawl-delay 10 s, một luồng).
- Slide 5: Xử lý: OCR 2.429 trang (độ tin cậy trung bình 81,8; 0,87 giờ), 14.154 passage, trích metadata. Nêu hạn chế: 28 tệp .doc không có văn bản và 13 ảnh OCR kém không tìm được.

### Phần 3. Chọn term và lý giải (Hoàng), trọng tâm mục 2 của rubric
- Slide 6: Nền tảng ngắn: term là đơn vị mà chỉ mục lưu; tiếng Việt viết tách âm tiết nên "term" có thể là âm tiết hoặc từ ghép.
- Slide 7: Bốn cách chọn term cần so sánh: A âm tiết bỏ dấu (mặc định), B âm tiết giữ dấu, C pyvi giữ dấu, D pyvi bỏ dấu. Ví dụ thật: cùng một câu truy vấn qua bốn cách cho bốn chuỗi term.
- Slide 8: Lập luận vì sao đáng so sánh: người dùng hay gõ không dấu; OCR dễ mất dấu; tách từ ghép giúp cụm cố định nhưng tăng lỗi.
- Slide 9: Kết quả (nDCG@10, corpus chính, bản nhãn trước phân xử): S1 A 0,509 / B 0,440 / C 0,432 / D 0,514; S2 A 0,508 / B 0,455 / C 0,508 / D 0,551.
- Slide 10: Nhận xét: D nhỉnh hơn A nhưng chưa đủ bằng chứng để đổi mặc định; giữ A. Nêu hạn chế (số truy vấn ít, nhãn chưa đầy đủ). Kèm 2 đến 3 truy vấn thật có chênh lệch rõ giữa các cách **[cần lấy từ `w4_term_ablation.md`]**.

### Phần 4. Mô hình và công thức xếp hạng (Kiên), mục 3
- Slide 11: BM25: biểu diễn tài liệu/truy vấn là túi từ, công thức, ý nghĩa tf, idf, chuẩn hóa độ dài (Robertson và Zaragoza).
- Slide 12: BM25F: thêm trọng số theo trường (tiêu đề, nội dung, tệp đính kèm), vì sao cần với bài đăng có tiêu đề ngắn.
- Slide 13: Dense bge-m3: truy vấn và passage thành vector, độ tương tự cos; khác BM25 ở chỗ khớp theo nghĩa.
- Slide 14: Ví dụ tính điểm từng bước trên một truy vấn thật; so sánh hai công thức; S2 và S4 trên dev chưa khác biệt có ý nghĩa (p khoảng 0,79).

### Phần 5. Chỉ mục và xử lý truy vấn (Kiên), mục 4
- Slide 15: Chỉ mục ngược tự cài: cấu trúc, các bước xử lý truy vấn (chuẩn hóa, tách term, tra postings, chấm điểm).
- Slide 16: So sánh inverted với positional (truy vấn cụm từ) và brute-force với HNSW/IVF cho dense: ví dụ thật, thời gian truy vấn, chất lượng.
- Slide 17: Nhận xét: khi nào dùng loại nào với quy mô 14.154 passage.

### Phần 6. Đánh giá (Bảo), mục 5

#### Slide 18. Hai bộ dữ liệu trả lời hai câu hỏi khác nhau

| | Cranfield chuẩn | UIT W2 sau phân xử |
|---|---|---|
| Câu hỏi | Hệ thống xếp tài liệu liên quan ở đâu trong cả danh sách? | Trong 10 kết quả đầu, sinh viên có gặp câu trả lời trực tiếp không? |
| Dữ liệu | 1.400 tài liệu, 225 truy vấn, 1.837 nhãn | 857 bài, 50 truy vấn dev, 1.135 cặp đã chấm |
| Cách đo | MAP, P, R, F1 trên toàn bộ danh sách trả về | nDCG@10 và số câu có đáp án trực tiếp trong top 10 |

**Lời trình bày.** Với Cranfield, các mức 1–4 đều tính là liên quan. Với UIT, nhóm gộp kết quả top 10 theo bài gốc, loại cặp trùng và chấm 0 (không liên quan), 1 (liên quan một phần), 2 (trả lời trực tiếp). nDCG@10 ưu tiên đáp án trực tiếp xuất hiện sớm. Mỗi truy vấn có trọng số như nhau, kể cả khi hệ thống trả về danh sách rỗng.

**Ghi chú khi hỏi về nhãn.** Có 906 điểm 0, 181 điểm 1 và 48 điểm 2. Nhóm đã điều chỉnh 16 điểm trên 6 truy vấn. Trước phân xử, 3 trong 240 cặp chấm lần hai còn chờ xác nhận. Cohen’s κ gộp là 0,703 trên 237 cặp, gồm 173 điểm 0 do AI đề xuất chưa được kiểm chứng ở lượt hai. Nhóm chấm tay khớp 18/26 cặp (κ = 0,538). Cách sắp phiếu có thể làm lộ điểm gợi ý nên không dùng κ gộp để kết luận về đồng thuận độc lập giữa hai người.

#### Slide 19. Cranfield — LSI đạt MAP cao nhất trên 225 truy vấn

| Hệ | MAP | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| S1 BM25 | 0,274573 | 0,005269 | 0,995556 | 0,010451 |
| S2 BM25F | 0,280406 | 0,005269 | 0,995556 | 0,010451 |
| S3 LSI | **0,326249** | 0,005117 | 1,000000 | 0,010154 |
| S4 BGE-M3 | 0,274680 | 0,005122 | 0,999739 | 0,010162 |

**Chú thích trên slide.** Tính AP, P, R và F1 trên toàn bộ danh sách thực trả của từng truy vấn, kể cả điểm 0 và âm. Sau đó lấy trung bình từng chỉ số trên 225 truy vấn.

**Lời trình bày.** S1 và S2 trả về cùng tập tài liệu nhưng xếp khác thứ tự, nên MAP thay đổi còn P, R và F1 bằng nhau. S3 trả đủ 1.400 tài liệu nên Recall đạt 1. Mỗi câu chỉ có ít tài liệu liên quan, vì vậy Precision và F1 thấp khi hệ thống trả gần hết kho. MAP giúp phân biệt hệ nào đưa tài liệu liên quan lên trước.

**Ghi chú khi hỏi về S4.** Hai tài liệu 471 và 995 không tạo được đoạn văn bản để lập chỉ mục. S4 trả 1.398 tài liệu mỗi truy vấn và bỏ sót tài liệu 995 liên quan đến câu 125. Các bảng lọc điểm dương và top-N chỉ dùng để tham khảo.

#### Slide 20. UIT — BM25F đưa đáp án trực tiếp vào top 10 cho 25/26 câu có đáp án đã biết

| Hệ | nDCG@10 | MRR@10 | P@5 | Có đáp án trực tiếp trong top 10 |
|---|---:|---:|---:|---:|
| S0 Boolean | 0,0986 | 0,1555 | 0,0760 | 9/26 |
| S1 BM25 | 0,3789 | 0,4974 | 0,2960 | 20/26 |
| S2 BM25F | **0,4762** | **0,5982** | 0,3440 | **25/26** |
| S4 BGE-M3 | 0,4486 | 0,5267 | **0,3880** | 22/26 |

**Chú thích trên slide.** Ba chỉ số đầu lấy trung bình trên 50 câu dev W2 sau phân xử. Cột cuối chỉ xét 26 câu có ít nhất một bài được chấm 2. Chênh lệch nDCG@10 giữa S2 và S4 chưa có ý nghĩa thống kê.

**Lời trình bày.** S2 có nDCG@10 cao nhất trong bốn hệ đã đo, còn S4 có P@5 cao nhất. Nếu xét cả hai danh sách top 10, cả 26 câu đều có đáp án trực tiếp. Điều này gợi ý hai hệ bổ sung cho nhau. Cần đo riêng thứ hạng sau khi kết hợp để biết S5 có cải thiện hay không.

**Ghi chú kiểm định và phạm vi.** Với S4 trừ S2, chênh lệch trung bình từ điểm chưa làm tròn là −0,0275. Khoảng tin cậy bootstrap ghép cặp 95% là [−0,1257, +0,0724], kiểm định hoán vị hai phía cho p = 0,59464 (10.000 lần, seed 0). Chỉ dùng các hệ đã đo trên cùng bản W2 ngày 06/12 trước khi gộp OCR. Không ghép số từ thí nghiệm OCR 39 câu hoặc từ bộ 142 câu ứng viên test. Chờ kết quả đồng nhất cho S3, S5, S6 và S7.

### Phần 7. Ca tốt và ca xấu (Bảo)
- Slide 21: Ca tốt: 2 đến 3 truy vấn thật, hệ nào thắng và vì sao.
- Slide 22: Ca xấu: lỗi điển hình (truy vấn không có đáp án trong corpus nhóm X, tài liệu scan OCR kém, học kỳ cũ), phân loại lỗi.

### Phần 8. Demo, kết luận, hạn chế (Bảo)
- Slide 23: Demo S0 so với S7 trên cùng truy vấn (không hiện tên hay MSSV).
- Slide 24: Kết luận và hạn chế: nhãn có AI đề xuất; nDCG với nhãn chưa đầy đủ chỉ là ước lượng; chưa khác biệt có ý nghĩa giữa S2 và S4; bảng term ablation chạy trên nhãn trước phân xử.

### Phần 9. Tài liệu tham khảo và GenAI (cả nhóm)
- Slide 25: Tài liệu tham khảo có trích dẫn trong slide và báo cáo (Manning, Raghavan, Schütze; Robertson và Zaragoza; ...); mục công bố GenAI theo `docs/genai_usage.md`.

## 4. Việc cần nhóm chốt

1. Ngày và thời lượng thuyết trình; mỗi người nói bao lâu.
2. Định dạng: PDF hay PPTX; một file chung hay mỗi người một file rồi ghép (đặc tả yêu cầu nộp PDF/PPTX lên courses.uit.edu.vn).
3. Người trình bày từng phần theo bảng ở mục 2 (nhóm đã quy định ai làm phần nào thì làm slide phần đó).
4. Phần 4, 5 phụ thuộc kết quả của #47, #48 (chưa có trên main); nhóm cần biết khi nào có số.
5. Bảng term ablation tính trên nhãn trước phân xử (#70): chạy lại hay ghi chú trong slide.

## 5. Tình trạng nguồn số liệu (kiểm tra repo 21/12, cập nhật 22/12)

| Nội dung | Nguồn số liệu | Trạng thái |
|---|---|---|
| Cranfield toàn danh sách, slide 19 | [Kết quả S1–S4](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/experiments/results/w4_cranfield.md) và [phân tích](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/docs/report_cranfield_analysis.md) | #71 đã gộp vào #70 |
| UIT W2, slide 18 và 20 | [Nhãn và phương pháp](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/docs/report_evaluation_section.md) và [bảng sau phân xử](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/experiments/results/w4_dev_adjudicated.md) | #70, dev 50 câu |
| Positional/inverted, brute-force/HNSW/IVF | `experiments/results/w4_index_compare_main.md` (PR #52 đã merge; issue #48 còn mở) | Đã có số |
| BM25F và dense, ví dụ thật | `w4_model_compare_main.md`, `docs/report_models_index_section.md` (#47 đã đóng) | Đã có |
| Ca tốt và ca xấu | `docs/report_error_analysis.md`, `docs/report_cranfield_analysis.md` | Có bản nháp |
| Ví dụ thật cho chọn term (truy vấn chênh lệch giữa A đến D) | `w4_term_ablation.md` | **Đã chạy lại, khớp bảng cũ (D023, D014, D033); còn điền vào slide** |

## 6. Chi tiết phần 3: Chọn term và lý giải (Hoàng, 5 slide, khoảng 4 đến 5 phút)

Mục tiêu theo rubric: so sánh ít nhất 2 cách chọn term (3 điểm), có lập luận, ví dụ lấy từ dữ liệu thật. Kiến thức nền nói ngắn; trọng tâm là nhận xét và lập luận hiện tại. Mọi chỗ `[VÍ DỤ THẬT]` điền từ kết quả chạy lại `term_ablation` (đã chạy xong, số trung bình khớp bảng cũ). Câu chữ trong slide do người trình bày tự viết lại bằng lời của mình.

### Slide 6. Term là gì và vì sao phải chọn
- Nền (ngắn): chỉ mục ngược lưu term và danh sách tài liệu chứa term; chọn term quyết định truy vấn khớp được với gì (Manning, Raghavan, Schütze, chương 2).
- Tiếng Việt viết cách nhau theo âm tiết, nhưng nghĩa nằm ở từ ghép (ví dụ "học phần" khác "học" và "phần"). Vậy term có thể là âm tiết hoặc từ ghép.
- Câu hỏi của slide: lấy âm tiết hay từ ghép, giữ dấu hay bỏ dấu?

### Slide 7. Bốn cách chọn term cần so sánh
- Bảng 2×2: tách (âm tiết hoặc pyvi) × dấu (bỏ hoặc giữ). A = âm tiết, bỏ dấu (mặc định); B = âm tiết, giữ dấu; C = pyvi, giữ dấu; D = pyvi, bỏ dấu.
- Một truy vấn thật chạy qua cả bốn cách, hiện chuỗi term thu được: `[VÍ DỤ THẬT: truy vấn và 4 chuỗi term]`.
- Cùng NFC, chữ thường; stopword tắt trong thí nghiệm này.

### Slide 8. Lập luận: vì sao có thể khác nhau
- Bỏ dấu: sinh viên hay gõ không dấu ("phuc khao"); OCR của bản scan có thể mất hoặc sai dấu; bỏ dấu giữ được phần chung ("phuc khao" khớp "phúc khảo") nhưng làm hai từ khác nghĩa trùng nhau.
- Tách từ ghép (pyvi): giữ cụm cố định làm một term, ít khớp nhầm hơn, nhưng sai tách thì mất khớp, và tách từ trên văn bản dài (cả tệp đính kèm) rất chậm (cấu hình C trên S2 khoảng 615 giây).
- Đây là giả thuyết cần kiểm chứng bằng thí nghiệm, chưa phải kết luận.

### Slide 9. Kết quả so sánh
- Bảng nDCG@10 (corpus chính, bộ dev, stopword tắt, nhãn trước phân xử #70):

| Hệ | A | B | C | D |
|---|---:|---:|---:|---:|
| S1 BM25 | 0,509 | 0,440 | 0,432 | 0,514 |
| S2 BM25F | 0,508 | 0,455 | 0,508 | 0,551 |

- Đọc bảng: giữ dấu (B, C) không hơn bỏ dấu (A, D) trên S1; D cao nhất ở cả hai hệ; chênh lệch A và D trên S1 rất nhỏ (0,005).
- Nguồn: PR #53, `w4_term_ablation.md`.

### Slide 10. Nhận xét hiện tại và hạn chế
- Kết luận của nhóm: chưa đủ bằng chứng để đổi mặc định; giữ A.
- Ví dụ thật: 2 đến 3 truy vấn mà A và D khác nhau rõ, nêu bài hạng 1 mỗi cách: `[VÍ DỤ THẬT]`.
- Hạn chế (nói thẳng): số truy vấn dev ít, chưa kiểm định ý nghĩa thống kê cho cặp A và D; nhãn dev chưa đầy đủ (nDCG không phải cận dưới); số tính trên nhãn trước phân xử; thời gian tách từ của pyvi là chi phí thực tế.

### Câu hỏi giảng viên có thể hỏi (nên chuẩn bị)
- Vì sao mặc định là A mà D cao hơn? (chênh lệch trên S1 rất nhỏ; D chậm; chưa kiểm định)
- Stopword ảnh hưởng thế nào? (thí nghiệm này tắt stopword; cần nói rõ phạm vi)
- Truy vấn không dấu có hỗ trợ không? (có, vì mặc định bỏ dấu ở cả tài liệu và truy vấn)

## 7. Tiếp theo
1. Điền `[VÍ DỤ THẬT]` ở slide 7 và 10 từ kết quả chạy lại.
2. Gửi dàn ý cho nhóm chốt phân công, thời lượng, định dạng (mục 4).
3. Sau khi chốt, làm slide chi tiết từng phần theo mục 3 và 6.
