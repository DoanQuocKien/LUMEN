# Báo cáo, mục 4 "Mô hình" và mục 5 "Chỉ mục và xử lý truy vấn" (bản nháp, W4-3, phần của C)

> Mục 4 và 4.1 dùng [kết quả W2 sau phân xử](../experiments/results/w4_dev_adjudicated.md) cho S0, S1, S2 và S4. Các số liệu thăm dò trên nhãn cũ và thí nghiệm OCR 39 truy vấn được trình bày riêng. Xem [tài liệu tham khảo](report_introduction.md).

## 4. Mô hình xếp hạng

Bốn hệ được so sánh trên cùng 50 truy vấn dev W2 và 1.135 cặp đã chấm. Nhóm tính nDCG@10 cho từng truy vấn rồi lấy trung bình, kể cả khi danh sách rỗng. Các lần chạy S3, S5 và S6 trước đây chưa được đánh giá lại trên bộ nhãn này.

**S0, Boolean AND (mô phỏng tìm kiếm của trang).** Một bài khớp khi chứa mọi từ truy vấn; sắp xếp theo ngày. Không có thứ hạng theo độ liên quan, và chỉ một từ lạ làm cả kết quả rỗng. nDCG@10 = 0,0986.

**S1, BM25 [2].** Cài đặt dùng chung mã với S2 nhưng mọi trọng số trường bằng 1 (`systems.py`, title = body = 1). Mỗi trường được chuẩn hoá độ dài riêng, các đóng góp được cộng lại rồi bão hoà một lần (cùng công thức pseudo-tf của S2 bên dưới, với w_f = 1 và không có hệ số k1+1 ở tử số; hằng số này không đổi thứ tự xếp hạng). Cách này không giống hệt BM25 cổ điển trên văn bản đã gộp trường, vì chuẩn hoá từng trường trước khi gộp có thể đổi thứ tự. k1 = 1,2, b = 0,75, idf(t) = ln(1 + (N − df + 0,5)/(df + 0,5)). nDCG@10 = 0,3789.

**S2, BM25F [2].** Mỗi trường f (tiêu đề, thân bài, văn bản tệp đính kèm) có tần suất được chuẩn hoá độ dài riêng rồi cộng có trọng số w_f (tiêu đề 3, thân 1, đính kèm 1):
pseudo-tf = Σ_f w_f · tf_f / (1 − b + b·len_f/avglen_f); điểm = Σ_t idf(t) · pseudo-tf / (k1 + pseudo-tf).
Hàm bão hoà áp dụng một lần trên tổng, nên một từ lặp ở nhiều trường không được đếm quá mức. nDCG@10 = 0,4762. Trong lần dò 48 cấu hình trên bộ dev cũ, cấu hình dẫn đầu đạt 0,542 và cấu hình mặc định đạt 0,523 (`tune_s2_dev.json`). Nhóm giữ mặc định vì điểm cao nhất được đo ngay trên tập dùng để chọn tham số.

**S3, LSI [3].** TF-IDF rồi SVD cắt còn 200 chiều; truy vấn được chiếu vào cùng không gian và xếp theo cosine. Trên bộ dev cũ, S3 đạt nDCG@10 = 0,265 và Recall@100 = 0,726 (`w2_dev_table.md`).

**S4, dense bge-m3 [4].** Mỗi bài được cắt thành đoạn (tiêu đề là một đoạn riêng, rồi các cửa sổ 200 âm tiết, chồng 30), mã hoá thành vectơ chuẩn hoá; truy vấn mã hoá cùng mô hình; điểm đoạn là cosine; điểm bài là điểm đoạn tốt nhất (MaxP). nDCG@10 = 0,4486.

**S5, RRF [5].** Hợp nhất thứ hạng của S2 và S4: score(d) = Σ_s 1/(60 + rank_s(d)). Không cần chuẩn hoá thang điểm giữa hai hệ. Trong bảng dev sơ bộ, S5 đạt nDCG@10 = 0,544. Nhóm giữ S5 làm cấu hình demo tạm thời. Chưa có kiểm định ghép cặp S5 với S2 trên đúng các bảng xếp hạng đó.

**S6 và S7.** Cross-encoder bge-reranker-v2-m3 ở độ sâu 50 chưa cho thấy cải thiện trên bảng dev sơ bộ (tốt nhất 0,545, p = 0,97, `w3_dev_experiments.md`, PR #37). Trong [thí nghiệm S7 trên 50 câu dev sau phân xử](../experiments/results/w4_s7_intent/report.md), nhóm giữ nguyên S6 và điểm siêu dữ liệu. Khi nhãn dự đoán khác `khac` và biên điểm đạt ít nhất 0,3, S7 cộng 0,1 cho bài trùng nhãn trong 50 ứng viên đầu. Thứ tự top 10 thay đổi ở 9 câu. nDCG@10 tăng từ 0,4764 lên 0,4836 (p = 0,18268). Thí nghiệm này chỉ đo tác động của Intent Boost.

### 4.1 So sánh hai mô hình: BM25F và dense (mục 3 của rubric)

Trên các bảng xếp hạng W2 cố định (50 truy vấn dev, `report_evaluation_section.md`), nDCG@10 của S2 là 0,4762 và của S4 là 0,4486 với 1.135 cặp đã phân xử (`w4_dev_adjudicated.md`, PR #70). Hiệu S4 − S2 = −0,0275, khoảng tin cậy 95% bootstrap cặp [−0,1257; +0,0724], p = 0,59464. Khoảng chứa 0 nên chưa kết luận hệ nào tốt hơn. S4 cao hơn ở câu hỏi tự nhiên (0,6441 so với 0,3735, 10 câu), S2 cao hơn ở câu kiểu chat không dấu (0,5207 so với 0,0774, 10 câu); mỗi kiểu ít câu và chưa kiểm định riêng. Trước khi mở rộng phán xét, thứ tự của hai hệ phụ thuộc mạnh vào độ phủ chấm (S4 chỉ có 128/500 bài top 10 được chấm), nên không dùng các số cũ. Đánh giá này không phải là thí nghiệm OCR: thí nghiệm OCR (corpus main 857 bài, 27 bài trùng tính một lần, 39 truy vấn có ít nhất một bài liên quan, ánh xạ id và bộ phán xét khác) cho S2 0,508, S4 0,435 (S2 thắng 20, S4 thắng 13, hoà 6; `w4_model_compare_main.md`, độ phủ chấm 49,0% và 29,5%). Hai đánh giá khác corpus, ánh xạ id, loại trùng, tập truy vấn và phán xét, nên không dùng khoảng cách giữa chúng để suy ra riêng ảnh hưởng của pooling.

Ví dụ từng bước (đủ từ, df, idf, tf từng trường, điểm từng từ) cho ba truy vấn chọn theo quy tắc cố định (thắng S2 nhiều nhất, thắng S4 nhiều nhất, cả hai yếu) nằm trong `w4_model_compare_main.md`: D021 "bhyt mua o que r co can nop minh chung ko" (S2 thắng; S2 xếp thông báo mua BHYT đúng hạng 1 nhờ các từ hiếm "bhyt", "minh chung", còn S4 đặt Quy chế đào tạo ĐHQG-HCM lên đầu, bài đúng ở hạng >100); D009 "Em nhập sai bệnh viện khi đăng ký BHYT thì sửa ở đâu?" (S4 thắng, 0,972 so với 0,570: câu hỏi tự nhiên, ít từ trùng chính xác); D014 về giấy xác nhận tạm hoãn nghĩa vụ quân sự (cả hai 0: bài liên quan ở hạng 66 và 54, từ vựng không khớp và có thể thiếu dữ liệu).

Trên [Cranfield chuẩn](../experiments/results/w4_cranfield.md), MAP của S1, S2, S3 và S4 lần lượt là 0,2746, 0,2804, 0,3262 và 0,2747. S3 xếp hạng tốt nhất theo MAP. Nhóm tính cả bốn chỉ số MAP, P, R và F1 trên toàn bộ danh sách thực trả cho từng truy vấn rồi lấy trung bình trên 225 truy vấn.

## 5. Chỉ mục và xử lý truy vấn

**Chỉ mục ngược** (`index/bm25.py`): từ → bài → tần suất theo trường, kèm độ dài trường; truy vấn duyệt danh sách của từng từ rồi cộng điểm (term-at-a-time). Corpus OCR của main có 263.618 cặp (từ, bài).

**Chỉ mục vị trí** (`index/positional.py`): từ → bài → danh sách vị trí; hỗ trợ truy vấn cụm (các từ liền kề, đúng thứ tự) và near/k (mọi từ trong cửa sổ k từ). Vị trí của tiêu đề và thân cách nhau 1000 nên cụm không vắt qua hai trường.

So sánh trên 15 cụm lấy theo quy tắc cố định (3 âm tiết nội dung đầu của 15 truy vấn dev đầu, `w4_index_compare_main.md`, corpus OCR của main): chỉ mục vị trí lưu 2.107.918 vị trí so với 263.618 cặp, tệp pickle 9,34 MB so với 3,81 MB, thời gian dựng gần bằng nhau (4,33 s và 4,31 s). Truy vấn cụm cho 15 cụm mất khoảng 22 ms (trung vị) so với 1,6 ms cho AND. Về chất lượng, trong 8 cụm có kết quả, độ chính xác trung bình của cụm là 0,229 so với 0,038 của AND, nhưng cụm tốt hơn ở 3 truy vấn và kém hơn ở 5, nên trung bình bị chi phối bởi hai truy vấn (D003, D010); độ phủ giảm vì cụm cắt ngắn không khớp liền kề trong đa số bài (phrase recall 0,061 so với AND 0,750). Kết quả giống hệt trên corpus dựng nhanh (3 tốt hơn, 5 kém hơn). Đây là cận dưới vì tài liệu chưa chấm tính là không liên quan. Kết luận thận trọng: chỉ mục vị trí đáng giá cho truy vấn cụm cố định (số hiệu, tên văn bản), không đáng để thay chỉ mục ngược cho xếp hạng.

**Tìm vectơ gần đúng** (HNSW [6]; `w4_index_compare_main.md`, faiss 1.16.0, 14.285 đoạn × 1024 chiều, 50 truy vấn, recall@10 so với tìm vét cạn): vét cạn 5,5 ms/truy vấn; HNSW (M=32, efSearch=64) recall 0,972 ở 0,22 ms; IVF (nlist=478, nprobe=32) recall 0,940 ở 0,24 ms (thời gian đo trên máy cá nhân, dao động giữa các lần chạy; so sánh tương đối). Nhanh hơn khoảng 20 lần, nhưng ở quy mô này vét cạn vẫn chỉ vài ms mỗi truy vấn, nên giữ vét cạn chính xác; HNSW/IVF chỉ cần khi số đoạn lớn hơn nhiều.

**Chọn từ (term)** (mục 2, Hoàng, `w4_term_ablation.md`): âm tiết bỏ dấu là mặc định; so với giữ dấu hoặc ghép từ bằng pyvi không có khác biệt có ý nghĩa thống kê trên 39 truy vấn.

## Tài liệu tham khảo

Xem danh sách đã đối chiếu trong `docs/report_introduction.md`: [1] Manning và cộng sự, [2] BM25/BM25F, [3] LSI, [4] bge-m3 (M3-Embedding), [5] RRF, [6] HNSW.
