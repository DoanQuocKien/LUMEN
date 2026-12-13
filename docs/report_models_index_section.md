# Báo cáo, mục 4 "Mô hình" và mục 5 "Chỉ mục và xử lý truy vấn" (bản nháp, W4-3, phần của C)

> Nháp để nhóm sửa. Số liệu lấy từ `experiments/results/` (nêu rõ tệp). Các số trên ngữ liệu UIT trong PR #52 chạy trên corpus dựng nhanh (id theo URL, không OCR), **chưa** trên corpus OCR của main; phải chạy lại sau khi ánh xạ id, và số có thể đổi. Tài liệu tham khảo ở cuối còn phải đối chiếu với nguồn gốc trước khi nộp.

## 4. Mô hình xếp hạng

Hệ thống xây từ đơn giản đến phức tạp, mỗi tầng được đo trên cùng 50 truy vấn dev (`w2_dev_table.md`).

**S0, Boolean AND (mô phỏng tìm kiếm của trang).** Một bài khớp khi chứa mọi từ truy vấn; sắp xếp theo ngày. Không có thứ hạng theo độ liên quan, và chỉ một từ lạ làm cả kết quả rỗng. nDCG@10 = 0,115.

**S1, BM25 [1].** Với truy vấn q, điểm của bài d là tổng trên từ t của q:
score(d) = Σ idf(t) · tf·(k1+1) / (tf + k1·(1 − b + b·|d|/avgdl)), với idf(t) = ln(1 + (N − df + 0,5)/(df + 0,5)), k1 = 1,2, b = 0,75. Trường tiêu đề và thân bài được gộp thành một. nDCG@10 = 0,401.

**S2, BM25F [1].** Mỗi trường f (tiêu đề, thân bài, văn bản tệp đính kèm) có tần suất được chuẩn hoá độ dài riêng rồi cộng có trọng số w_f (tiêu đề 3, thân 1, đính kèm 1):
pseudo-tf = Σ_f w_f · tf_f / (1 − b + b·len_f/avglen_f); điểm = Σ_t idf(t) · pseudo-tf / (k1 + pseudo-tf).
Hàm bão hoà áp dụng một lần trên tổng, nên một từ lặp ở nhiều trường không được đếm quá mức. nDCG@10 = 0,523. Lưới 48 cấu hình (k1, b, trọng số tiêu đề) cho tối đa 0,542, chênh 0,02, nằm trong khoảng tin cậy (rộng khoảng 0,2) nên giữ tham số mặc định (`tune_s2_dev.json`).

**S3, LSI [2].** TF-IDF rồi SVD cắt còn 200 chiều; truy vấn được chiếu vào cùng không gian và xếp theo cosine. nDCG@10 = 0,265 nhưng Recall@100 = 0,726: LSI tìm được bài liên quan nhưng xếp chưa tốt ở đầu danh sách.

**S4, dense bge-m3 [4].** Mỗi bài được cắt thành đoạn (tiêu đề là một đoạn riêng, rồi các cửa sổ 200 âm tiết, chồng 30), mã hoá thành vectơ chuẩn hoá; truy vấn mã hoá cùng mô hình; điểm đoạn là cosine; điểm bài là điểm đoạn tốt nhất (MaxP). nDCG@10 = 0,363.

**S5, RRF [3].** Hợp nhất thứ hạng của S2 và S4: score(d) = Σ_s 1/(60 + rank_s(d)). Không cần chuẩn hoá thang điểm giữa hai hệ. nDCG@10 = 0,544, cao nhất, nhưng khác S2 không có ý nghĩa thống kê (khoảng tin cậy chồng nhau mạnh).

**S6 và S7 (kết quả âm).** Cross-encoder bge-reranker-v2-m3 ở độ sâu 50 không cải thiện (tốt nhất 0,545, p = 0,97), và cộng điểm siêu dữ liệu hay nhãn ý định không giúp trên corpus hiện tại (`w3_dev_experiments.md`, PR #37). Đây là kết quả báo cáo, không phải thiếu sót.

### 4.1 So sánh hai mô hình: BM25F và dense (mục 3 của rubric)

Trên 39 truy vấn dev có ít nhất một bài liên quan, nDCG@10 trung bình của S2 là 0,670 và của S4 là 0,465; S2 thắng 28 truy vấn, S4 thắng 9, hoà 2 (corpus dựng nhanh; `w4_model_compare.md`). Khoảng cách này một phần do pooling: qrels được gộp từ S0/S1/S2, và trên corpus OCR của main chỉ 49% top 10 của S2 được chấm (so với 97% ở đây), khi đó S2 là 0,508; chỉ tính các bài đã chấm thì hai hệ gần nhau (0,668 và 0,675). Vì vậy không kết luận dense yếu hơn.

Ví dụ từng bước (đủ từ, df, idf, tf từng trường, điểm từng từ) cho ba truy vấn chọn theo quy tắc cố định (thắng S2 nhiều nhất, thắng S4 nhiều nhất, cả hai yếu) nằm trong `w4_model_compare.md`. Ví dụ D032 "khi nào nộp minh chứng rèn luyện HK2 2025-2026": S2 xếp bài đúng hạng 1 nhờ các từ "rèn", "luyện", "hk2" xuất hiện ở tiêu đề và thân; S4 xếp bài đó hạng 12 vì vectơ gần hơn với thông báo nộp hồ sơ chế độ chính sách (cùng "HK2 năm học 2025-2026", nhưng khác nội dung). Ví dụ D005 (S4 thắng) cho thấy điều ngược lại: S2 bị kéo bởi tin hội thao có từ "đăng ký", còn S4 đưa quy chế đào tạo (có điều kiện học vượt) lên hạng 1.

Trên Cranfield chuẩn (225 truy vấn, `w4_cranfield.md`, PR #55): MAP của S1/S2/S3/S4 lần lượt 0,2746 / 0,2804 / 0,3262 / 0,2747. Ở đây LSI cao nhất; S2 và S4 không khác nhau có ý nghĩa (p = 0,65, `w4_cranfield_s2_s4.md`).

## 5. Chỉ mục và xử lý truy vấn

**Chỉ mục ngược** (`index/bm25.py`): từ → bài → tần suất theo trường, kèm độ dài trường; truy vấn duyệt danh sách của từng từ rồi cộng điểm (term-at-a-time). Corpus dựng nhanh có 140.741 cặp (từ, bài).

**Chỉ mục vị trí** (`index/positional.py`): từ → bài → danh sách vị trí; hỗ trợ truy vấn cụm (các từ liền kề, đúng thứ tự) và near/k (mọi từ trong cửa sổ k từ). Vị trí của tiêu đề và thân cách nhau 1000 nên cụm không vắt qua hai trường.

So sánh trên 15 cụm lấy theo quy tắc cố định (3 âm tiết nội dung đầu của 15 truy vấn dev đầu, `w4_index_compare.md`): chỉ mục vị trí lưu 1.066.908 vị trí so với 140.741 cặp, tệp pickle 4,60 MB so với 2,01 MB, thời gian dựng gần bằng nhau (2,36 s và 2,16 s). Truy vấn cụm cho 15 cụm mất khoảng 14 ms (trung vị) so với 1,4 ms cho AND. Về chất lượng, trong 8 cụm có kết quả, độ chính xác trung bình của cụm là 0,229 so với 0,050 của AND, nhưng cụm tốt hơn ở 3 truy vấn và kém hơn ở 5, nên trung bình bị chi phối bởi hai truy vấn (D003, D010); và độ phủ giảm vì cụm cắt ngắn không khớp liền kề trong đa số bài. Kết luận thận trọng: chỉ mục vị trí đáng giá cho truy vấn cụm cố định (số hiệu, tên văn bản), không đáng để thay chỉ mục ngược cho xếp hạng.

**Tìm vectơ gần đúng** (`w4_index_compare.md`, faiss 1.16.1, 7.429 đoạn × 1024 chiều, 50 truy vấn, recall@10 so với tìm vét cạn): vét cạn 9,0 ms/truy vấn; HNSW (M=32, efSearch=64) recall 0,976 ở 1,0 ms; IVF (nlist=344, nprobe=32) recall 0,966 ở 0,93 ms (thời gian đo trên máy cá nhân đang chạy việc khác, dao động giữa các lần chạy; so sánh tương đối, không tuyệt đối). Nhanh hơn khoảng 9 lần, nhưng ở quy mô này vét cạn vẫn chỉ vài ms mỗi truy vấn, nên giữ vét cạn chính xác; HNSW/IVF chỉ có lợi khi số đoạn lớn hơn nhiều.

**Chọn từ (term)** (mục 2, Hoàng, `w4_term_ablation.md`): âm tiết bỏ dấu là mặc định; so với giữ dấu hoặc ghép từ bằng pyvi không có khác biệt có ý nghĩa thống kê trên 39 truy vấn.

## Tài liệu tham khảo (phải đối chiếu từng mục với nguồn trước khi nộp)

1. S. Robertson, H. Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in Information Retrieval 3(4), 2009.
2. S. Deerwester, S. Dumais, G. Furnas, T. Landauer, R. Harshman. *Indexing by Latent Semantic Analysis.* JASIS 41(6), 1990.
3. G. Cormack, C. Clarke, S. Büttcher. *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods.* SIGIR 2009.
4. J. Chen et al. *BGE M3-Embedding: Multi-Lingual, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation.* arXiv:2402.03216, 2024.
5. Y. Malkov, D. Yashunin. *Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs.* IEEE TPAMI 42(4), 2020.
6. C. Manning, P. Raghavan, H. Schütze. *Introduction to Information Retrieval.* Cambridge University Press, 2008.
