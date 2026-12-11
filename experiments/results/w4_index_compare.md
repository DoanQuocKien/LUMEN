# W4-A4 index comparison (dev queries, real corpus)

Corpus: `data\processed\docs.jsonl`, sha256 b2754b4f04671ca2. This is the quick corpus (URL-path doc ids, no OCR; builder in PR #20), the one the dev qrels' ids match, NOT the OCR corpus with hash ids on main. Numbers must be rerun after the ids are mapped to the main corpus.

857 posts (title + body + attachment text). Phrases = the first 3 content syllables (stopwords removed, diacritics folded) of the first 15 dev queries.

## Positional vs inverted

- Build time: inverted 2.162 s, positional 2.360 s
- Entries: 140741 (term, doc) postings vs 1066908 stored positions
- Pickle size: inverted 2.01 MB, positional 4.60 MB
- Time for all 15 phrases (median / p95 ms over 20 runs): and 1.35 / 2.03; phrase 14.40 / 17.94; near 38.50 / 49.00; bm25f_top10 12.37 / 16.25

| qid | phrase | AND docs | phrase docs | near(3n) docs | AND prec | phrase prec | near prec | rel | AND rec | phrase rec | phrase/AND |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D001 | thoi han gia | 158 | 1 | 50 | 0.025 | 0.000 | 0.000 | 7 | 0.571 | 0.000 | 0.006 |
| D002 | bieu mau xac | 24 | 0 | 1 | 0.000 | - | 0.000 | 0 | - | - | 0.000 |
| D003 | ho so tro | 170 | 3 | 22 | 0.047 | 1.000 | 0.227 | 8 | 1.000 | 0.375 | 0.018 |
| D004 | quy dinh luu | 175 | 4 | 19 | 0.023 | 0.000 | 0.105 | 4 | 1.000 | 0.000 | 0.023 |
| D005 | dieu kien ky | 174 | 0 | 41 | 0.011 | - | 0.049 | 2 | 1.000 | 0.000 | 0.000 |
| D006 | lich sinh hoat | 72 | 6 | 6 | 0.028 | 0.167 | 0.167 | 5 | 0.400 | 0.200 | 0.083 |
| D007 | quy trinh bang | 170 | 0 | 14 | 0.006 | - | 0.071 | 1 | 1.000 | 0.000 | 0.000 |
| D008 | hoc bong danh | 70 | 9 | 30 | 0.057 | 0.000 | 0.000 | 7 | 0.571 | 0.000 | 0.129 |
| D009 | nhap sai benh | 8 | 0 | 0 | 0.375 | - | - | 6 | 0.500 | 0.000 | 0.000 |
| D010 | mua bhyt o | 12 | 3 | 5 | 0.167 | 0.667 | 0.400 | 7 | 0.286 | 0.286 | 0.250 |
| D011 | ho so luu | 162 | 1 | 15 | 0.019 | 0.000 | 0.067 | 3 | 1.000 | 0.000 | 0.006 |
| D012 | sinh vien quay | 17 | 0 | 1 | 0.059 | - | 0.000 | 2 | 0.500 | 0.000 | 0.000 |
| D013 | muon phuc khao | 24 | 0 | 1 | 0.042 | - | 0.000 | 2 | 0.500 | 0.000 | 0.000 |
| D014 | sinh vien giay | 187 | 4 | 127 | 0.037 | 0.000 | 0.055 | 7 | 1.000 | 0.000 | 0.021 |
| D015 | bo lo buoi | 12 | 0 | 0 | 0.167 | - | - | 3 | 0.667 | 0.000 | 0.000 |

**Paired view** (same 8 phrases where the phrase returns something): AND prec 0.050 vs phrase prec 0.229; phrase better on 3, worse on 5, equal on 0. The unpaired means below cover different query sets (queries with no relevant doc, e.g. D002, are undefined for recall but still enter the AND precision mean) and are driven by a few queries.
Mean over phrases with a non-empty result: AND prec 0.071, phrase prec 0.229, near prec 0.088; recall AND 0.714, phrase 0.061.
Precision is measured against dev qrels (grade > 0); qrels were pooled from S0/S1/S2, so they favour the systems that built them. Empty phrase results count as undefined, not 0.

## Dense: brute force vs HNSW vs IVF

7429 passages x 1024 dims, 50 dev queries, faiss 1.16.1, top-10 passages, recall vs exact search.

| index | build s | recall@10 | ms/query |
|---|---|---|---|
| flat (brute force) | 0.00 | 1.000 | 9.029 |
| HNSW M=16 efC=100 efSearch=16 | 1.45 | 0.804 | 0.263 |
| HNSW M=16 efC=100 efSearch=64 | 1.45 | 0.970 | 0.604 |
| HNSW M=16 efC=100 efSearch=128 | 1.45 | 0.986 | 1.065 |
| HNSW M=32 efC=200 efSearch=16 | 3.33 | 0.866 | 0.403 |
| HNSW M=32 efC=200 efSearch=64 | 3.33 | 0.976 | 1.001 |
| HNSW M=32 efC=200 efSearch=128 | 3.33 | 0.994 | 1.489 |
| IVF nlist=344 nprobe=1 | 1.25 | 0.330 | 1.221 |
| IVF nlist=344 nprobe=8 | 1.25 | 0.816 | 0.701 |
| IVF nlist=344 nprobe=32 | 1.25 | 0.966 | 0.932 |
