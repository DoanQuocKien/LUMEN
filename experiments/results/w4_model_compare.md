# W4-A3 model comparison: S2 BM25F vs S4 dense bge-m3 (dev)

39 dev queries with at least one judged relevant post. Mean nDCG@10: S2 0.6702, S4 0.4648. S2 better on 28 queries, S4 on 9, tied on 2.
Corpus: `data/processed/docs.jsonl`, sha256 b2754b4f04671ca2: the quick corpus (URL-path doc ids, no OCR; builder in PR #20), the one the dev qrels' ids match, NOT the OCR corpus with hash ids on main. Rerun after mapping ids.
Qrels were pooled from S0/S1/S2 (S4 contributed only later), so S2 is favoured. Caveat measured by Hoang: on this corpus 97% of the S2 top 10 is judged, on the main OCR corpus only 49%, and S2 nDCG@10 is 0.671 vs 0.508 there; on judged documents only, S2 and S4 are close (0.668 vs 0.675). Read the S2 vs S4 gap as partly a pooling effect.

## Formulas

- BM25F: pseudo-tf(t,d) = sum over fields f of w_f * tf_f / (1 - b + b * len_f/avglen_f); score = sum over query terms idf(t) * pseudo / (k1 + pseudo); idf = ln(1 + (N - df + 0.5)/(df + 0.5)). k1 = 1.2, b = 0.75, w = {'title': 3.0, 'body': 1.0, 'attachment': 1.0}.
- Dense: passages (200-syllable windows, title as its own passage) and queries encoded by bge-m3, unit-normalised; passage score = cosine = dot product; post score = best passage (MaxP).

## D032 (S2 wins most, style T): khi nào nộp minh chứng rèn luyện HK2 2025-2026

nDCG@10 S2 0.924, S4 0.000. 3 relevant posts. First relevant rank: S2 1, S4 12.

Query tokens (folded syllables): `khi nao nop minh chung ren luyen hk2 2025 2026`

### BM25F on relevant post `bai-viet/thong-bao-ve-viec-danh-gia-ket-qua-ren-luyen-sinh-vien-hoc-ky-2-nam-hoc-2025-2026` — Thông báo về việc đánh giá kết quả rèn luyện sinh viên  Học kỳ 2 – Năm học 2025-2026

N = 857, avglen: title 18.1, body 611.5, attachment 615.3; this post: title 19, body 660, attachment 0

| term | df | idf | tf title/body/attach | pseudo-tf | term score |
|---|---|---|---|---|---|
| 2025 | 528 | 0.48 | 1/4/0 | 6.67 | 0.411 |
| 2026 | 338 | 0.93 | 1/14/0 | 16.11 | 0.866 |
| chung | 247 | 1.24 | 0/1/0 | 0.94 | 0.547 |
| hk2 | 82 | 2.34 | 0/1/0 | 0.94 | 1.031 |
| khi | 264 | 1.18 | 0/3/0 | 2.83 | 0.826 |
| luyen | 183 | 1.54 | 1/9/0 | 11.39 | 1.395 |
| minh | 283 | 1.11 | 0/1/0 | 0.94 | 0.488 |
| nao | 72 | 2.47 | not in post | 0 | 0 |
| nop | 105 | 2.10 | 0/1/0 | 0.94 | 0.923 |
| ren | 177 | 1.58 | 1/9/0 | 11.39 | 1.425 |

Sum = 7.912 (S2 score of this post: 7.912; S2 rank of it: 1).

### Dense on the same post

5 passages; best passage cosine 0.663; S4 rank of the post: 12. Top-1 S4 post: `bai-viet/thong-bao-nop-ho-so-che-do-chinh-sach-hk2-nam-hoc-2025-2026` (Thông báo nộp hồ sơ chế độ chính sách HK2 năm học 2025-2026), cosine 0.738.
Top-1 S2 post: `bai-viet/thong-bao-ve-viec-danh-gia-ket-qua-ren-luyen-sinh-vien-hoc-ky-2-nam-hoc-2025-2026` (Thông báo về việc đánh giá kết quả rèn luyện sinh viên  Học kỳ 2 – Năm học 2025-2026), relevant: True; top-1 S4 relevant: False.

## D005 (S4 wins most, style K): điều kiện đăng ký học vượt

nDCG@10 S2 0.501, S4 1.000. 2 relevant posts. First relevant rank: S2 4, S4 1.

Query tokens (folded syllables): `dieu kien dang ky hoc vuot`

### BM25F on relevant post `daa/thong-bao-nhan-don-nhap-hoc-lai-bao-luu-chuyen-nganh-song-nganh-thoi-hoc-hk-1-2026-2027` — Thông báo nhận đơn nhập học lại, bảo lưu, chuyển ngành, song ngành, thôi học HK 1 2026-2027

N = 857, avglen: title 18.1, body 611.5, attachment 615.3; this post: title 19, body 150, attachment 12996

| term | df | idf | tf title/body/attach | pseudo-tf | term score |
|---|---|---|---|---|---|
| dang | 373 | 0.83 | 0/0/80 | 4.97 | 0.670 |
| dieu | 236 | 1.29 | 0/0/153 | 9.51 | 1.144 |
| hoc | 697 | 0.21 | 2/9/729 | 71.84 | 0.204 |
| kien | 254 | 1.22 | 0/0/79 | 4.91 | 0.977 |
| ky | 502 | 0.54 | 0/1/215 | 15.67 | 0.497 |
| vuot | 47 | 2.89 | 0/0/9 | 0.56 | 0.920 |

Sum = 4.412 (S2 score of this post: 4.412; S2 rank of it: 4).

### Dense on the same post

79 passages; best passage cosine 0.643; S4 rank of the post: 2. Top-1 S4 post: `daa/01-quyet-dinh-ve-viec-ban-hanh-quy-che-dao-tao-theo-hoc-che-tin-chi` (01. Quyết định về việc ban hành Quy chế đào tạo theo học chế tín chỉ), cosine 0.643.
Top-1 S2 post: `bai-viet/hoi-thao-sinh-vien-dhqg-hcm-nam-2026-mo-dang-ky-tham-gia-mon-bong-ro-va-cau-long-dot-3` (Hội thao Sinh viên ĐHQG-HCM năm 2026 | Mở đăng ký tham gia môn bóng rổ và cầu lông (Đợt 3)), relevant: False; top-1 S4 relevant: True.

## D033 (both weak, style T): thông báo điều chỉnh lịch sinh hoạt đầu khóa 2026

nDCG@10 S2 0.156, S4 0.000. 3 relevant posts. First relevant rank: S2 7, S4 15.

Query tokens (folded syllables): `thong bao dieu chinh lich sinh hoat dau khoa 2026`

### BM25F on relevant post `bai-viet/thong-bao-dot-sinh-hoat-cong-dan-sinh-vien-dau-khoa-2025` — Thông báo: Đợt Sinh hoạt Công dân Sinh viên Đầu khóa 2025

N = 857, avglen: title 18.1, body 611.5, attachment 615.3; this post: title 12, body 244, attachment 0

| term | df | idf | tf title/body/attach | pseudo-tf | term score |
|---|---|---|---|---|---|
| 2026 | 338 | 0.93 | not in post | 0 | 0 |
| bao | 465 | 0.61 | 1/0/0 | 4.02 | 0.471 |
| chinh | 360 | 0.87 | 0/2/0 | 3.64 | 0.652 |
| dau | 247 | 1.24 | 1/2/0 | 7.66 | 1.075 |
| dieu | 236 | 1.29 | not in post | 0 | 0 |
| hoat | 175 | 1.59 | 1/3/0 | 9.48 | 1.409 |
| khoa | 349 | 0.90 | 1/4/0 | 11.30 | 0.812 |
| lich | 157 | 1.70 | 0/2/0 | 3.64 | 1.275 |
| sinh | 708 | 0.19 | 2/8/0 | 22.61 | 0.182 |
| thong | 777 | 0.10 | 1/0/0 | 4.02 | 0.076 |

Sum = 5.951 (S2 score of this post: 5.951; S2 rank of it: 7).

### Dense on the same post

3 passages; best passage cosine 0.679; S4 rank of the post: 25. Top-1 S4 post: `bai-viet/thong-bao-thoi-gian-chuc-le-tot-nghiep-dot-1-nam-2026` (Thông báo thời gian tổ chức Lễ tốt nghiệp đợt 1 năm 2026), cosine 0.753.
Top-1 S2 post: `daa/thong-bao-lich-dkhp-va-tkb-du-kien-hk2-nam-hoc-2025-2026` (Thông báo lịch ĐKHP và TKB (dự kiến) HK2 năm học 2025-2026), relevant: False; top-1 S4 relevant: False.


## Cranfield (standard, 225 queries)

See `w4_cranfield_s2_s4.md`: MAP S2 0.2804 vs S4 0.2758 (p = 0.65, no significant difference); S4 has higher recall@100 (0.717 vs 0.699), S2 higher P@5 (0.314 vs 0.278). Worked step-by-step examples are on the UIT quick corpus above; the Cranfield table is aggregate only.
