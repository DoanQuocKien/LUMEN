# W4-A4 index comparison (dev queries, real corpus)

Corpus: `data/processed/docs.jsonl`, sha256 4c30bd38009fef59: the OCR corpus on main (857 posts, 27 of them duplicates, counted once in the positional part). Qrels: `data/eval/qrels_dev.txt`, sha256 293a6d1abbf8988e, URL-path ids mapped to doc_ids.
Reproduce: `PYTHONPATH=src python scripts/index_compare.py --corpus main`.
Judged share: BM25F (S2) top 10, mean over 39 dev queries, 49.0%. Of the documents returned for the phrases below: and 176/2504 = 7.0%, phrase 8/42 = 19.0%, near 48/469 = 10.2%. Unjudged documents count as not relevant, so the precision values are lower bounds.

857 posts (title + body + attachment text). Phrases = the first 3 content syllables (stopwords removed, diacritics folded) of the first 15 dev queries.

## Positional vs inverted

- Build time: inverted 4.309 s, positional 4.330 s
- Entries: 263618 (term, doc) postings vs 2107918 stored positions
- Pickle size: inverted 3.81 MB, positional 9.34 MB
- Time for all 15 phrases (median / p95 ms over 20 runs): and 1.56 / 1.92; phrase 22.32 / 24.46; near 69.81 / 80.94; bm25f_top10 17.17 / 20.53

| qid | phrase | AND docs | phrase docs | near(3n) docs | AND prec | phrase prec | near prec | rel | AND rec | phrase rec | phrase/AND |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D001 | thoi han gia | 200 | 1 | 58 | 0.020 | 0.000 | 0.000 | 7 | 0.571 | 0.000 | 0.005 |
| D002 | bieu mau xac | 49 | 0 | 1 | 0.000 | - | 0.000 | 0 | - | - | 0.000 |
| D003 | ho so tro | 254 | 3 | 39 | 0.031 | 1.000 | 0.205 | 8 | 1.000 | 0.375 | 0.012 |
| D004 | quy dinh luu | 454 | 4 | 26 | 0.009 | 0.000 | 0.077 | 4 | 1.000 | 0.000 | 0.009 |
| D005 | dieu kien ky | 254 | 0 | 59 | 0.008 | - | 0.034 | 2 | 1.000 | 0.000 | 0.000 |
| D006 | lich sinh hoat | 105 | 6 | 6 | 0.019 | 0.167 | 0.167 | 5 | 0.400 | 0.200 | 0.057 |
| D007 | quy trinh bang | 225 | 0 | 26 | 0.004 | - | 0.038 | 1 | 1.000 | 0.000 | 0.000 |
| D008 | hoc bong danh | 181 | 19 | 67 | 0.022 | 0.000 | 0.000 | 7 | 0.571 | 0.000 | 0.105 |
| D009 | nhap sai benh | 9 | 0 | 0 | 0.333 | - | - | 6 | 0.500 | 0.000 | 0.000 |
| D010 | mua bhyt o | 12 | 3 | 5 | 0.167 | 0.667 | 0.400 | 7 | 0.286 | 0.286 | 0.250 |
| D011 | ho so luu | 453 | 1 | 28 | 0.007 | 0.000 | 0.036 | 3 | 1.000 | 0.000 | 0.002 |
| D012 | sinh vien quay | 19 | 0 | 3 | 0.053 | - | 0.000 | 2 | 0.500 | 0.000 | 0.000 |
| D013 | muon phuc khao | 32 | 0 | 1 | 0.062 | - | 0.000 | 2 | 1.000 | 0.000 | 0.000 |
| D014 | sinh vien giay | 236 | 5 | 150 | 0.030 | 0.000 | 0.047 | 7 | 1.000 | 0.000 | 0.021 |
| D015 | bo lo buoi | 21 | 0 | 0 | 0.095 | - | - | 3 | 0.667 | 0.000 | 0.000 |

**Paired view** (same 8 phrases where the phrase returns something): AND prec 0.038 vs phrase prec 0.229; phrase better on 3, worse on 5, equal on 0. The unpaired means below cover different query sets (queries with no relevant doc, e.g. D002, are undefined for recall but still enter the AND precision mean) and are driven by a few queries.
Mean over phrases with a non-empty result: AND prec 0.057, phrase prec 0.229, near prec 0.077; recall AND 0.750, phrase 0.061.
Precision is measured against dev qrels (grade > 0); qrels were pooled from S0/S1/S2, so they favour the systems that built them. Empty phrase results count as undefined, not 0.

## Dense: brute force vs HNSW vs IVF

14285 passages x 1024 dims, 50 dev queries, faiss 1.16.0, top-10 passages, recall vs exact search.

| index | build s | recall@10 | ms/query |
|---|---|---|---|
| flat (brute force) | 0.00 | 1.000 | 5.513 |
| HNSW M=16 efC=100 efSearch=16 | 0.72 | 0.798 | 0.104 |
| HNSW M=16 efC=100 efSearch=64 | 0.72 | 0.932 | 0.257 |
| HNSW M=16 efC=100 efSearch=128 | 0.72 | 0.968 | 0.276 |
| HNSW M=32 efC=200 efSearch=16 | 1.53 | 0.846 | 0.128 |
| HNSW M=32 efC=200 efSearch=64 | 1.53 | 0.972 | 0.223 |
| HNSW M=32 efC=200 efSearch=128 | 1.53 | 0.988 | 0.357 |
| IVF nlist=478 nprobe=1 | 0.44 | 0.346 | 0.064 |
| IVF nlist=478 nprobe=8 | 0.44 | 0.756 | 0.096 |
| IVF nlist=478 nprobe=32 | 0.44 | 0.940 | 0.239 |

## Compared with the quick corpus (`w4_index_compare.md`)

| | quick | main |
|---|---|---|
| phrases with a result | 8 of 15 | 8 of 15 |
| phrase better / worse than AND | 3 / 5 | 3 / 5 |
| paired precision, AND vs phrase | 0.050 vs 0.229 | 0.038 vs 0.229 |
| stored positions | 1066908 | 2107918 |
| passages | 7429 | 14285 |

| index | recall@10 quick | recall@10 main | ms/query quick | ms/query main |
|---|---|---|---|---|
| flat (brute force) | 1.000 | 1.000 | 9.029 | 5.513 |
| HNSW M=16 efC=100 efSearch=16 | 0.804 | 0.798 | 0.263 | 0.104 |
| HNSW M=16 efC=100 efSearch=64 | 0.970 | 0.932 | 0.604 | 0.257 |
| HNSW M=16 efC=100 efSearch=128 | 0.986 | 0.968 | 1.065 | 0.276 |
| HNSW M=32 efC=200 efSearch=16 | 0.866 | 0.846 | 0.403 | 0.128 |
| HNSW M=32 efC=200 efSearch=64 | 0.976 | 0.972 | 1.001 | 0.223 |
| HNSW M=32 efC=200 efSearch=128 | 0.994 | 0.988 | 1.489 | 0.357 |
| IVF nprobe=1 | 0.330 | 0.346 | 1.221 | 0.064 |
| IVF nprobe=8 | 0.816 | 0.756 | 0.701 | 0.096 |
| IVF nprobe=32 | 0.966 | 0.940 | 0.932 | 0.239 |

Timings come from different machines and runs, so compare them within one column only. The passage matrix on main includes the passages of duplicate posts; identical vectors tie, and a tie broken differently counts as a miss in recall.
