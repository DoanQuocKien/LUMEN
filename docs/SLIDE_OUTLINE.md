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
- Slide 14: Ví dụ tính điểm từng bước trên một truy vấn thật; so sánh hai công thức; S2 và S4 trên dev chưa khác biệt có ý nghĩa (p = 0,59464, cùng phép kiểm định ở slide 20).

### Phần 5. Chỉ mục và xử lý truy vấn (Kiên), mục 4
- Slide 15: Chỉ mục ngược tự cài: cấu trúc, các bước xử lý truy vấn (chuẩn hóa, tách term, tra postings, chấm điểm).
- Slide 16: So sánh inverted với positional (truy vấn cụm từ) và brute-force với HNSW/IVF cho dense: ví dụ thật, thời gian truy vấn, chất lượng.
- Slide 17: Nhận xét: khi nào dùng loại nào với quy mô khoảng 14 nghìn passage. Chi tiết slide 11 đến 17 ở mục 7.

### Phần 6. Đánh giá (Bảo), mục 5

#### Slide 18. Cranfield đo toàn danh sách, UIT tập trung vào 10 kết quả đầu

| | Cranfield chuẩn | UIT W2 sau phân xử |
|---|---|---|
| Câu hỏi | Hệ thống xếp tài liệu liên quan ở đâu trong cả danh sách? | Đáp án trực tiếp xuất hiện sớm đến đâu? Intent Boost có giúp ích không? |
| Dữ liệu | 1.400 tài liệu, 225 truy vấn, 1.837 nhãn | 857 bài, 50 truy vấn dev, 1.135 cặp đã chấm |
| Cách đo | MAP, P, R, F1 trên toàn bộ danh sách trả về | nDCG@10 trên 50 câu và số câu tìm được đáp án trực tiếp trong 26 câu có đáp án đã biết |

**Lời trình bày.** Với Cranfield, các mức 1–4 đều tính là liên quan. Với UIT, nhóm gộp kết quả top 10 theo bài gốc, loại cặp trùng và chấm 0 (không liên quan), 1 (liên quan một phần), 2 (trả lời trực tiếp). nDCG@10 ưu tiên đáp án trực tiếp xuất hiện sớm. Mỗi truy vấn có trọng số như nhau, kể cả khi hệ thống trả về danh sách rỗng.

**Thiết kế so sánh S7.** Cả hai lượt dùng cùng 857 bài trước khi gộp OCR. S6 dùng BGE reranker v2 M3 để xếp lại 50 bài đầu trong 100 ứng viên của mỗi câu. S7 giữ nguyên điểm cộng theo ngày đăng. Lượt OFF đặt trọng số ý định bằng 0. Lượt ON cộng 0,1 cho bài trùng chủ đề trong 50 bài đầu nếu nhãn truy vấn khác `khac` và chênh lệch giữa hai điểm phân loại cao nhất đạt ít nhất 0,3.

**Ghi chú khi hỏi về nhãn.** Có 906 điểm 0, 181 điểm 1 và 48 điểm 2. Nhóm đã điều chỉnh 16 điểm trên 6 truy vấn. Trước phân xử, 3 trong 240 cặp chấm lần hai còn chờ xác nhận. Cohen’s κ gộp là 0,703 trên 237 cặp, gồm 173 điểm 0 do AI đề xuất chưa được kiểm chứng ở lượt hai. Nhóm chấm tay khớp 18/26 cặp (κ = 0,538). Cách sắp phiếu có thể làm lộ điểm gợi ý nên không dùng κ gộp để kết luận về đồng thuận độc lập giữa hai người.

#### Slide 19. Cranfield chuẩn · LSI đạt MAP cao nhất trên toàn danh sách

| Hệ | MAP | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| S1 BM25 | 0,274573 | 0,005269 | 0,995556 | 0,010451 |
| S2 BM25F | 0,280406 | 0,005269 | 0,995556 | 0,010451 |
| S3 LSI | **0,326249** | 0,005117 | 1,000000 | 0,010154 |
| S4 BGE-M3 | 0,274680 | 0,005122 | 0,999739 | 0,010162 |

**Chú thích trên slide.** Tính AP, Precision, Recall và F1 trên toàn bộ danh sách trả về cho từng câu, kể cả tài liệu có điểm 0 hoặc âm. Lấy trung bình từng chỉ số trên 225 câu. Trung bình AP là MAP.

**Lời trình bày.** S1 và S2 trả về cùng tập tài liệu nhưng xếp khác thứ tự, nên MAP thay đổi còn P, R và F1 bằng nhau. S3 trả đủ 1.400 tài liệu nên Recall đạt 1. Mỗi câu chỉ có ít tài liệu liên quan, vì vậy Precision và F1 thấp khi hệ thống trả gần hết kho. MAP giúp phân biệt hệ nào đưa tài liệu liên quan lên trước.

**Ghi chú khi hỏi về S4.** Hai tài liệu 471 và 995 không tạo được đoạn văn bản để lập chỉ mục. S4 trả 1.398 tài liệu mỗi truy vấn và bỏ sót tài liệu 995 liên quan đến câu 125. Các bảng lọc điểm dương và top-N chỉ dùng để tham khảo.

#### Slide 20. UIT · Hybrid dẫn đầu nDCG@10, Intent Boost tăng nhẹ chưa có ý nghĩa thống kê

| Hệ | nDCG@10 | MRR@10 | P@5 | Có đáp án trực tiếp trong top 10 |
|---|---:|---:|---:|---:|
| S0 Boolean | 0,0986 | 0,1555 | 0,0760 | 9/26 |
| S1 BM25 | 0,3789 | 0,4974 | 0,2960 | 20/26 |
| S2 BM25F | 0,4762 | 0,5982 | 0,3440 | **25/26** |
| S3 LSI | 0,3123 | 0,4954 | 0,2720 | 14/26 |
| S4 BGE-M3 | 0,4486 | 0,5267 | 0,3880 | 22/26 |
| S5 Hybrid (RRF) | **0,5443** | **0,6340** | **0,4160** | 24/26 |
| S6 Rerank | 0,4872 | 0,6052 | 0,3880 | 24/26 |
| S7 Intent OFF | 0,4764 | 0,5933 | 0,3680 | 23/26 |
| S7 Intent ON | 0,4836 | 0,6033 | 0,3760 | 23/26 |

**Trên 50 câu dev, S5 Hybrid đạt nDCG@10 cao nhất bảng (`0,5443`, `p = 0,0037` so với S4, `p = 0,0564` so với S2), còn BM25F tìm được đáp án trực tiếp cho nhiều câu nhất (`25/26`).** Khi chỉ thay đổi Intent Boost trên S7, nDCG@10 tăng ở 4 câu, giảm ở 1 câu và giữ nguyên ở 45 câu; chênh lệch trung bình ON trừ OFF là +0,00722 (`p = 0,18268`). Cột cuối chỉ tính 26 câu có ít nhất một đáp án được chấm 2. Lưu ý: S3 (`242/500`), S5 (`410/500`), S6 (`328/500`) và S7 (`332–334/500`) không nằm trong 4 hệ tạo pool ban đầu nên có bài chưa chấm tính 0.

**Lời trình bày.** Hợp nhất BM25F và Dense bằng RRF (S5) giúp nDCG@10 nhảy lên 0,5443 và MRR@10 lên 0,6340, vượt rõ S4 dù độ phủ nhãn thấp hơn. S3 LSI chỉ đạt 0,3123 nên không đưa vào hợp nhất trên UIT. S6 Rerank đạt 0,4872 (thấp hơn S5 nhưng chưa có ý nghĩa thống kê, `p = 0,1367`, đồng thời độ phủ nhãn tụt xuống `328/500`). Riêng trên S7, trong 17 câu đủ điều kiện cộng điểm Intent, 9 câu thay đổi thứ tự top 10 nhưng chỉ 5 câu đổi nDCG@10 vì có những bài đổi chỗ cùng mức liên quan.

- **D036, hạn phản hồi danh sách học bổng.** Đáp án trực tiếp từ hạng 2 lên hạng 1. nDCG@10 tăng 0,32437, chiếm gần 90% mức tăng ròng của cả tập.
- **D007, quy trình xin bảng điểm.** Đáp án trực tiếp vẫn đứng đầu. Bài liên quan một phần từ hạng 6 xuống 21, một bài khác cùng mức vào hạng 8. nDCG@10 giảm 0,00823.

**Ghi chú về độ trễ.** Từ OFF sang ON, thời gian trung bình mỗi câu tăng từ 3,765 lên 3,824 giây, trung vị từ 3,763 xuống 3,760 giây và p95 từ 4,004 lên 4,372 giây. Mỗi cấu hình chạy một lượt trên RTX 5050 Laptop, OFF trước, không chạy làm nóng. Chưa thể quy mức tăng 59 ms cho riêng bộ phân loại.

**Ghi chú về kiểm định.** Khoảng tin cậy bootstrap ghép cặp 95% của chênh lệch nDCG@10 giữa ON và OFF là [−0,00009, +0,02101]. Với S4 trừ S2, chênh lệch là −0,0275, khoảng tin cậy [−0,1257, +0,0724] và p = 0,59464. Cả hai so sánh dùng kiểm định hoán vị ghép cặp hai phía, 10.000 lần, seed 0. Các giá trị p này không kiểm định S7 với S2.

### Phần 7. Ca tốt và ca xấu (Bảo)
- Slide 21: Ca tốt: 2 đến 3 truy vấn thật, hệ nào thắng và vì sao.
- Slide 22: Ca xấu: lỗi điển hình (truy vấn không có đáp án trong corpus nhóm X, tài liệu scan OCR kém, học kỳ cũ), phân loại lỗi.

### Phần 8. Demo, kết luận, hạn chế (Bảo)
- Slide 23: Demo S0 và S5 trên cùng truy vấn với giao diện hiện có trên main. Có thể thay S5 bằng S7 khi tích hợp xong. Không hiện tên hay MSSV.
- Slide 24: Kết luận và hạn chế: nhãn có AI đề xuất; nDCG với nhãn chưa đầy đủ chỉ là ước lượng; chưa khác biệt có ý nghĩa giữa S2 và S4; bảng term ablation chạy trên nhãn trước phân xử.

### Phần 9. Tài liệu tham khảo và GenAI (cả nhóm)
- Slide 25: Tài liệu tham khảo có trích dẫn trong slide và báo cáo (Manning, Raghavan, Schütze; Robertson và Zaragoza; ...); mục công bố GenAI theo `docs/genai_usage.md`.

## 4. Việc cần nhóm chốt

1. Ngày và thời lượng thuyết trình; mỗi người nói bao lâu.
2. Định dạng: PDF hay PPTX; một file chung hay mỗi người một file rồi ghép (đặc tả yêu cầu nộp PDF/PPTX lên courses.uit.edu.vn).
3. Người trình bày từng phần theo bảng ở mục 2 (nhóm đã quy định ai làm phần nào thì làm slide phần đó).
4. Phần 4, 5: số của #47, #48 đã có trên main (PR #52), nội dung chi tiết ở mục 7. Còn chốt: slide 23 so S0 với S7, nhưng demo hiện so S0, S2, S5 và S7 chưa có kết luận.
5. Bảng term ablation tính trên nhãn trước phân xử (#70): chạy lại hay ghi chú trong slide.

## 5. Tình trạng nguồn số liệu (kiểm tra repo 21/12, cập nhật 22/12)

| Nội dung | Nguồn số liệu | Trạng thái |
|---|---|---|
| Cranfield toàn danh sách, slide 19 | [Kết quả S1–S4](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/experiments/results/w4_cranfield.md) và [phân tích](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/docs/report_cranfield_analysis.md) | #71 đã gộp vào #70 |
| UIT W2, slide 18 và 20 | [Nhãn và phương pháp](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/docs/report_evaluation_section.md) và [bảng sau phân xử](https://github.com/DoanQuocKien/LUMEN/blob/f697581cf65d17299d22de9870875b45f5cf6ffb/experiments/results/w4_dev_adjudicated.md) | #70, dev 50 câu |
| S7 OFF và ON, slide 18 và 20 | [Kết quả theo câu và kiểm định](../experiments/results/w4_s7_intent/report.md), [độ trễ](../experiments/results/w4_s7_intent/latency.tsv) và [cấu hình](paired_and_blind_evaluation.md#recorded-w2-run-on-2026-12-22) | #76, 50 câu dev W2 sau phân xử |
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

## 7. Chi tiết phần 4 và 5: Mô hình xếp hạng, chỉ mục và xử lý truy vấn (Kiên, 7 slide, khoảng 6 đến 7 phút)

Mục tiêu theo rubric: mục 3 so sánh 2 mô hình và 2 công thức xếp hạng (3,5 điểm); mục 4 so sánh inverted với positional và vét cạn với HNSW/IVF (3,5 điểm). Ví dụ lấy từ dữ liệu thật. Số tham khảo trong ngoặc vuông theo danh sách ở `docs/report_introduction.md`. Câu chữ trong slide do người trình bày tự viết lại bằng lời của mình.

### Slide 11. BM25: tài liệu và truy vấn là túi từ
- Biểu diễn: mỗi bài là một túi âm tiết đã bỏ dấu, chỉ giữ số lần xuất hiện, không giữ thứ tự. Truy vấn được xử lý giống hệt.
- Công thức từ đâu ra: mô hình 2-Poisson cho rằng trọng số của một từ phải tăng theo tần suất nhưng có giới hạn trên. BM25 là hàm đơn giản có đúng dạng đó [2] (chương mô hình xác suất của môn học).
- Công thức trên slide: `điểm(d, q) = Σ idf(t) · tf' / (k1 + tf')`, với `tf' = tf / (1 − b + b · độ dài / độ dài trung bình)`, `k1 = 1,2`, `b = 0,75`.
- Ba thành phần, mỗi thành phần một con số thật (corpus 857 bài):

| Thành phần | Ý nghĩa | Ví dụ |
|---|---|---|
| idf | Từ hiếm đáng giá hơn từ phổ biến | "bhyt" có trong 42 bài, idf 3,01; "co" có trong 747 bài, idf 0,14 |
| Bão hòa tf | Lặp thêm thì điểm tăng chậm dần | tf' = 1, 2, 5, 10 cho 0,455; 0,625; 0,806; 0,893 |
| Độ dài | Bài dài không được lợi chỉ vì dài | tệp đính kèm dài trung bình 1.808 âm tiết, tiêu đề chỉ 18,1 |

- Khác công thức trong bài giảng: nhóm bỏ hệ số `(k1 + 1)` ở tử số. Đây là hằng số nhân chung nên thứ tự xếp hạng không đổi.

### Slide 12. BM25F: một từ trong tiêu đề đáng giá hơn
- Vấn đề: tiêu đề bài đăng ngắn nhưng nói đúng chủ đề, còn tệp đính kèm rất dài và nhiều từ chung chung. Gộp tất cả thành một túi từ thì tiêu đề bị chìm.
- Cách làm [2]: chuẩn hóa độ dài riêng từng trường, nhân trọng số, cộng lại rồi mới bão hòa một lần: `tf' = Σ w_f · tf_f / (1 − b + b · len_f / avglen_f)`. Trọng số: tiêu đề 3, nội dung 1, tệp đính kèm 1.
- Vì sao bão hòa một lần trên tổng: nếu tính BM25 riêng từng trường rồi cộng, một từ lặp ở cả ba trường được tính điểm gần tối đa ba lần.
- Ví dụ thật, bài "Thông báo mua BHYT 2025 (đợt bổ sung - lần 2)": một lần xuất hiện ở tiêu đề đóng góp 4,52 vào tf', ở nội dung 1,41, ở tệp đính kèm 1,56.
- Kết quả (UIT W2, 50 câu dev, sau phân xử): cùng ba trường, tăng trọng số tiêu đề từ 1 lên 3 đưa nDCG@10 từ 0,4414 lên 0,4762, chênh lệch +0,0348, khoảng tin cậy 95% [+0,0158, +0,0568], p = 0,0005.
- So với S1 (0,3789), S2 cao hơn 0,0972 (p = 0,0123), nhưng S1 không có văn bản tệp đính kèm. Mức này gồm cả tác dụng của tệp đính kèm, không chỉ của trọng số.
- Chọn tham số: thử 48 cấu hình trên dev, cao nhất 0,542 so với 0,523 của mặc định (bảng dev cũ, không so trực tiếp với 0,4762). Mức tăng nhỏ và lấy từ chính tập dùng để chọn, nên nhóm giữ mặc định.
- Nguồn: `w4_title_weight.md`, `w4_dev_adjudicated.md`, `tune_s2_dev.json`.

### Slide 13. Dense bge-m3: so khớp theo nghĩa
- Biểu diễn: tiêu đề là một đoạn riêng, phần còn lại cắt thành cửa sổ 200 âm tiết, chồng 30. Mỗi đoạn và mỗi truy vấn thành một vectơ 1.024 chiều đã chuẩn hóa [4].
- Công thức: điểm đoạn là cosine giữa hai vectơ; điểm bài là điểm của đoạn cao nhất (MaxP). Lấy đoạn cao nhất vì câu trả lời thường nằm gọn trong một đoạn của tệp dài.

| | BM25F (S2) | Dense bge-m3 (S4) |
|---|---|---|
| Biểu diễn | Túi âm tiết, mỗi từ một chiều | Vectơ 1.024 chiều học từ dữ liệu |
| Khớp khi | Trùng từ | Gần nghĩa, không cần trùng từ |
| Giải thích điểm | Tách được theo từng từ | Chỉ có một số cosine |
| Điểm yếu dự kiến | Diễn đạt khác từ trong bài | Viết tắt, không dấu |

- Nhóm dùng mô hình có sẵn, không huấn luyện lại.

### Slide 14. Tính điểm từng bước và so sánh hai mô hình
- Truy vấn thật D021: "bhyt mua o que r co can nop minh chung ko". S2 xếp bài mua BHYT ở trên hạng 1 với tổng 8,799:

| Từ | Số bài chứa | idf | tf tiêu đề/nội dung/đính kèm | tf' | Điểm |
|---|---:|---:|---|---:|---:|
| bhyt | 42 | 3,01 | 1/10/10 | 34,21 | 2,903 |
| mua | 83 | 2,33 | 1/6/5 | 20,77 | 2,203 |
| nop | 144 | 1,78 | 0/5/5 | 14,84 | 1,648 |
| o | 417 | 0,72 | 0/6/4 | 14,69 | 0,666 |
| chung | 309 | 1,02 | 0/0/1 | 1,56 | 0,576 |
| can, minh, co | 569, 613, 747 | 0,41; 0,34; 0,14 | | | 0,804 |
| que, r, ko | 17, 139, 30 | | không có trong bài | 0 | 0 |

- Cách đọc: "bhyt" và "mua" góp 5,1 trong 8,8 điểm. Với S4, đoạn tốt nhất của bài này chỉ đạt cosine 0,449 và bài nằm ngoài hạng 100; hạng 1 là quy chế đào tạo của ĐHQG-HCM (0,579), không liên quan.
- Ca ngược lại, D009: "Em nhập sai bệnh viện khi đăng ký BHYT thì sửa ở đâu?" S4 đạt nDCG@10 0,972, S2 đạt 0,570.
- Hai ví dụ khớp với kết quả theo kiểu truy vấn (nDCG@10, W2 sau phân xử):

| Kiểu truy vấn | Số câu | S2 | S4 |
|---|---:|---:|---:|
| Từ khóa | 8 | 0,6356 | 0,5936 |
| Câu hỏi tự nhiên | 10 | 0,3735 | **0,6441** |
| Kiểu chat, không dấu | 10 | **0,5207** | 0,0774 |
| Theo thời gian | 9 | 0,6029 | 0,5746 |
| Nội dung trong tệp đính kèm | 6 | 0,7260 | 0,8828 |

- Nhận xét hiện tại: tính chung 50 câu, S2 0,4762 và S4 0,4486, p = 0,59464 nên chưa kết luận hệ nào tốt hơn. Hai mô hình mạnh ở những kiểu câu khác nhau, đó là lý do nhóm thử hợp nhất bằng RRF (S5) [5]. S5 chưa được đo lại trên bản nhãn này.
- Hạn chế: mỗi kiểu chỉ có 6 đến 10 câu và chưa kiểm định riêng. Hai ví dụ lấy từ thí nghiệm OCR 39 câu, là hai câu chênh lệch nhiều nhất, không đại diện cho trung bình.
- Nguồn: `w4_model_compare_main.md` (ví dụ), `w4_dev_adjudicated.md` (hai hàng số trung bình và bảng theo kiểu).

### Slide 15. Chỉ mục ngược tự cài và các bước xử lý truy vấn
- Cấu trúc: từ → danh sách bài → tần suất ở từng trường; kèm độ dài trường của mỗi bài và idf. Corpus có 263.618 cặp (từ, bài), dựng trong 4,3 giây.
- Vì sao cần: chỉ đọc danh sách của các từ trong truy vấn, không phải quét cả 857 bài.
- Bốn bước, chạy trên D021:
  1. Chuẩn hóa: NFC, chữ thường, bỏ dấu. Người gõ "chứng" hay "chung" đều ra "chung".
  2. Tách term: 11 âm tiết `bhyt mua o que r co can nop minh chung ko`.
  3. Tra danh sách: "bhyt" 42 bài, "mua" 83 bài, "co" 747 bài.
  4. Cộng điểm lần lượt theo từng từ (term-at-a-time), sắp xếp, lấy top k.
- Khác Boolean AND: bài thiếu "que", "r", "ko" vẫn được cộng điểm từ các từ còn lại và lên hạng 1. AND đòi đủ mọi từ nên loại bài này.
- Nguồn: `src/lumen/index/bm25.py`, `w4_index_compare_main.md`.

### Slide 16. So sánh chỉ mục: inverted với positional, vét cạn với HNSW/IVF
- Positional lưu thêm vị trí của từng lần xuất hiện nên trả lời được truy vấn cụm từ. Ví dụ thật "phúc khảo" (bản W2, sau khi bỏ dấu):

| Cách tìm | Số bài | Bài trả về |
|---|---:|---|
| AND "phuc" và "khao" | 55 | Có cả "Hỏi đáp về bệnh cúm mùa": "phuc" (trong "hồi phục") ở vị trí 1242, "khao" (trong "tài liệu tham khảo") ở 1447 |
| Cụm "phuc khao" | 9 | Thông báo xét học bổng HK 1 – NH 2026-2027: vị trí 1736 và 1737, liền nhau |

- Chi phí và chất lượng trên 15 cụm lấy theo quy tắc cố định:

| | Inverted | Positional |
|---|---:|---:|
| Số mục lưu | 263.618 | 2.107.918 |
| Dung lượng | 3,81 MB | 9,34 MB |
| Thời gian cho 15 cụm (trung vị) | 1,56 ms (AND) | 22,32 ms (cụm) |
| Precision, 8 cụm có kết quả | 0,038 | 0,229 |
| Recall trung bình | 0,750 | 0,061 |

- Đọc cẩn thận: precision trung bình của cụm cao hơn nhưng chỉ tốt hơn ở 3 cụm và kém hơn ở 5 cụm; trung bình bị kéo lên bởi D003 ("ho so tro") và D010 ("mua bhyt o").
- Vectơ: 14.285 đoạn × 1.024 chiều, 50 truy vấn, recall@10 so với vét cạn:

| Cách tìm | recall@10 | ms/truy vấn |
|---|---:|---:|
| Vét cạn | 1,000 | 5,513 |
| HNSW, M = 32, efSearch = 64 | 0,972 | 0,223 |
| HNSW, M = 32, efSearch = 128 | 0,988 | 0,357 |
| IVF, 478 cụm, nprobe = 8 | 0,756 | 0,096 |
| IVF, 478 cụm, nprobe = 32 | 0,940 | 0,239 |

- Nền ngắn: HNSW đi trên đồ thị láng giềng nhiều tầng [6]; IVF chia vectơ thành cụm và chỉ tìm trong vài cụm gần nhất. Cả hai đổi một phần recall lấy tốc độ, chỉnh bằng efSearch hoặc nprobe.
- Nguồn: `w4_index_compare_main.md`. Riêng ví dụ "phúc khảo" tính trên bản W2 bằng `PositionalIndex` với đủ ba trường.

### Slide 17. Nhận xét: chọn gì ở quy mô hiện tại

| Nhu cầu | Lựa chọn hiện tại | Lý do |
|---|---|---|
| Xếp hạng truy vấn thường | Inverted | Nhỏ, nhanh; đa số truy vấn không phải cụm cố định |
| Tên văn bản, số hiệu, cụm cố định | Positional, dùng bổ sung | Loại được bài chỉ trùng từ rời; đổi lại recall thấp |
| Tìm vectơ | Vét cạn | Kết quả chính xác, chỉ khoảng 5,5 ms mỗi truy vấn |
| Khi số đoạn tăng nhiều lần | HNSW | Trong các cấu hình đã đo, recall cao hơn IVF ở thời gian gần bằng nhau |

- Lập luận chính: HNSW nhanh hơn khoảng 25 lần, nhưng chỉ tiết kiệm khoảng 5 ms mỗi truy vấn và mất khoảng 3% kết quả top 10. Vét cạn tăng tuyến tính theo số đoạn, nên lựa chọn này cần xem lại nếu corpus lớn hơn nhiều.
- Hạn chế: thời gian đo trên một máy cá nhân, chỉ so tương đối; bài chưa chấm tính là không liên quan nên precision là cận dưới; 15 cụm là 3 âm tiết đầu của truy vấn, chưa phải cụm người dùng thật sự đặt trong ngoặc kép.
- Số đoạn: 14.285 là số đoạn trong thí nghiệm, gồm cả bài trùng. Corpus báo cáo ở slide 5 là 14.154 đoạn sau khi bỏ 27 bài trùng.

### Câu hỏi giảng viên có thể hỏi (nên chuẩn bị)
- Vì sao k1 = 1,2 và b = 0,75? (giá trị thường dùng; đã thử 48 cấu hình trên dev, tăng tối đa khoảng 0,02 nên giữ)
- S1 có phải BM25 gốc không? (cùng mã với S2, mọi trọng số bằng 1; vẫn chuẩn hóa độ dài riêng từng trường nên không giống hệt BM25 trên văn bản đã gộp)
- S2 hơn S4, sao nói chưa kết luận? (chênh 0,0275, khoảng tin cậy chứa 0, p = 0,59; S4 tốt hơn ở 19 câu, kém hơn ở 21, bằng nhau ở 10)
- Vì sao trên Cranfield LSI lại cao nhất? (corpus tiếng Anh, tóm tắt ngắn, khác hẳn bài đăng UIT; không suy từ bộ này sang bộ kia)
- Sao S4 kém với câu không dấu? (0,0774 trên 10 câu; nhóm đoán mô hình ít gặp kiểu viết này, chưa kiểm chứng riêng)
- Recall của cụm thấp vậy thì positional có ích gì? (cụm thử nghiệm là 3 âm tiết đầu câu nên ít khi liền nhau trong bài; với cụm cố định như "phúc khảo" thì lọc được 55 bài còn 9)

## 8. Tiếp theo
1. Điền `[VÍ DỤ THẬT]` ở slide 7 và 10 từ kết quả chạy lại.
2. Gửi dàn ý cho nhóm chốt phân công, thời lượng, định dạng (mục 4).
3. Sau khi chốt, làm slide chi tiết từng phần theo mục 3, 6 và 7.
