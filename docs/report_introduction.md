# Báo cáo, mục 1 "Giới thiệu" và danh sách tài liệu tham khảo (bản nháp, #49, phần của C)

> Nháp để nhóm sửa. Số liệu lấy từ `experiments/results/` và các mục khác của báo cáo; mỗi tài liệu tham khảo ghi rõ ai đã đối chiếu với nguồn nào.

## 1. Giới thiệu

Phòng Công tác Sinh viên (CTSV) và Phòng Đào tạo Đại học (ĐTĐH) của Trường Đại học Công nghệ Thông tin (UIT) đăng thông báo, quyết định, quy chế và biểu mẫu trên `ctsv.uit.edu.vn` và `daa.uit.edu.vn`. Sinh viên tìm bài cần thiết (học bổng học kỳ này, hạn nộp bảo hiểm y tế, quy định học vượt) qua ô tìm kiếm của trang, nhưng công cụ này có ba hạn chế.

1. **Tìm kiếm Boolean AND.** Trang gần như chỉ trả về bài chứa *mọi* từ trong truy vấn, và thứ tự kết quả không theo ngày đăng (`docs/s0_site_check.md`). Gõ không dấu vẫn tìm được, nhưng chỉ cần thêm một từ thừa ("em", "gì") hoặc một lỗi gõ, kết quả có thể rỗng; trong khảo sát ban đầu, "học bổng" cho kết quả còn "học bổng glao" thì không (`docs/decisions.md`). Trên 50 truy vấn dev W2 sau phân xử, hệ mô phỏng cách tìm này (S0) chỉ đạt nDCG@10 = 0,0986.
2. **Nội dung nằm trong PDF scan.** Nhiều bài chỉ có một câu kèm tệp scan; những thông tin hữu ích (ai, việc gì, hạn nào, số quyết định) không tìm được. Trong corpus của chúng tôi, 80,4% tệp PDF đính kèm là bản scan (mục 3).
3. **Các thông báo lặp lại theo kỳ và theo số.** "Thông báo số 1, số 2…" của từng học kỳ có nội dung gần giống nhau; công cụ hiện tại không phân biệt đúng kỳ hay bài mới nhất.

**LUMEN** (Legal-University Multi-stage Evidence Navigation) là hệ truy hồi xếp hạng cho truy vấn tiếng Việt: trả về danh sách liên kết bài đã xếp hạng, kèm đoạn trích làm bằng chứng. Hệ được xây theo nhiều tầng để đo đóng góp của từng tầng: Boolean (S0), BM25 (S1), BM25F có trọng số theo trường (S2), LSI (S3), truy hồi dense bge-m3 (S4), hợp nhất RRF (S5), xếp hạng lại bằng cross-encoder (S6) và cộng điểm siêu dữ liệu và ý định (S7). Văn bản trong PDF scan được đưa vào chỉ mục bằng OCR (Tesseract, tiếng Việt).

**Phạm vi.** Chúng tôi đánh giá *truy hồi* (danh sách bài xếp hạng), không sinh câu trả lời; truy vấn gồm nhiều kiểu (từ khoá, câu hỏi tự nhiên, viết tắt không dấu, theo thời gian, hỏi nội dung trong tệp đính kèm, và câu không có đáp án). Số liệu báo cáo theo từng kiểu truy vấn, kèm khoảng tin cậy và kiểm định ý nghĩa thống kê; kết quả âm được báo cáo như một phát hiện.

**Đóng góp và kết quả chính.**
- Một corpus 857 bài của hai trang, có metadata, OCR và quy trình tái lập (mục 3).
- Nhóm gộp kết quả để chấm theo cặp truy vấn và bài đăng. Trong 240 cặp chấm lần hai (#58), 3 cặp chưa có điểm trước phân xử. Nhóm chấm tay khớp 18/26 cặp (κ = 0,538). Hệ số κ gộp 0,703 trên 237 cặp gồm 173 điểm 0 do AI đề xuất chưa được kiểm chứng ở lượt hai. Cách sắp phiếu có thể làm lộ điểm gợi ý nên các hệ số này chỉ có giá trị mô tả. Trên Cranfield chuẩn, nhóm báo cáo MAP, P, R và F1 trên toàn bộ danh sách trả về cho 225 truy vấn và 1.400 tài liệu.
- Trên [50 truy vấn dev W2 sau phân xử](../experiments/results/w4_dev_adjudicated.md), nhóm dùng 1.135 cặp đã chấm. nDCG@10 của S0, S1, S2 và S4 lần lượt là 0,0986, 0,3789, 0,4762 và 0,4486. Chênh lệch giữa S2 và S4 chưa có ý nghĩa thống kê (p = 0,59464). Thí nghiệm OCR dùng 39 truy vấn và bộ nhãn riêng. Trên cùng bộ nhãn, [S5 đạt 0,5443](../experiments/results/w4_dev_s3_s5_s6.md), cao nhất trong các hệ: hơn S4 có ý nghĩa thống kê (p = 0,00370), so với S2 thì chưa (p = 0,05639). Trên cùng 50 câu dev, [Intent Boost trong S7](../experiments/results/w4_s7_intent/report.md) nâng nDCG@10 từ 0,4764 lên 0,4836. Chênh lệch chưa có ý nghĩa thống kê (p = 0,18268).
- So sánh hai cách chọn term, hai mô hình xếp hạng, chỉ mục ngược với chỉ mục vị trí, và tìm vét cạn với HNSW/IVF, đều với ví dụ từ dữ liệu thật (mục 2, 4, 5).

**Cấu trúc báo cáo.** Mục 2 chọn term; mục 3 dữ liệu; mục 4 mô hình xếp hạng; mục 5 chỉ mục và xử lý truy vấn; mục 6 thiết lập đánh giá và kết quả; mục 7 phân tích ca tốt và xấu; mục 8 cài đặt chương trình; phụ lục ghi việc dùng GenAI và cách tái lập.

## Tài liệu tham khảo

[1] C. D. Manning, P. Raghavan, H. Schütze. *Introduction to Information Retrieval*. Cambridge University Press, 2008. https://doi.org/10.1017/CBO9780511809071

[2] S. Robertson, H. Zaragoza. "The Probabilistic Relevance Framework: BM25 and Beyond". *Foundations and Trends in Information Retrieval*, 3(4), 333–389, 2009. https://doi.org/10.1561/1500000019

[3] S. Deerwester, S. Dumais, G. Furnas, T. Landauer, R. Harshman. "Indexing by Latent Semantic Analysis". *Journal of the American Society for Information Science*, 41(6), 391–407, 1990.

[4] J. Chen, S. Xiao, P. Zhang, K. Luo, D. Lian, Z. Liu. "M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation". arXiv:2402.03216, 2024 (bản v5; các bản v1–v3 mang tên "BGE M3-Embedding: Multi-Lingual, ..."). https://arxiv.org/abs/2402.03216

[5] G. V. Cormack, C. L. A. Clarke, S. Büttcher. "Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods". *Proceedings of SIGIR 2009*, tr. 758–759. https://doi.org/10.1145/1571941.1572114

[6] Y. A. Malkov, D. A. Yashunin. "Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs". *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 42(4), 824–836, 2020. https://doi.org/10.1109/TPAMI.2018.2889473

## Ghi chú đối chiếu (ngoài danh sách tham khảo, không đưa vào báo cáo nộp)

Ngày 18/12/2026, [1]–[6] đã được đối chiếu tiêu đề, tác giả, nơi đăng với ACM/arXiv/RePEc/Microsoft Research (và, theo #67, bản ghi thư mục của [1], [2] đã được Bảo kiểm tra). Số tập và số trang của [6] lấy từ bản sao định dạng IEEE, chưa mở IEEE Xplore. Chưa ai đọc lại từng trang của các bài. Thứ tự [4] M3 và [5] RRF khớp chương Cài đặt và chương Dữ liệu.
