# Báo cáo, chương "Cài đặt chương trình" (bản nháp, #49)

> Nháp để nhóm sửa. Mô tả mã trên nhánh `main` (commit `919ff4c`, 22/12/2026).

## 1. Tổng quan

Chương trình viết bằng Python, gồm gói `lumen` (thư mục `src/lumen/`), các script đánh số trong `scripts/` và cấu hình chung trong `configs/default.yaml`. Dữ liệu đi qua một chuỗi bước, mỗi bước ghi kết quả ra đĩa:

```
crawl  ->  parse  ->  OCR  ->  build corpus  ->  lập chỉ mục và truy hồi  ->  đánh giá
(HTML,     (posts.   (cache    (docs.jsonl,      (file run định dạng          (nDCG, MAP,
 tệp)       jsonl)    từng      passages.jsonl,    TREC)                        P@k, R@k)
                      trang)    dup_map.json)
```

Bước crawl cần mạng. Ngoài ra, mô hình dense `BAAI/bge-m3` và bộ Cranfield phải được tải về ở lần chạy đầu. Các bước xử lý sau crawl đọc từ cache nên chạy lại được mà không gọi lại website, và OCR đã chạy dở thì tiếp tục từ trang chưa làm.

## 2. Cấu trúc mô-đun

| Thư mục | Nhiệm vụ | Tệp chính |
|---|---|---|
| `crawl/` | Tải danh sách bài, trang bài và tệp đính kèm; chờ 10 giây giữa hai yêu cầu, cache mọi phản hồi | `http.py`, `listing.py`, `posts.py` |
| `parse/` | Lấy tiêu đề, ngày, nội dung, liên kết đính kèm; bỏ menu và chân trang | `html.py` |
| `ocr/` | Phân loại PDF (có lớp chữ, scan, hỗn hợp), OCR có cache theo trang, đọc ảnh, docx, xlsx | `detect.py`, `engines.py`, `attachments.py`, `bakeoff.py` |
| `meta/` | Trích số văn bản, ngày, năm học, học kỳ, loại văn bản bằng biểu thức chính quy | `extract.py` |
| `corpus/` | Ghép bài đã parse với văn bản OCR, đánh dấu bản trùng, thống kê | `build.py`, `posts.py`, `cache.py`, `stats.py` |
| `text/` | Chuẩn hoá tiếng Việt, chọn term, từ viết tắt, che thông tin cá nhân | `normalize.py`, `abbrev.py`, `pii.py`, `dates.py` |
| `index/` | Chỉ mục Boolean, BM25/BM25F, LSI, dense, chỉ mục có vị trí | `boolean.py`, `bm25.py`, `lsi.py`, `dense.py`, `positional.py` |
| `retrieve/` | Dựng các hệ S0-S7, gộp kết quả, xếp lại bằng cross-encoder, cộng điểm theo metadata | `systems.py`, `fusion.py`, `rerank.py`, `boost.py` |
| `classify/` | Phân loại chủ đề của truy vấn, cộng điểm cho bài cùng chủ đề | `intent.py` |
| `app/` | Giao diện demo Streamlit, đặt hai hệ cạnh nhau trên cùng truy vấn (S0, S2, S5, S7) | `demo.py` |
| `eval/` | Độ đo, kiểm định, gộp ứng viên để chấm, Cranfield, so sánh cách chọn term | `metrics.py`, `significance.py`, `pool.py`, `run.py`, `cranfield.py`, `term_ablation.py` |

## 3. Các hệ truy hồi

| Hệ | Mô tả | Cài đặt |
|---|---|---|
| S0 | Mô phỏng tìm kiếm của website: Boolean AND [1] không phân biệt dấu, xếp theo ngày (S0s: thêm bỏ stopword) | `index/boolean.py` |
| S1 | BM25 [2] trên tiêu đề và thân bài (trọng số 1) | `index/bm25.py` |
| S2 | BM25F [2]: tiêu đề 3, thân 1, đính kèm 1; k1 = 1,2; b = 0,75 | `index/bm25.py` |
| S3 | LSI [3]: TF-IDF rồi SVD rút còn 200 chiều | `index/lsi.py` |
| S4 | Dense: `BAAI/bge-m3` [4], đoạn 200 âm tiết chồng 30; điểm bài là điểm đoạn cao nhất (MaxP) | `index/dense.py` |
| S5 | Reciprocal Rank Fusion [5] của S2 và S4 (k = 60) | `retrieve/fusion.py` |
| S6 | Xếp lại 50 bài đầu của S5 bằng cross-encoder `BAAI/bge-reranker-v2-m3` | `retrieve/rerank.py` |
| S7 | S6 cộng điểm theo metadata và theo chủ đề truy vấn (trọng số 0,1, biên tối thiểu 0,3) | `retrieve/boost.py`, `classify/intent.py` |

Chỉ mục có vị trí và HNSW [6]/IVF chỉ dùng trong thí nghiệm so sánh chỉ mục (`scripts/index_compare.py`), không nằm trong các hệ trên. Trong demo, cross-encoder của S7 chạy ở half precision để giảm bộ nhớ GPU, nên thứ tự bài có thể lệch nhẹ so với các lượt chạy trong báo cáo.

## 4. Một số quyết định cài đặt

- **Chỉ mục ngược [1] tự viết.** `BM25F` lưu cho mỗi term danh sách tài liệu kèm tần suất theo từng trường; điểm tính theo pseudo-tf có chuẩn hoá độ dài riêng cho mỗi trường, theo công thức BM25F [2].
- **Chọn term là một tham số.** `normalize.terms(text, mode)` có bốn chế độ (âm tiết bỏ dấu, âm tiết giữ dấu, từ ghép giữ dấu, từ ghép bỏ dấu). Mặc định là âm tiết bỏ dấu; đổi chế độ không phải sửa chỉ mục.
- **Dense không cần thư viện ANN.** Corpus chỉ khoảng 14 nghìn đoạn nên tìm kiếm chính xác bằng một phép nhân ma trận NumPy, không cần chỉ mục xấp xỉ như HNSW [6]. Embedding được cache với khoá là hash của tên mô hình và toàn bộ văn bản các đoạn, nên đổi corpus thì cache cũ không bị dùng nhầm. Trên CPU, mã hoá lần đầu mất vài giờ.
- **Định danh ổn định.** `doc_id` là 12 ký tự đầu của SHA-1 của URL. Bản trùng vẫn nằm trong `docs.jsonl`, còn `dup_map.json` ánh xạ chúng về bản chính.
- **Che thông tin cá nhân trước khi lập chỉ mục.** `text/pii.py` che MSSV và xoá tên trong các dòng danh sách.
- **Cấu hình tập trung.** Tham số nằm trong `configs/default.yaml`; lệnh chạy hệ thống cho phép ghi đè bằng `--set a.b=giá_trị` và lưu cấu hình đã dùng vào tệp JSON cạnh file run.

## 5. Cách chạy

Cài đặt (Python 3, chạy ở thư mục gốc):

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
```

OCR cần thêm Tesseract với gói tiếng Việt (`vie`).

Dựng corpus (cần điền email liên hệ vào `crawl.user_agent` trong một bản cấu hình riêng, không commit):

```bash
python scripts/01_crawl_listing.py --config configs/default.yaml -v
python scripts/02_crawl_posts.py   --config configs/default.yaml -v
python scripts/03_parse.py         --config configs/default.yaml configs/daa.yaml
python scripts/04_ocr.py           --config configs/default.yaml configs/daa.yaml
python scripts/04b_ocr_attachments.py --config configs/default.yaml configs/daa.yaml
python scripts/05_build_corpus.py  --config configs/default.yaml configs/daa.yaml
python scripts/corpus_stats.py
```

Hai lệnh crawl chạy thêm một lần với `configs/daa.yaml` cho nguồn thứ hai.

Chạy một hệ và đánh giá:

```bash
python -m lumen.retrieve.systems --system S2 --queries data/eval/queries_dev.tsv
python -m lumen.eval.run --run experiments/runs/<tên_run>.trec --qrels <qrels_dùng_doc_id>
python -m lumen.eval.term_ablation      # so sánh cách chọn term
python scripts/load_cranfield.py        # xuất Cranfield chuẩn (tải về ở lần đầu)
```

**Lưu ý:** `data/eval/qrels_dev.txt` dùng đường dẫn URL làm khoá, còn corpus dùng `doc_id`. Đưa thẳng tệp này vào `lumen.eval.run` thì chương trình dừng và báo mã không khớp. `term_ablation` và các script so sánh mô hình, chỉ mục tự ánh xạ (`eval/corpus_map.py`). Kết quả chính dùng bản W2, trong đó corpus và nhãn (`data/eval/w2_dev_adjudicated/`) cùng dùng đường dẫn URL nên không cần ánh xạ.

## 6. Kiểm thử

Ngày 22/12/2026, với mã của `main` (commit `919ff4c`), `pytest` cho 214 test đạt, 2 test bỏ qua vì máy chạy chưa cài Tesseract và `pyvi`. Trong đó có phép đối chiếu độ đo với thư viện `ranx`; cần cài đủ `requirements.txt`. Test dùng dữ liệu nhỏ tự tạo, không cần mạng.

## 7. Giới hạn của phần cài đặt

- Chỉ mục được dựng lại trong bộ nhớ mỗi lần chạy, chưa lưu ra đĩa (trừ embedding).
- 31 tệp `.doc` nhị phân chưa trích được văn bản.
- Thời gian truy vấn của S7 mới đo một lượt cho mỗi cấu hình, không làm nóng máy (PR #76).

## Tài liệu tham khảo

[1] C. D. Manning, P. Raghavan, H. Schütze. *Introduction to Information Retrieval*. Cambridge University Press, 2008. https://doi.org/10.1017/CBO9780511809071

[2] S. Robertson, H. Zaragoza. "The Probabilistic Relevance Framework: BM25 and Beyond". *Foundations and Trends in Information Retrieval*, 3(4), 333–389, 2009. https://doi.org/10.1561/1500000019

[3] S. Deerwester, S. T. Dumais, G. W. Furnas, T. K. Landauer, R. Harshman. "Indexing by latent semantic analysis". *Journal of the American Society for Information Science*, 41(6), 391–407, 1990. https://doi.org/10.1002/(SICI)1097-4571(199009)41:6%3C391::AID-ASI1%3E3.0.CO;2-9

[4] J. Chen, S. Xiao, P. Zhang, K. Luo, D. Lian, Z. Liu. "M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation". arXiv:2402.03216, 2024. https://arxiv.org/abs/2402.03216

[5] G. V. Cormack, C. L. A. Clarke, S. Buettcher. "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods". *Proceedings of SIGIR 2009*, 758–759. https://doi.org/10.1145/1571941.1572114

[6] Y. A. Malkov, D. A. Yashunin. "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs". *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 42(4), 824–836, 2020. https://doi.org/10.1109/TPAMI.2018.2889473
