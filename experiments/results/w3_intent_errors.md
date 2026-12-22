# Phân tích lỗi Intent trên tiêu đề W2

**Ưu tiên xem lại cách gán nhãn hoạt động.** Trong 59 lỗi, 46 lỗi liên quan đến `khac`. Có 37 tiêu đề thuộc lớp cụ thể bị đưa vào `khac` và 9 tiêu đề đi chiều ngược lại. Mô hình dự đoán `khac` 78 lần, trong khi phiếu có 50. Riêng `hoat_dong` bị đưa vào `khac` 21 lần, chỉ nhận đúng 22/46 tiêu đề (recall 47,83%).

## Đối chiếu quy tắc với LinearSVC

Từ 857 bài, tách 300 [tiêu đề đã duyệt](../../data/eval/intent_titles_review.tsv) và loại thêm 9 bài trùng tiêu đề sau chuẩn hóa. Mô hình học từ 548 tiêu đề do [bộ quy tắc](../../src/lumen/classify/intent.py) gán nhãn. Nhãn đầu tiên khớp được chọn, mặc định là `khac`. TF-IDF dùng từ đơn và cụm hai từ. [Kết quả theo lớp](w3_intent_evaluation.md) cho accuracy 80,33% và macro F1 0,8465.

| So với nhãn đã duyệt | Mô hình đúng | Mô hình sai | Tổng |
|---|---:|---:|---:|
| Quy tắc đúng | 233 | 10 | 243 |
| Quy tắc sai | 8 | 49 | 57 |
| Tổng | 241 | 59 | 300 |

Trong 49 trường hợp cả hai cùng sai, 48 trường hợp trùng nhãn sai. Điều này phù hợp với việc mô hình học lại sai lệch từ nhãn huấn luyện. Người duyệt đã thấy nhãn gợi ý, nên chênh lệch 243 và 241 không đủ để chọn phương pháp cho truy vấn ngắn. Các số dòng dưới đây tính dòng tiêu đề TSV là 1.

| Hiện tượng | Dòng trong phiếu | Bằng chứng và việc nên thử |
|---|---|---|
| WeTalk → `khac` | 16, 24, 54, 151, 190, 254, 292 | Cả 9 tiêu đề chứa `wetalk` trong tập huấn luyện đều được gán `khac`. Cả 7 tiêu đề đã duyệt đều là `hoat_dong`. Thử nhận diện tên chuỗi sự kiện và kiểm tra thêm các buổi tư vấn. |
| Khảo sát, cảnh báo → `hoat_dong` | 10, 139 và 9, 140, 275 | Hai tiêu đề huấn luyện có `hoat dong giang day` đều bị quy tắc xếp vào hoạt động. Từ `lua dao` xuất hiện ở cả cảnh báo và sự kiện. Sáu tiêu đề đã duyệt chứa cụm này chia thành 4 `khac` và 2 `hoat_dong`. Cần phân biệt thông báo cảnh báo, khảo sát với lời mời tham dự. |
| `chuong_trinh` → `quy_che` | 41, 94, 129, 178, 227 | Bốn dòng đầu khớp “quy định” nhưng thiếu dấu hiệu chương trình được quy tắc nhận biết. Ở dòng 227 quy tắc đúng, mô hình vẫn chọn sai với margin 1,38. Cần thống nhất ưu tiên chủ đề hay loại văn bản trước khi sửa. |
| `thi_dang_ky` → `khac` | 71, 93, 204, 236 và 119 | Bốn dòng về coi thi, một dòng về thi tiếng Anh đầu vào. Tập học chỉ có một tiêu đề chứa `coi thi` với nhãn `quy_che`, không có cụm `thi tieng anh dau vao`. Rà lại phạm vi lớp trước khi mở rộng từ khóa. |
| Tư vấn → `chuong_trinh` | 301 | Buổi tư vấn có chữ CTĐT. Cả hai chọn chương trình, margin 1,46. Cần phân biệt buổi tư vấn với nội dung chương trình. |

Các số đếm cụm từ dùng phép tìm chuỗi con trên tiêu đề sau `fold`. Nhiều dòng thuộc cùng chuỗi thông báo, nên không coi mỗi dòng là một kiểu lỗi độc lập.

## Ý nghĩa với S7

Áp thử điều kiện nhãn khác `khac` và margin ≥ 0,3 trên tiêu đề. Có 208/300 dự đoán qua ngưỡng, trong đó 18 sai (8,65%). Hai nhóm chiếm 10/18 là `khac` → `hoat_dong` và `chuong_trinh` → `quy_che`, mỗi nhóm 5. Trong 41 lỗi còn lại, 37 bị chặn vì nhãn `khac`, chỉ 4 có nhãn cụ thể nhưng margin thấp. Margin là chênh lệch điểm giữa hai lớp đứng đầu. Dòng 227 và 301 cho thấy tăng ngưỡng một chút vẫn để lọt một số dự đoán sai.

1. Rà hướng dẫn gán nhãn và lấy ví dụ mới ngoài 300 dòng để kiểm thử các trường hợp trên. Giữ nguyên mốc đánh giá này. Nếu sửa quy tắc, tạo lại cả nhãn tài liệu và mô hình học từ chúng.
2. So sánh S7 trên dev với cùng ứng viên S6 và cấu hình metadata, lần lượt đặt trọng số intent 0 và 0,1. Ghi số truy vấn thực sự đổi top 10, chênh lệch nDCG@10 từng câu và các trường hợp giảm. Không chọn ngưỡng trên 300 tiêu đề này.
3. Chưa có kết luận về cải thiện truy hồi. Lần phân tích này giữ nguyên mô hình, nhãn tham chiếu và trọng số, chưa chạy trên test.

## Tái tạo

Từ gốc nhánh #61 với môi trường đã cài phụ thuộc, trỏ đường dẫn corpus đến bản W2. Dùng tên tệp đầu ra mới để giữ bản đối chiếu cũ.

```powershell
$env:PYTHONPATH = "src"
python scripts/evaluate_intent.py data/processed/w2/docs.jsonl data/eval/intent_titles_review.tsv --errors intent_errors.json
```

JSON chứa số dòng, nhãn đã duyệt, dự đoán, nhãn theo quy tắc, margin và trạng thái qua ngưỡng của từng lỗi. Tệp không chứa tiêu đề hoặc mã bài.
