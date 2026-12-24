# UIT evaluation after adjudication on 50 development queries

**S2 ranked a direct answer in the top ten for 25 of the 26 questions with a known answer. S4 did so for 22.** Among S0, S1, S2 and S4, S2 had the highest mean nDCG@10 (0.4762), while S4 had the highest precision at five (0.3880) and MAP (0.4241). The paired comparison leaves considerable uncertainty about the difference in nDCG.

| System | nDCG@10 | MRR@10 | P@5 | Recall@10 | Recall@100 | MAP |
|---|---:|---:|---:|---:|---:|---:|
| S0 Boolean | 0.0986 | 0.1555 | 0.0760 | 0.0869 | 0.1115 | 0.0657 |
| S1 BM25 | 0.3789 | 0.4974 | 0.2960 | 0.4086 | 0.5512 | 0.2976 |
| S2 BM25F | **0.4762** | **0.5982** | 0.3440 | **0.5163** | **0.7415** | 0.4017 |
| S4 BGE-M3 MaxP | 0.4486 | 0.5267 | **0.3880** | 0.5136 | 0.6943 | **0.4241** |

S4 scored higher than S2 on 19 questions, lower on 21 and tied on 10. The mean paired difference (S4 minus S2) was **−0.0275** with a 95% paired bootstrap interval of **[−0.1257, +0.0724]** and a two-sided randomization p-value of **0.59464**. These results do not establish a winner. S0 returned no results for 25 of 50 queries.

![Precision–recall curves and mean nDCG by style for the 1,135 judgments](../experiments/results/w4_dev_adjudicated.png)

## Collection and revisions

We ranked 857 posts from the 6 December W2 snapshot (622 CTSV and 235 DAA). Matches in attachments map to the parent post. This snapshot uses URL-path IDs and predates the corpus-wide OCR merge. The [separate OCR experiment](../experiments/results/w4_judged_coverage.md) uses mapped IDs and 39 queries with known positives. The two experiments differ in population and judgments as well as indexing.

The development set contains eight keyword phrases (K), ten natural questions (Q), ten informal or unaccented queries (N), nine time-sensitive queries (T), six attachment-dependent queries (A) and seven out-of-scope queries (X). It includes synthetic drafts. [PR #57](https://github.com/DoanQuocKien/LUMEN/pull/57) retained 142 of 150 candidates (10 student posts, four human proposals and 128 AI-origin questions). They remain separate under the [test eligibility protocol discussion](https://github.com/DoanQuocKien/LUMEN/issues/56). No test rankings enter these results.

Two queries were replaced and pooled again at depth ten per system. At that stage the other 48 retained their text, grades and rankings.

| Revision | Reason | Old pairs | New pairs |
|---|---|---:|---:|
| D040 → D040_v2 (A → T) | Specify the 2025 cohort and MA003.Q11.LT. The exam slot appears in HTML. | 28 | 17 |
| D048 → D048_v3 (X → X) | Ask about the maximum group-room booking time at the VNU-HCM Central Library. The original injury question overlapped with general exam deferral rules. | 21 | 26 |

We removed 49 original pairs and added 43 new ones. The resulting **1,135 judgments** cover all 1,124 distinct top-ten pairs and 11 retained pairs outside the current union. We judged both replacement pools independently of the original grades.

## Judgment quality and agreement

The adjudicated pool contains 48 direct answers (grade 2), 181 partially useful posts (grade 1) and 906 unhelpful posts (grade 0). At query level, 26 questions have at least one direct answer, 14 have only partial evidence and 10 have no positive judgments. The last group includes all seven X questions and three in-scope queries. Absence of a positive grade in the pool alone cannot establish that a question is out of scope.

B reviewed the original AI-assisted judgments. On 2026-12-20, B approved all 43 AI-assisted replacement grades unchanged for the first round. For D048_v3, OCR of 12 distinct PDFs across four posts confirmed the four provisional zeros. This check informed judging only. The indexed text and saved rankings were unchanged.

The [second review](https://github.com/DoanQuocKien/LUMEN/issues/58) covered 240 pairs on ten unchanged queries. Before adjudication, three D016 ratings were pending. Of 26 hand-rated pairs with grades, 18 matched the first round (unweighted κ = 0.538). The small subset was presented in groups that revealed suggested grades. The mixed estimate (237 pairs, κ = 0.703) includes 173 unverified AI zeros and does not measure independent human agreement. See [the method breakdown in #59](https://github.com/DoanQuocKien/LUMEN/pull/59).

B reviewed 26 disagreements and three pending cases with AI assistance, changing 14 grades. The follow-up covered 173 AI zeros, six already reviewed, and changed two additional grades for D018. The [ledger](../data/eval/w2_dev_adjudicated/changes.tsv) accounts for all 16 differences from the revised first round. This review left all ranked lists unchanged.

## What changed the S2–S4 comparison?

| Evaluation stage | S2 nDCG@10 | S4 nDCG@10 | S4 − S2 |
|---|---:|---:|---:|
| Original 50, 756 judgments | 0.5281 | 0.3629 | −0.1652 |
| Original 50, 1,141 judgments | 0.4486 | 0.4783 | +0.0296 |
| Revised first round, 1,135 judgments | 0.4683 | 0.4545 | −0.0138 |
| After the 29 decisions | 0.4732 | 0.4536 | −0.0195 |
| After both passes | 0.4762 | 0.4486 | −0.0275 |

**Coverage.** With the original rankings fixed, adding 385 judgments raised S4 coverage from 128 to 500 of its 500 top-ten hits. S2 already had 495 covered. Newly judged positives can change both retrieved gains and the ideal score used to normalize them.

**Question revisions.** The more precise D040_v2 increased S2’s overall mean by 0.0197. S4 lost 0.0040 on that revision and 0.0198 when D048’s partial matches disappeared. These changes reflect the evaluation set. The retrieval algorithms stayed fixed. See the [case analysis](report_error_analysis.md) and [per-style tables](../experiments/results/w4_dev_adjudicated.md) for details. All differences use unrounded values.

## Measures and uncertainty

We macro-average over all 50 queries. Empty rankings and undefined per-query ratios contribute zero. nDCG@10 uses gain 2^grade − 1 and discount 1/log2(rank + 1). MRR@10, P@5, recall and AP credit both positive grades. P@5 always divides by five. AP sums precision at relevant ranks through depth 100 and divides by all judged positives for that query. Unjudged results count as non-relevant, which limits interpretation of MAP and Recall@100 below the pooling depth. The precision–recall curve averages the best precision at or above each recall tenth, with zero for unreachable levels.

The 95% percentile bootstrap intervals resample queries. Difference intervals resample paired score differences. Two-sided paired randomization swaps the two systems’ scores within queries. Both procedures use 10,000 draws with seed 0. The three adjacent comparisons in the results table use unadjusted p-values and are exploratory.

## Intent classification

We sampled 300 W2 posts using seed 42 and reviewed AI-assisted topic labels against the titles. The reviewer could see rule suggestions. We removed all training titles matching a reviewed title after case, whitespace and accent normalization. This left 548 training posts. A balanced LinearSVC uses sublinear TF-IDF word unigrams and bigrams, with ordered title rules supplying training labels.

The [class report](../experiments/results/w3_intent_evaluation.md) gives 241 correct predictions out of 300 and macro F1 of 0.8465. Only 22 of 46 activity titles were recognized. Of the 24 misses, 21 went to the catch-all class, including WeTalk sessions and opening ceremonies. The activity rules omit these recurring names, which can teach the classifier to treat them as generic. Review these families on a separate development sample before changing rules.

## S3 (LSI), S5 (RRF) and S6 (rerank) on adjudicated W2

To complete the S0–S7 pipeline on the same 857-post W2 snapshot and 1,135 adjudicated judgments, we also ran S3 (LSI, 200 components), S5 (RRF of S2 and S4, k = 60) and S6 (bge-reranker-v2-m3, replace mode at depth 50, 1,500 chars) with the pinned local BGE weights. Because none of S3, S5 or S6 belonged to the judging pool (`S0, S1, S2, S4`), unjudged top-ten promotions score zero and top-ten judged coverage is reported explicitly.

| System | nDCG@10 | MRR@10 | P@5 | Recall@10 | Recall@100 | MAP | Direct by 10 | Judged@10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S3 LSI | 0.3123 | 0.4954 | 0.2720 | 0.3516 | 0.7079 | 0.3120 | 14/26 | 242/500 |
| S5 RRF (Hybrid) | **0.5443** | **0.6340** | **0.4160** | **0.5928** | **0.8000** | **0.4979** | 24/26 | 410/500 |
| S6 Rerank (depth 50) | 0.4872 | 0.6052 | 0.3880 | 0.5043 | **0.8000** | 0.4396 | 24/26 | 328/500 |

S5 achieves the highest nDCG@10 (`0.5443`), MRR@10 (`0.6340`), P@5 (`0.4160`) and MAP (`0.4979`) across all systems, outperforming S4 significantly (`+0.09566`, 95% CI `[+0.03751, +0.15609]`, `p = 0.00370`) and edging above S2 (`+0.06811`, `[+0.00141, +0.13551]`, `p = 0.05639`) despite lower coverage (`410/500` vs `500/500`). S3 trails the lexical and dense systems (`0.3123`, `242/500` judged), confirming why LSI is excluded from fusion on UIT. S6 scores `0.4872` (`−0.05714` vs S5, `p = 0.13669`) as top-ten coverage drops to `328/500`, although it improves informal queries (`N`) from `0.3300` to `0.4476`. See [full per-style tables and SHA-256 hashes](../experiments/results/w4_dev_s3_s5_s6.md).

## S7 with and without Intent Boost

On the same 50 adjudicated W2 dev queries, we ran S6 with BGE-M3 and bge-reranker-v2-m3 at depth 50, then applied the same metadata boost to both runs. For retrieval, the classifier trained on all 857 weakly labeled titles. The comparison used a minimum margin of 0.3 and 100 identical candidates per query.

| S7 | nDCG@10 | MRR@10 | P@5 | Recall@10 | Recall@100 | MAP | Mean ms | Median ms | p95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OFF (w = 0) | 0.4764 | 0.5933 | 0.3680 | 0.4924 | 0.8000 | 0.4129 | 3765.35 | 3762.95 | 4003.71 |
| ON (w = 0.1) | 0.4836 | 0.6033 | 0.3760 | 0.4974 | 0.8000 | 0.4234 | 3824.40 | 3759.73 | 4372.19 |

The mean paired nDCG@10 change was **+0.00722** (95% bootstrap interval [−0.00009, +0.02101], two-sided p = 0.18268). Four queries improved, 45 tied and one declined. D036 alone accounted for about 90% of the net gain. Both variants found a direct answer for 23 of 26 eligible queries in the top ten. Evidence for a consistent benefit remains limited.

Mean latency increased by 59 ms and p95 by 368 ms, while the median fell by 3 ms. Each setting ran once without warm-up, OFF first. This design cannot isolate classifier overhead. See the [per-style and per-query results](../experiments/results/w4_s7_intent/report.md) and [run settings](paired_and_blind_evaluation.md#recorded-w2-run-on-2026-12-22).

## Reproduction

Follow the [W2 reproduction guide](reproduction.md#4-rebuild-the-revised-w2-report) and check the [input hashes](../scripts/w4_inputs.json). Use the [adjudicated release](../data/eval/w2_dev_adjudicated/) for downstream comparisons. The [revised first round](../data/eval/w2_dev_first_round/) is public. Reconstruction also requires private historical judgments and rankings. The [Cranfield analysis](report_cranfield_analysis.md) uses a separate collection and protocol.
