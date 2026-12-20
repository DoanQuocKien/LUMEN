# UIT evaluation on the revised 50-query development set

**S2 ranked a direct answer in the top ten for 25 of the 26 questions with a known answer. S4 did so for 22.** S2 also had the highest mean nDCG@10 (0.4683), while S4 had the highest precision at five (0.3880) and MAP (0.4251). The paired comparison leaves considerable uncertainty about the difference in nDCG.

| System | nDCG@10 | MRR@10 | P@5 | Recall@10 | Recall@100 | MAP |
|---|---:|---:|---:|---:|---:|---:|
| S0 Boolean | 0.0971 | 0.1455 | 0.0760 | 0.0913 | 0.1160 | 0.0656 |
| S1 BM25 | 0.3785 | 0.4974 | 0.2920 | 0.4061 | 0.5526 | 0.2980 |
| S2 BM25F | **0.4683** | **0.6015** | 0.3280 | 0.5089 | **0.7373** | 0.3900 |
| S4 BGE-M3 MaxP | 0.4545 | 0.5308 | **0.3880** | **0.5239** | 0.6943 | **0.4251** |

S4 scored higher than S2 on 21 questions, lower on 19 and tied on 10. The size of those differences matters. The mean paired difference (S4 minus S2) was **−0.0138** with a 95% paired bootstrap interval of **[−0.1122, +0.0863]** and a two-sided randomization p-value of **0.78792**. These results do not establish a winner. S0 returned no results for 25 of 50 queries.

![Precision–recall curves and mean nDCG by style for the 1,135 judgments](../experiments/results/w4_dev_curves.png)

## Collection and revisions

We ranked 857 posts from the 6 December W2 snapshot (622 CTSV and 235 DAA). Matches in attachments map to the parent post. This snapshot uses URL-path IDs and predates the corpus-wide OCR merge. The [separate OCR experiment](../experiments/results/w4_judged_coverage.md) uses mapped IDs and 39 queries with known positives. The two experiments differ in population and judgments as well as indexing.

The development set contains eight keyword phrases (K), ten natural questions (Q), ten informal or unaccented queries (N), nine time-sensitive queries (T), six attachment-dependent queries (A) and seven out-of-scope queries (X). It includes synthetic drafts. [PR #57](https://github.com/DoanQuocKien/LUMEN/pull/57) retained 142 of 150 candidates (10 student posts, four human proposals and 128 AI-origin questions). They remain separate under the [test eligibility protocol discussion](https://github.com/DoanQuocKien/LUMEN/issues/56). No test rankings enter these results.

Two queries were replaced and pooled again at depth ten per system. The other 48 retained their text, grades and rankings.

| Revision | Reason | Old pairs | New pairs |
|---|---|---:|---:|
| D040 → D040_v2 (A → T) | Specify the 2025 cohort and MA003.Q11.LT. The exam slot appears in HTML. | 28 | 17 |
| D048 → D048_v3 (X → X) | Ask about the maximum group-room booking time at the VNU-HCM Central Library. The original injury question overlapped with general exam deferral rules. | 21 | 26 |

We removed 49 original pairs and added 43 new ones. The resulting **1,135 judgments** cover all 1,124 distinct top-ten pairs and 11 retained pairs outside the current union. We judged both replacement pools independently of the original grades.

## Judgment quality and agreement

The revised pool contains 48 direct answers (grade 2), 177 partially useful posts (grade 1) and 910 unhelpful posts (grade 0). At query level, 26 questions have at least one direct answer, 14 have only partial evidence and 10 have no positive judgments. The last group includes all seven X questions and three in-scope queries. Absence of a positive grade in the pool alone cannot establish that a question is out of scope.

B reviewed the original AI-assisted judgments. On 2026-12-20, B approved all 43 AI-assisted replacement grades unchanged for the first round. For D048_v3, OCR of 12 distinct PDFs across four posts confirmed the four provisional zeros. This check informed judging only. The indexed text and saved rankings were unchanged.

The second-review sample covers 240 pairs from ten unchanged queries. [Issue 58](https://github.com/DoanQuocKien/LUMEN/issues/58) tracks the second review. No estimate of independent human agreement is available. The reviewer reported a mix of manual ratings, rule-based assignments and AI suggestions with varying levels of human review. Record exposure to prior grades and suggestions, exclude pending pairs and report unweighted Cohen’s kappa by method before adjudication. Preserve the first round and rerun evaluation on a separate adjudicated release.

## What changed the S2–S4 comparison?

| Evaluation stage | S2 nDCG@10 | S4 nDCG@10 | S4 − S2 |
|---|---:|---:|---:|
| Original 50, 756 judgments | 0.5281 | 0.3629 | −0.1652 |
| Original 50, 1,141 judgments | 0.4486 | 0.4783 | +0.0296 |
| Revised 50, 1,135 judgments | 0.4683 | 0.4545 | −0.0138 |

**Coverage.** With the original rankings fixed, adding 385 judgments raised S4 coverage from 128 to 500 of its 500 top-ten hits. S2 already had 495 covered. Newly judged positives can change both retrieved gains and the ideal score used to normalize them.

**Question revisions.** The more precise D040_v2 increased S2’s overall mean by 0.0197. S4 lost 0.0040 on that revision and 0.0198 when D048’s partial matches disappeared. These changes reflect the evaluation set. The retrieval algorithms stayed fixed. See the [case analysis](report_error_analysis.md) and [per-style tables](../experiments/results/w4_dev_first_round.md) for details. All differences use unrounded values.

## Measures and uncertainty

We macro-average over all 50 queries. Empty rankings and undefined per-query ratios contribute zero. nDCG@10 uses gain 2^grade − 1 and discount 1/log2(rank + 1). MRR@10, P@5, recall and AP credit both positive grades. P@5 always divides by five. AP sums precision at relevant ranks through depth 100 and divides by all judged positives for that query. Unjudged results count as non-relevant, which limits interpretation of MAP and Recall@100 below the pooling depth. The precision–recall curve averages the best precision at or above each recall tenth, with zero for unreachable levels.

The 95% percentile bootstrap intervals resample queries. Difference intervals resample paired score differences. Two-sided paired randomization swaps the two systems’ scores within queries. Both procedures use 10,000 draws with seed 0. The three adjacent comparisons in the results table use unadjusted p-values and are exploratory.

## Intent classification

We sampled 300 W2 posts using seed 42 and reviewed AI-assisted topic labels against the titles. The reviewer could see rule suggestions. We removed all training titles matching a reviewed title after case, whitespace and accent normalization. This left 548 training posts. A balanced LinearSVC uses sublinear TF-IDF word unigrams and bigrams, with ordered title rules supplying training labels.

The [class report](../experiments/results/w3_intent_evaluation.md) gives 241 correct predictions out of 300 and macro F1 of 0.8465. Only 22 of 46 activity titles were recognized. Of the 24 misses, 21 went to the catch-all class, including WeTalk sessions and opening ceremonies. The activity rules omit these recurring names, which can teach the classifier to treat them as generic. Review these families on a separate development sample before changing rules. The query-level S7 comparison remains open in [issue 60](https://github.com/DoanQuocKien/LUMEN/issues/60).

## Reproduction

Follow the [W2 reproduction guide](reproduction.md#4-rebuild-the-revised-w2-report) and check the [input hashes](../scripts/w4_inputs.json). The archived and revised files are separate. The [revised first round](../data/eval/w2_dev_first_round/) is public. Reconstruction also requires private historical judgments and rankings. The [Cranfield analysis](report_cranfield_analysis.md) uses a separate collection and protocol.
