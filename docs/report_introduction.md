# Báo cáo, mục 1 "Giới thiệu" và danh sách tài liệu tham khảo (bản nháp, #49, phần của C)

> Nháp để nhóm sửa. Số liệu lấy từ `experiments/results/` và các mục khác của báo cáo; mỗi tài liệu tham khảo ghi rõ ai đã đối chiếu với nguồn nào.

## 1. Giới thiệu

Phòng Công tác Sinh viên (CTSV) và Phòng Đào tạo Đại học (ĐTĐH) của Trường Đại học Công nghệ Thông tin (UIT) đăng thông báo, quyết định, quy chế và biểu mẫu trên `ctsv.uit.edu.vn` và `daa.uit.edu.vn`. Sinh viên tìm bài cần thiết (học bổng học kỳ này, hạn nộp bảo hiểm y tế, quy định học vượt) qua ô tìm kiếm của trang, nhưng công cụ này có ba hạn chế.

1. **Tìm kiếm Boolean AND.** Trang chỉ trả về bài chứa *mọi* từ trong truy vấn, xếp theo ngày. Chỉ cần thêm một từ thừa ("em", "gì"), một lỗi gõ, hoặc viết không dấu, kết quả có thể rỗng; trong khảo sát ban đầu, "học bổng" cho kết quả còn "học bổng glao" thì không (`docs/decisions.md`). Trên bộ dev 50 truy vấn, hệ mô phỏng cách tìm này (S0) chỉ đạt nDCG@10 = 0,115.
2. **Nội dung nằm trong PDF scan.** Nhiều bài chỉ có một câu kèm tệp scan; những thông tin hữu ích (ai, việc gì, hạn nào, số quyết định) không tìm được. Trong corpus của chúng tôi, 80,4% tệp PDF đính kèm là bản scan (mục 3).
3. **Các thông báo lặp lại theo kỳ và theo số.** "Thông báo số 1, số 2…" của từng học kỳ có nội dung gần giống nhau; công cụ hiện tại không phân biệt đúng kỳ hay bài mới nhất.

**LUMEN** (Legal-University Multi-stage Evidence Navigation) là hệ truy hồi xếp hạng cho truy vấn tiếng Việt: trả về danh sách liên kết bài đã xếp hạng, kèm đoạn trích làm bằng chứng. Hệ được xây theo nhiều tầng để đo đóng góp của từng tầng: Boolean (S0), BM25 (S1), BM25F có trọng số theo trường (S2), LSI (S3), truy hồi dense bge-m3 (S4), hợp nhất RRF (S5), xếp hạng lại bằng cross-encoder (S6) và cộng điểm siêu dữ liệu và ý định (S7). Văn bản trong PDF scan được đưa vào chỉ mục bằng OCR (Tesseract, tiếng Việt).

**Phạm vi.** Chúng tôi đánh giá *truy hồi* (danh sách bài xếp hạng), không sinh câu trả lời; truy vấn gồm nhiều kiểu (từ khoá, câu hỏi tự nhiên, viết tắt không dấu, theo thời gian, hỏi nội dung trong tệp đính kèm, và câu không có đáp án). Số liệu báo cáo theo từng kiểu truy vấn, kèm khoảng tin cậy và kiểm định ý nghĩa thống kê; kết quả âm được báo cáo như một phát hiện.

**Đóng góp và kết quả chính.**
- Một corpus 857 bài của hai trang, có metadata, OCR và quy trình tái lập (mục 3).
- Đánh giá có kiểm soát: qrels theo pooling, kappa cho cặp chấm đôi, bootstrap và kiểm định hoán vị (mục 6). Chúng tôi cũng chạy cả bộ Cranfield chuẩn (1.400 tài liệu, 225 truy vấn) để so sánh với kết quả đã biết.
- Trên bộ dev, mọi hệ xếp hạng đều vượt xa S0; BM25F (S2, 0,523) và hợp nhất RRF (S5, 0,544) là tốt nhất, và hai hệ này không khác nhau có ý nghĩa thống kê. Khi độ phủ chấm của top 10 được làm đầy đủ, dense (S4) không còn kém S2 (chênh +0,030, khoảng tin cậy chứa 0). Cross-encoder (S6) và cộng điểm siêu dữ liệu/ý định (S7) *không* cải thiện trên corpus hiện có; chúng tôi giữ S5 làm cấu hình tốt nhất.
- So sánh hai cách chọn term, hai mô hình xếp hạng, chỉ mục ngược với chỉ mục vị trí, và tìm vét cạn với HNSW/IVF, đều với ví dụ từ dữ liệu thật (mục 2, 4, 5).

**Cấu trúc báo cáo.** Mục 2 chọn term; mục 3 dữ liệu; mục 4 mô hình xếp hạng; mục 5 chỉ mục và xử lý truy vấn; mục 6 thiết lập đánh giá và kết quả; mục 7 phân tích ca tốt và xấu; mục 8 cài đặt chương trình; phụ lục ghi việc dùng GenAI và cách tái lập.

## Tài liệu tham khảo

Trạng thái đối chiếu (ngày 18/12/2026): "C đã đối chiếu" nghĩa là C đã tra trang nguồn (arXiv, DOI, kho của ACM/IEEE hoặc trang tác giả) và thấy khớp tiêu đề, tác giả, nơi đăng; chưa có ai đọc lại từng trang của bài.

[1] C. D. Manning, P. Raghavan, H. Schütze. *Introduction to Information Retrieval*. Cambridge University Press, 2008. https://doi.org/10.1017/CBO9780511809071 *(do A ghi, chưa đối chiếu lại bởi C)*

[2] S. Robertson, H. Zaragoza. "The Probabilistic Relevance Framework: BM25 and Beyond". *Foundations and Trends in Information Retrieval*, 3(4), 333–389, 2009. https://doi.org/10.1561/1500000019 *(do A ghi, chưa đối chiếu lại bởi C)*

[3] S. Deerwester, S. Dumais, G. Furnas, T. Landauer, R. Harshman. "Indexing by Latent Semantic Analysis". *Journal of the American Society for Information Science*, 41(6), 391–407, 1990. *(C đã đối chiếu: Microsoft Research và RePEc)*

[4] G. V. Cormack, C. L. A. Clarke, S. Büttcher. "Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods". *Proceedings of SIGIR 2009*, tr. 758–759. https://doi.org/10.1145/1571941.1572114 *(C đã đối chiếu: ACM DOI, trang Waterloo, Google Research; đây là bài ngắn 2 trang)*

[5] J. Chen, S. Xiao, P. Zhang, K. Luo, D. Lian, Z. Liu. "M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation". arXiv:2402.03216, 2024. https://arxiv.org/abs/2402.03216 *(C đã đối chiếu: danh sách tác giả khớp; các bản v1–v3 đặt tên "BGE M3-Embedding: Multi-Lingual, …", bản sau đổi sang tên trên. Trong báo cáo gọi là bge-m3.)*

[6] Y. A. Malkov, D. A. Yashunin. "Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs". *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 42(4), 824–836, 2020. https://doi.org/10.1109/TPAMI.2018.2889473 *(C đã đối chiếu: tiêu đề, tác giả, arXiv:1603.09320; số tập và trang lấy từ bản sao định dạng IEEE và Wikipedia, chưa mở trang IEEE Xplore)*

Số thứ tự trong các mục khác của báo cáo (mục 3 dùng [1], [2], [4]) phải được đánh lại theo danh sách này khi ghép báo cáo.
