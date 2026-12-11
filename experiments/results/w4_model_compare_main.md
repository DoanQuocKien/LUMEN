# W4-A3 model comparison: S2 BM25F vs S4 dense bge-m3 (dev)

39 dev queries with at least one judged relevant post. Mean nDCG@10: S2 0.5079, S4 0.4353. S2 better on 20 queries, S4 on 13, tied on 6.
Corpus: `data/processed/docs.jsonl`, sha256 4c30bd38009fef59: the OCR corpus on main (857 posts, 27 of them duplicates, counted once). Qrels: `data/eval/qrels_dev.txt`, sha256 293a6d1abbf8988e, URL-path ids mapped to doc_ids.
Reproduce: `PYTHONPATH=src python scripts/model_compare.py --corpus main`.

## Judged share and how far to trust the gap

| system | nDCG@10 | judged share of top 10 | nDCG@10 on judged documents only |
|---|---|---|---|
| S2 | 0.5079 | 49.0% | 0.6680 |
| S4 | 0.4353 | 29.5% | 0.7145 |

Unjudged documents count as not relevant. The qrels were pooled from S0/S1/S2 (S4 contributed only later), so the first column is a lower bound for both systems and more so for S4. The last column drops unjudged documents; it tends to favour the system with more of them, so it does not prove the opposite ranking either.

## Compared with the quick corpus (`w4_model_compare.md`)

| | quick | main |
|---|---|---|
| S2 nDCG@10 | 0.6702 | 0.5079 |
| S4 nDCG@10 | 0.4648 | 0.4353 |
| S2 better / S4 better | 28 / 9 | 20 / 13 |
| example query: S2 wins most | D032 | D021 |
| example query: S4 wins most | D005 | D009 |
| example query: both weak | D033 | D014 |

## Formulas

- BM25F: pseudo-tf(t,d) = sum over fields f of w_f * tf_f / (1 - b + b * len_f/avglen_f); score = sum over query terms idf(t) * pseudo / (k1 + pseudo); idf = ln(1 + (N - df + 0.5)/(df + 0.5)). k1 = 1.2, b = 0.75, w = {'title': 3.0, 'body': 1.0, 'attachment': 1.0}.
- Dense: passages (200-syllable windows, title as its own passage) and queries encoded by bge-m3, unit-normalised; passage score = cosine = dot product; post score = best passage (MaxP).

## D021 (S2 wins most, style N): bhyt mua o que r co can nop minh chung ko

nDCG@10 S2 0.874, S4 0.000. 5 relevant posts. First relevant rank: S2 1, S4 None.

Query tokens (folded syllables): `bhyt mua o que r co can nop minh chung ko`

### BM25F on relevant post `f210d2b7972e` — Thông báo mua BHYT 2025 ( đợt bổ sung - lần 2)

N = 857, avglen: title 18.1, body 633.5, attachment 1808.0; this post: title 10, body 388, attachment 944

| term | df | idf | tf title/body/attach | pseudo-tf | term score |
|---|---|---|---|---|---|
| bhyt | 42 | 3.01 | 1/10/10 | 34.21 | 2.903 |
| can | 569 | 0.41 | 0/0/8 | 12.47 | 0.374 |
| chung | 309 | 1.02 | 0/0/1 | 1.56 | 0.576 |
| co | 747 | 0.14 | 0/4/3 | 10.31 | 0.124 |
| ko | 30 | 3.34 | not in post | 0 | 0 |
| minh | 613 | 0.34 | 0/0/8 | 12.47 | 0.306 |
| mua | 83 | 2.33 | 1/6/5 | 20.77 | 2.203 |
| nop | 144 | 1.78 | 0/5/5 | 14.84 | 1.648 |
| o | 417 | 0.72 | 0/6/4 | 14.69 | 0.666 |
| que | 17 | 3.89 | not in post | 0 | 0 |
| r | 139 | 1.82 | not in post | 0 | 0 |

Sum = 8.799 (S2 score of this post: 8.799; S2 rank of it: 1).

### Dense on the same post

9 passages; best passage cosine 0.449; S4 rank of the post: >100. Top-1 S4 post: `c41f8b08cda4` (Quy chế, Quy định đào tạo đại học của ĐHQG-HCM), cosine 0.579.
Top-1 S2 post: `f210d2b7972e` (Thông báo mua BHYT 2025 ( đợt bổ sung - lần 2)), relevant: True; top-1 S4 relevant: False.

## D009 (S4 wins most, style Q): Em nhập sai bệnh viện khi đăng ký BHYT thì sửa ở đâu?

nDCG@10 S2 0.570, S4 0.972. 6 relevant posts. First relevant rank: S2 1, S4 1.

Query tokens (folded syllables): `em nhap sai benh vien khi dang ky bhyt thi sua o dau`

### BM25F on relevant post `f210d2b7972e` — Thông báo mua BHYT 2025 ( đợt bổ sung - lần 2)

N = 857, avglen: title 18.1, body 633.5, attachment 1808.0; this post: title 10, body 388, attachment 944

| term | df | idf | tf title/body/attach | pseudo-tf | term score |
|---|---|---|---|---|---|
| benh | 60 | 2.65 | 0/6/9 | 22.49 | 2.518 |
| bhyt | 42 | 3.01 | 1/10/10 | 34.21 | 2.903 |
| dang | 473 | 0.59 | 0/9/10 | 28.27 | 0.570 |
| dau | 327 | 0.96 | 0/6/6 | 17.81 | 0.902 |
| em | 65 | 2.57 | not in post | 0 | 0 |
| khi | 326 | 0.97 | 0/1/2 | 4.53 | 0.764 |
| ky | 728 | 0.16 | 0/8/7 | 22.19 | 0.155 |
| nhap | 196 | 1.47 | 0/1/1 | 2.97 | 1.050 |
| o | 417 | 0.72 | 0/6/4 | 14.69 | 0.666 |
| sai | 90 | 2.25 | 0/1/1 | 2.97 | 1.602 |
| sua | 96 | 2.19 | 0/0/1 | 1.56 | 1.235 |
| thi | 594 | 0.37 | 0/0/4 | 6.23 | 0.308 |
| vien | 796 | 0.07 | 0/13/20 | 49.50 | 0.073 |

Sum = 12.744 (S2 score of this post: 12.744; S2 rank of it: 1).

### Dense on the same post

9 passages; best passage cosine 0.563; S4 rank of the post: 8. Top-1 S4 post: `4589ee142b30` (Thông báo danh sách đóng tiền mua bảo hiểm y tế năm 2026 (Đợt bổ sung)), cosine 0.605.
Top-1 S2 post: `f210d2b7972e` (Thông báo mua BHYT 2025 ( đợt bổ sung - lần 2)), relevant: True; top-1 S4 relevant: True.

## D014 (both weak, style Q): Sinh viên có thể xin giấy xác nhận để tạm hoãn nghĩa vụ quân sự ở đâu?

nDCG@10 S2 0.000, S4 0.000. 7 relevant posts. First relevant rank: S2 66, S4 54.

Query tokens (folded syllables): `sinh vien co the xin giay xac nhan de tam hoan nghia vu quan su o dau`

### BM25F on relevant post `09e424c4ca70` — Sổ tay Sinh viên Khóa 2021

N = 857, avglen: title 18.1, body 633.5, attachment 1808.0; this post: title 6, body 139, attachment 0

| term | df | idf | tf title/body/attach | pseudo-tf | term score |
|---|---|---|---|---|---|
| co | 747 | 0.14 | 0/2/0 | 4.82 | 0.110 |
| dau | 327 | 0.96 | not in post | 0 | 0 |
| de | 682 | 0.23 | 0/2/0 | 4.82 | 0.183 |
| giay | 252 | 1.22 | 0/1/0 | 2.41 | 0.817 |
| hoan | 263 | 1.18 | 0/1/0 | 2.41 | 0.788 |
| nghia | 491 | 0.56 | 0/1/0 | 2.41 | 0.372 |
| nhan | 702 | 0.20 | 0/3/0 | 7.24 | 0.172 |
| o | 417 | 0.72 | not in post | 0 | 0 |
| quan | 590 | 0.37 | 0/2/0 | 4.82 | 0.299 |
| sinh | 792 | 0.08 | 1/7/0 | 22.91 | 0.075 |
| su | 361 | 0.86 | 0/1/0 | 2.41 | 0.577 |
| tam | 292 | 1.08 | 0/1/0 | 2.41 | 0.719 |
| the | 456 | 0.63 | 0/1/0 | 2.41 | 0.421 |
| vien | 796 | 0.07 | 1/9/0 | 27.73 | 0.071 |
| vu | 312 | 1.01 | 0/1/0 | 2.41 | 0.674 |
| xac | 248 | 1.24 | 0/1/0 | 2.41 | 0.827 |
| xin | 116 | 2.00 | not in post | 0 | 0 |

Sum = 6.108 (S2 score of this post: 6.108; S2 rank of it: 66).

### Dense on the same post

2 passages; best passage cosine 0.535; S4 rank of the post: >100. Top-1 S4 post: `9c58b073bb22` (Phiếu xác nhận sinh viên tại nơi cư trú), cosine 0.682.
Top-1 S2 post: `96cea7b64d65` (Một số quy trình dành cho sinh viên), relevant: False; top-1 S4 relevant: False.

