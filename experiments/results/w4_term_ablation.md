# W4-A2: So sánh cách chọn term (BM25 / BM25F, tập dev)

Lệnh tái chạy: `python -m lumen.eval.term_ablation`

## Dữ liệu và thiết lập

- docs.jsonl: 857 docs, sha256[:16]=4c30bd38009fef59
- qrels_dev.txt: 756 rows, sha256[:16]=293a6d1abbf8988e
- queries_dev.tsv: sha256[:16]=38f7a8aef53790bc
- code commit (base): a61456d
- pyvi: 0.1.1
- qrels urls not found in corpus: 0
- Chỉ đổi term; k1, b, trọng số trường lấy từ configs/default.yaml. S1 = title + body (boost 1); S2 = title 3, body 1, attachment 1.
- A = âm tiết bỏ dấu (mặc định), B = âm tiết giữ dấu, C = từ ghép pyvi giữ dấu, D = từ ghép pyvi bỏ dấu (thêm, để tách tác động của tách từ và bỏ dấu).
- Tính trên 39 truy vấn có tài liệu liên quan (trong 50 truy vấn dev, 50 có qrels). qrels do pooling cũ nên thiên lệch về các hệ đã đóng góp vào pool.

## Bảng chính (stop=False, giống systems.build)

| Hệ | Cấu hình | MAP | nDCG@10 | P@10 | R@10 | Từ điển | Term/doc | Build (s) |
|---|---|---|---|---|---|---|---|---|
| S1 | A fold | 0.4440 | 0.5091 | 0.2769 | 0.6226 | 7272 | 651.6 | 0.8 |
| S1 | B accent | 0.4083 | 0.4402 | 0.2282 | 0.5005 | 8909 | 651.6 | 0.6 |
| S1 | C word | 0.4013 | 0.4317 | 0.2308 | 0.5120 | 11807 | 488.8 | 11.6 |
| S1 | D word_fold | 0.4679 | 0.5140 | 0.2462 | 0.5870 | 10532 | 488.8 | 1.5 |
| S2 | A fold | 0.4578 | 0.5079 | 0.2154 | 0.5778 | 35397 | 2459.6 | 6.8 |
| S2 | B accent | 0.4195 | 0.4552 | 0.2154 | 0.5274 | 41653 | 2459.6 | 3.8 |
| S2 | C word | 0.4746 | 0.5081 | 0.2256 | 0.5549 | 47965 | 1898.1 | 614.6 |
| S2 | D word_fold | 0.4957 | 0.5509 | 0.2513 | 0.6527 | 41642 | 1898.1 | 3.4 |

## Phụ: stop=True (bỏ stopword đơn âm tiết)

| Hệ | Cấu hình | MAP | nDCG@10 | P@10 | R@10 | Từ điển | Term/doc | Build (s) |
|---|---|---|---|---|---|---|---|---|
| S1 | A fold | 0.4466 | 0.4953 | 0.2564 | 0.5940 | 7202 | 536.9 | 0.9 |
| S1 | B accent | 0.3686 | 0.3780 | 0.2154 | 0.4471 | 8839 | 576.0 | 0.7 |
| S1 | C word | 0.3884 | 0.4118 | 0.2231 | 0.4882 | 11738 | 419.2 | 0.1 |
| S1 | D word_fold | 0.4394 | 0.4913 | 0.2487 | 0.6044 | 10462 | 407.5 | 1.1 |
| S2 | A fold | 0.4527 | 0.4802 | 0.2154 | 0.5455 | 35324 | 2040.2 | 5.2 |
| S2 | B accent | 0.4136 | 0.4388 | 0.2179 | 0.5041 | 41579 | 2193.6 | 3.2 |
| S2 | C word | 0.4737 | 0.5168 | 0.2462 | 0.6158 | 47891 | 1649.4 | 0.5 |
| S2 | D word_fold | 0.5154 | 0.5762 | 0.2641 | 0.6826 | 41569 | 1590.8 | 3.6 |

Build (s) = thời gian dựng BM25F từ docs đã nạp (không gồm đọc docs.jsonl). Chi phí tách từ pyvi chỉ được tính ở dòng C stop=False (cache lạnh); D và các dòng stop=True dùng lại kết quả tách từ đã cache nên không gồm chi phí pyvi. S2 chậm hơn S1 nhiều vì pyvi phải tách cả văn bản đính kèm.

## Ý nghĩa thống kê (stop=False)

Bootstrap theo truy vấn (10000 lần, seed 20261209) cho hiệu số trung bình (trước − sau) và khoảng tin cậy 95%; thêm kiểm định hoán vị dấu và Wilcoxon. Không hiệu chỉnh đa so sánh (nhiều cặp, hệ, metric), nên một kết quả lẻ có ý nghĩa chỉ là gợi ý.

| So sánh | Metric | Hiệu số TB | CI95 | p hoán vị | p Wilcoxon | hơn/kém/hòa | CI loại 0? |
|---|---|---|---|---|---|---|---|
| S1 A-B | nDCG@10 | +0.0690 | [-0.0087, +0.1493] | 0.097 | 0.121 | 18/11/10 | khong |
| S1 A-B | MAP | +0.0357 | [-0.0276, +0.1003] | 0.283 | 0.362 | 16/15/8 | khong |
| S1 A-C | nDCG@10 | +0.0774 | [-0.0276, +0.1865] | 0.166 | 0.308 | 15/16/8 | khong |
| S1 A-C | MAP | +0.0427 | [-0.0425, +0.1307] | 0.340 | 0.432 | 16/17/6 | khong |
| S1 A-D | nDCG@10 | -0.0048 | [-0.1024, +0.0972] | 0.928 | 0.581 | 13/18/8 | khong |
| S1 A-D | MAP | -0.0239 | [-0.1064, +0.0603] | 0.583 | 0.339 | 12/21/6 | khong |
| S1 C-D | nDCG@10 | -0.0822 | [-0.1521, -0.0236] | 0.013 | 0.018 | 4/11/24 | co |
| S1 C-D | MAP | -0.0666 | [-0.1278, -0.0136] | 0.025 | 0.121 | 10/12/17 | co |
| S2 A-B | nDCG@10 | +0.0527 | [-0.0252, +0.1345] | 0.220 | 0.301 | 15/12/12 | khong |
| S2 A-B | MAP | +0.0382 | [-0.0267, +0.1082] | 0.299 | 0.436 | 17/17/5 | khong |
| S2 A-C | nDCG@10 | -0.0002 | [-0.1002, +0.1023] | 0.997 | 0.792 | 14/16/9 | khong |
| S2 A-C | MAP | -0.0168 | [-0.1044, +0.0714] | 0.725 | 0.723 | 17/17/5 | khong |
| S2 A-D | nDCG@10 | -0.0430 | [-0.1321, +0.0392] | 0.351 | 0.378 | 14/17/8 | khong |
| S2 A-D | MAP | -0.0379 | [-0.1203, +0.0417] | 0.389 | 0.293 | 15/19/5 | khong |
| S2 C-D | nDCG@10 | -0.0428 | [-0.1082, +0.0140] | 0.188 | 0.353 | 7/10/22 | khong |
| S2 C-D | MAP | -0.0211 | [-0.0578, +0.0156] | 0.281 | 0.121 | 9/15/15 | khong |

## Ý nghĩa thống kê (stop=True)

Bootstrap theo truy vấn (10000 lần, seed 20261209) cho hiệu số trung bình (trước − sau) và khoảng tin cậy 95%; thêm kiểm định hoán vị dấu và Wilcoxon. Không hiệu chỉnh đa so sánh (nhiều cặp, hệ, metric), nên một kết quả lẻ có ý nghĩa chỉ là gợi ý.

| So sánh | Metric | Hiệu số TB | CI95 | p hoán vị | p Wilcoxon | hơn/kém/hòa | CI loại 0? |
|---|---|---|---|---|---|---|---|
| S1 A-B | nDCG@10 | +0.1173 | [+0.0454, +0.1971] | 0.002 | 0.004 | 20/9/10 | co |
| S1 A-B | MAP | +0.0780 | [+0.0142, +0.1492] | 0.023 | 0.045 | 18/12/9 | co |
| S1 A-C | nDCG@10 | +0.0835 | [-0.0168, +0.1859] | 0.116 | 0.098 | 18/14/7 | khong |
| S1 A-C | MAP | +0.0582 | [-0.0294, +0.1473] | 0.203 | 0.201 | 18/15/6 | khong |
| S1 A-D | nDCG@10 | +0.0040 | [-0.0524, +0.0672] | 0.905 | 0.624 | 12/17/10 | khong |
| S1 A-D | MAP | +0.0071 | [-0.0424, +0.0608] | 0.792 | 0.692 | 12/19/8 | khong |
| S1 C-D | nDCG@10 | -0.0795 | [-0.1485, -0.0148] | 0.026 | 0.021 | 6/14/19 | co |
| S1 C-D | MAP | -0.0510 | [-0.1205, +0.0115] | 0.150 | 0.185 | 11/16/12 | khong |
| S2 A-B | nDCG@10 | +0.0414 | [-0.0500, +0.1277] | 0.389 | 0.367 | 14/12/13 | khong |
| S2 A-B | MAP | +0.0391 | [-0.0428, +0.1184] | 0.368 | 0.471 | 19/16/4 | khong |
| S2 A-C | nDCG@10 | -0.0367 | [-0.1522, +0.0747] | 0.545 | 0.572 | 14/19/6 | khong |
| S2 A-C | MAP | -0.0210 | [-0.1210, +0.0770] | 0.688 | 0.798 | 19/17/3 | khong |
| S2 A-D | nDCG@10 | -0.0960 | [-0.2035, -0.0002] | 0.074 | 0.169 | 14/20/5 | co |
| S2 A-D | MAP | -0.0626 | [-0.1625, +0.0287] | 0.214 | 0.636 | 17/19/3 | khong |
| S2 C-D | nDCG@10 | -0.0593 | [-0.1214, -0.0033] | 0.063 | 0.259 | 10/13/16 | co |
| S2 C-D | MAP | -0.0416 | [-0.0965, +0.0067] | 0.141 | 0.210 | 12/16/11 | khong |

## Phân nhóm A so với B theo cách gõ truy vấn (nDCG@10, stop=False)

| Nhóm | n | A | B | A − B | CI95 |
|---|---|---|---|---|---|
| S1 khong_dau | 9 | 0.5156 | 0.1356 | +0.3800 | [+0.2496, +0.5215] |
| S1 co_dau | 30 | 0.5072 | 0.5315 | -0.0244 | [-0.0855, +0.0368] |
| S2 khong_dau | 9 | 0.3912 | 0.0544 | +0.3368 | [+0.1380, +0.5291] |
| S2 co_dau | 30 | 0.5429 | 0.5755 | -0.0326 | [-0.0956, +0.0180] |

khong_dau = truy vấn không chứa ký tự có dấu nào (gõ tắt/thiếu dấu); co_dau = còn lại. Phân nhóm này chọn sau khi xem kết quả tổng, nên chỉ mang tính mô tả.

## Ba ví dụ thật từ dev (S1, stop=False; rank tính từ 1, `-` = ngoài top 100)

### 1. Bỏ dấu giúp khớp: D023 "nop don phuc khao o dau v" (gõ không dấu)

- Token A: `['nop', 'don', 'phuc', 'khao', 'o', 'dau', 'v']`
- Token B: `['nop', 'don', 'phuc', 'khao', 'o', 'dau', 'v']`
- Tài liệu top 1 của A: Một số quy trình dành cho sinh viên (liên quan: True)
- Tài liệu liên quan (grade 1): 07. Quyết định về việc ban hành Quy định tổ chức thi tập trung các môn học hệ ĐHCQ (`https://daa.uit.edu.vn/07-quyet-dinh-ve-viec-ban-hanh-quy-dinh-chuc-thi-tap-trung-cac-mon-hoc-he-dhcq`), rank A=- B=- C=- D=-
- Tài liệu liên quan (grade 2): Một số quy trình dành cho sinh viên (`https://daa.uit.edu.vn/mot-so-quy-trinh-danh-cho-sinh-vien`), rank A=1 B=- C=- D=8
  - văn bản gốc: "...thời gian đào tạo Phúc khảo điểm Cấp giấy..."
  - văn bản gốc: "...gian đào tạo Phúc khảo điểm Cấp giấy giới..."
- Giải thích: B giữ dấu nên token `phuc`, `khao` của truy vấn không khớp với `Phúc`, `khảo` trong tài liệu; A bỏ dấu cả hai phía nên khớp.

### 2. Bỏ dấu gây khớp nhầm: D014 "Sinh viên có thể xin giấy xác nhận để tạm hoãn nghĩa vụ quân sự ở đâu?"

- Token A: `['sinh', 'vien', 'co', 'the', 'xin', 'giay', 'xac', 'nhan', 'de', 'tam', 'hoan', 'nghia', 'vu', 'quan', 'su', 'o', 'dau']`
- Token B: `['sinh', 'viên', 'có', 'thể', 'xin', 'giấy', 'xác', 'nhận', 'để', 'tạm', 'hoãn', 'nghĩa', 'vụ', 'quân', 'sự', 'ở', 'đâu']`
- Rank tài liệu liên quan đầu tiên: A=3 B=1 C=1 D=1
- Tài liệu khớp sai: Cảnh báo về tình trạng SV bị kẻ gian lừa đảo, thao túng tâm lý (`https://ctsv.uit.edu.vn/bai-viet/canh-bao-ve-tinh-trang-sv-bi-ke-gian-lua-dao-thao-tung-tam-ly`), liên quan: False, rank A=2 B=12 C=15 D=23
  - gốc `tam`: "...lừa đảo, thao túng tâm lý Thân gửi các..."
  - gốc `tam`: "...viên bị thao túng tâm lý, kẻ gian cung..."
  - gốc `quan`: "...việc giả danh cơ quan chức năng và giả..."
  - gốc `quan`: "...1: Giả danh cơ quan chức năng đe dọa:..."
  - gốc `dau`: "..."giải quyết vấn đề". Dấu hiệu nhận biết: Cuộc..."
- Giải thích: sau khi bỏ dấu, `tâm`/`tạm`, `cơ quan`/`quân sự`, `Dấu`/`đâu` trùng token với truy vấn và đẩy tài liệu không liên quan lên rank 2 ở A (rank 12 ở B).

### 3. Âm tiết so với từ ghép

Cụm `học bổng khuyến khích học tập` (cụm minh họa, không phải truy vấn dev):
- A: `['hoc', 'bong', 'khuyen', 'khich', 'hoc', 'tap']`
- B: `['học', 'bổng', 'khuyến', 'khích', 'học', 'tập']`
- C: `['học_bổng', 'khuyến_khích', 'học_tập']`
- D: `['hoc_bong', 'khuyen_khich', 'hoc_tap']`

**D033 "thông báo điều chỉnh lịch sinh hoạt đầu khóa 2026"** — rank liên quan đầu tiên A=8 B=13 C=1 D=1
- Token A: `['thong', 'bao', 'dieu', 'chinh', 'lich', 'sinh', 'hoat', 'dau', 'khoa', '2026']`
- Token C: `['thông_báo', 'điều_chỉnh', 'lịch', 'sinh_hoạt', 'đầu', 'khóa', '2026']`
- Liên quan: Thông báo: Đợt Sinh hoạt Công dân Sinh viên Đầu khóa 2025 (`https://ctsv.uit.edu.vn/bai-viet/thong-bao-dot-sinh-hoat-cong-dan-sinh-vien-dau-khoa-2025`) rank A=8 B=16 C=4 D=1
- Liên quan: Thông báo hoạt động đón Tân sinh viên Khóa 2025 (`https://ctsv.uit.edu.vn/bai-viet/thong-bao-hoat-dong-don-tan-sinh-vien-khoa-2025`) rank A=14 B=17 C=6 D=8
- Liên quan: Thông báo về việc tham gia sinh hoạt đầu khoá và phát Thẻ sinh viên và Quà tặng cho sinh viên văn bằng 2 chính qui khóa 2026 (`https://ctsv.uit.edu.vn/bai-viet/thong-bao-ve-viec-tham-gia-sinh-hoat-dau-khoa-va-phat-sinh-vien-va-qua-tang-cho-sinh-vien`) rank A=12 B=13 C=1 D=2

**D016 "Làm sao kiểm tra học phần nào là tiên quyết của một môn?"** — rank liên quan đầu tiên A=1 B=1 C=4 D=11
- Token A: `['lam', 'sao', 'kiem', 'tra', 'hoc', 'phan', 'nao', 'la', 'tien', 'quyet', 'cua', 'mot', 'mon']`
- Token C: `['làm_sao', 'kiểm_tra', 'học_phần_nào', 'là', 'tiên_quyết', 'của', 'một', 'môn']`
- Liên quan: 01. Quyết định về việc ban hành Quy chế đào tạo theo học chế tín chỉ (`https://daa.uit.edu.vn/01-quyet-dinh-ve-viec-ban-hanh-quy-che-dao-tao-theo-hoc-che-tin-chi`) rank A=- B=- C=- D=-
- Liên quan: Bảng tóm tắt môn học (`https://daa.uit.edu.vn/content/bang-tom-tat-mon-hoc`) rank A=1 B=1 C=4 D=11
- Liên quan: Cử nhân ngành An toàn Thông tin (Áp dụng từ khóa 18 - 2023) (`https://daa.uit.edu.vn/content/cu-nhan-nganh-an-toan-thong-tin-ap-dung-tu-khoa-18-2023`) rank A=4 B=7 C=17 D=18

D033: tách từ ghép giúp. Bài sinh hoạt đầu khoá văn bằng 2 khóa 2026 đi từ rank 12 (A) lên 1 (C), điểm chủ yếu từ hai token `sinh_hoạt` và `đầu`. (Rank liên quan đầu tiên 8 ở A là của một tài liệu khác.) Ví dụ này yếu: cả ba tài liệu liên quan chỉ ở grade 1, hai trong số đó là của năm 2025 dù truy vấn hỏi 2026.

D016: tách từ ghép gây hại. pyvi tạo token sai `học_phần_nào` nên không khớp `học_phần` trong tài liệu (rank 1 xuống 4).

## Kết luận có giới hạn

- Mặc định hiện tại (A: âm tiết + bỏ dấu) cao hơn B (giữ dấu) ở mọi metric của cả S1 và S2 (nDCG@10 +0,069 và +0,053), nhưng với stop=False khoảng tin cậy 95% đều chứa 0 trên 39 truy vấn: **không có chênh lệch có ý nghĩa**. Chỉ S1 với stop=True cho A hơn B có ý nghĩa (nDCG@10 +0,117, CI [+0,045, +0,197]); đó là 1 trong nhiều phép so sánh không hiệu chỉnh đa so sánh, chỉ là gợi ý.
- A so với C (từ ghép pyvi giữ dấu): **không có chênh lệch có ý nghĩa** (S1 nDCG@10 +0,077, CI [−0,028, +0,187]; S2 −0,0002). C lại đắt hơn: từ điển lớn hơn (S1 11.807 so với 7.272; S2 47.965 so với 35.397) và build chậm hơn nhiều (S1 11,6 s so với 0,7 s; S2 614,6 s so với 4,7 s; thời gian máy dao động giữa các lần chạy, do pyvi tách cả đính kèm).
- D (từ ghép + bỏ dấu) không phân biệt được với A (S1 −0,005, S2 +0,043 nghiêng về D nhưng CI chứa 0). Với từ ghép, bỏ dấu (D) tốt hơn giữ dấu (C) có ý nghĩa ở S1 (+0,082, CI [+0,024, +0,152]) nhưng không ở S2.
- Phân nhóm cho thấy lợi thế của A so với B đến gần như hoàn toàn từ 9 truy vấn gõ không dấu (A − B = +0,380 ở S1, CI [+0,250, +0,522]; +0,337 ở S2), vì B không thể khớp truy vấn không dấu với văn bản có dấu. Trên 30 truy vấn có dấu, A hơi kém B (−0,024 ở S1, −0,033 ở S2) và CI chứa 0: bỏ dấu không cải thiện, cũng không làm hại có ý nghĩa, khi người dùng gõ đủ dấu (ví dụ 2 là cơ chế khớp nhầm có thể gây hại).
- Vì vậy bằng chứng ủng hộ giữ bỏ dấu như một biện pháp an toàn cho truy vấn thiếu dấu, nhưng không đủ để khẳng định tách âm tiết tốt hơn tách từ ghép; lý do chọn âm tiết vững hơn là chi phí và độ ổn định (pyvi có lỗi tách như `học_phần_nào`, chạy chậm, từ điển lớn hơn), không phải độ chính xác.
- Giới hạn: chỉ 39 truy vấn có tài liệu liên quan; qrels là nhãn nháp từ pooling top 10 của S0/S1/S2 trên snapshot cũ nên thiên lệch có lợi cho các hệ từ vựng và chưa được gán nhãn kép; không hiệu chỉnh đa so sánh; ví dụ 2 và 3 chọn từ per-query sau khi xem kết quả (minh họa cơ chế, không phải bằng chứng thống kê); không có truy vấn test được dùng.

