# Evaluation setup and first-round results

## Collections and scope

The UIT development experiment uses 857 posts from the 6 December W2 snapshot (622 CTSV and 235 DAA). Each ranking returns posts. A match inside an attachment maps back to its parent post. This snapshot uses URL-path IDs and predates the OCR merge for 440 scanned PDFs. Scores from the rebuilt corpus with hashed IDs require separate reporting.

We evaluate the same 50 development questions for every system. Each has one primary style: keyword phrases (K), natural questions (Q), informal or unaccented wording (N), time-sensitive questions (T), attachment-dependent questions (A), and out-of-scope requests (X). The development set includes synthetic drafts. The separate [candidate review](test_protocol_proposal.md) has no effect on development metrics. No test rankings enter this analysis.

## Mixed-source test design

The original worksheet contained 12 student posts, five human proposals and 133 generated items. Review removed eight items. The remaining 142 candidates include 10 student posts (7.04%), four human proposals (2.82%) and 128 AI-origin questions (90.14%). The primary styles are K 27, Q 28, N 22, T 22, A 28 and X 15. Editing preserves provenance. Some edits used W2 documents, which may increase lexical overlap. The combined score describes this mixture and cannot estimate performance on real student traffic.

Five X questions (T129–T133) now ask about UIT services. Related material in the 857 searchable posts did not resolve the specific requests. This finding is limited by missing attachment text. X describes the scope of the corpus. A pool with no grade 2 receives the separate flag `no_answer`, even if some documents earn grade 1.

After approval in [#56](https://github.com/DoanQuocKien/LUMEN/issues/56) and freeze, pool the top ten posts from each fixed system per query, deduplicate by parent post and judge blind on the 0–2 scale. Keep unresolved files pending. Apply the six metrics below to the entire frozen set and each source group, reporting denominators and judged coverage. Report grade-2 hits at ten for queries with a known direct answer and count pools without one separately. Interpret the two small human groups descriptively. Compare systems on matched queries using paired bootstrap intervals and a two-sided randomization test for nDCG@10.

The figures below describe the earlier dev run. [PR #70](https://github.com/DoanQuocKien/LUMEN/pull/70) tracks the revised 50-query run with 1,135 first-round pairs. Its 240-pair review sample is a subset. Document exposure to AI suggestions and previous grades before claiming independent human agreement.

## Pooling and agreement

For each query we pooled the top ten posts from S0 (Boolean), S1 (BM25), S2 (BM25F) and S4 (BGE-M3 MaxP). Deduplication by query and post produced 1,130 pairs. We retained 11 earlier judgments outside this union. Adding 385 reviewed pairs to 756 existing judgments gave 1,141 first-round pairs. AI assisted the initial labeling and B reviewed the grades. The independent worksheet hides rank, system and grade.

Grades are 2 for a direct answer, 1 for partial or related evidence, and 0 for an unhelpful post. Of 50 queries, 41 have at least one positive grade and 26 have a direct answer. The other 15 positive-only cases illustrate why retrieving something related and answering the question must be interpreted separately. An empty pool or a missing scan cannot establish corpus-wide absence.

The second-judge sample covers 240 pairs from 10 queries (20%). [Issue 58](https://github.com/DoanQuocKien/LUMEN/issues/58) reports AI proposals awaiting human review. No human agreement estimate is available. Record whether the second reviewer saw those suggestions. For an independent human rating, use a blank worksheet without suggestions or first-round grades. Then align the two original rating sets by query and post, compute unweighted Cohen’s kappa before discussion, and preserve both ratings. Report kappa as undefined when expected agreement is one. Adjudicate disagreements and rerun the evaluation before quoting final results.

## Measures

We macro-average across all 50 queries, including empty rankings and queries with no known positives. The primary metric is nDCG@10 with gain 2^grade − 1 and discount 1/log2(rank + 1). MRR@10, P@5, Recall@10/100 and AP treat grades 1 and 2 as relevant. P@5 always divides by five. AP divides the sum of precision at relevant ranks by all judged positives, using at most 100 returned posts. Undefined per-query ratios contribute zero. Unjudged hits count as non-relevant. At each recall tenth, we average each query’s best precision at or above that recall, assigning zero to unreachable levels.

The [first-round tables](../experiments/results/w4_dev_first_round.md) use the same queries and rankings for both judgment sets. The 95% percentile intervals resample queries. Two-sided paired randomization swaps scores within each query. Both use 10,000 draws and seed 0. The three adjacent comparisons in the reported sequence use unadjusted p-values and are exploratory.

## What changed when coverage improved?

With 756 judgments only 128 of S4’s 500 top-ten hits had labels, compared with 495 for S2. With complete top-ten coverage, S4 rose from 0.3629 to 0.4783 nDCG@10 and S2 fell from 0.5281 to 0.4486. Adding relevant posts can raise the ideal DCG even if the system’s own top ten barely change. S4 scored higher on 23 queries, lower on 18 and tied on nine. The mean paired difference (S4 minus S2) was +0.0296, with a 95% paired bootstrap interval of [−0.0786, +0.1433] and p = 0.62044. Differences use unrounded query scores. There is insufficient evidence to select a winner on this comparison. S2 still has higher MRR@10, while S4 has higher P@5. S0 returned no documents for 23 of 50 queries (46%).

Incomplete judgments can bias nDCG in either direction. The main-corpus analysis in [PR #65](https://github.com/DoanQuocKien/LUMEN/pull/65) uses OCR, canonical document IDs, the original 756 judgments and only the 39 queries with known positives. It reports S2 minus S4. Comparing its scores with these W2 results cannot isolate the effect of OCR or pooling.

Before adjudication, check [D040 and D048](report_error_analysis.md#two-annotation-issues-to-resolve). D040 needs a cohort and an HTML versus attachment check. D048 needs a search for badminton exam deferral because the recorded search concerns dance. These tables preserve both original queries and their first-round grades.

![First-round dev curves and style breakdown](../experiments/results/w4_dev_curves.png)

## Intent classification

We sampled 300 W2 posts using seed 42 and reviewed AI-assisted topic labels against the titles. The reviewer could see rule suggestions. We removed all training titles matching a reviewed title after case, whitespace and accent normalization. This left 548 training posts. A balanced LinearSVC uses sublinear TF-IDF word unigrams and bigrams, with ordered title rules supplying training labels.

The [class report](../experiments/results/w3_intent_evaluation.md) gives 241 correct predictions out of 300 and macro F1 of 0.8465. Only 22 of 46 activity titles were recognized. Of the 24 misses, 21 went to the catch-all class, including WeTalk sessions and opening ceremonies. The activity rules omit these recurring names, which can teach the classifier to treat them as generic. Review these families on a separate development sample before changing rules. The query-level S7 comparison remains open in [issue 60](https://github.com/DoanQuocKien/LUMEN/issues/60).

## Reproduction

Run from the repository root after installing the project and its requirements. The default command and the legacy `--dev-only` option both regenerate the development table and figure. No title classifier or corpus is needed to score the saved rankings.

```powershell
$env:PYTHONPATH = "src"
python scripts/report_w4_eval.py
```

Use a separate checkout for this historical experiment. The script overwrites the corresponding reports under `experiments/results/`. It checks each required file against [the SHA-256 manifest](../scripts/w4_inputs.json) before writing. Only CRLF is normalized to LF. A mismatch means the input differs from the archived run. Restore the matching snapshot and keep later adjudications separate.

- Use the original 50 queries and 756 judgments from `data/eval/queries_dev.tsv` and `data/eval/qrels_dev.txt` at commit `77bb9f2`.
- Place the private 1,141-pair file `dev_first.txt` and the four TREC runs `S0_w2_review.trec`, `S1_w2_review.trec`, `S2_w2_review.trec` and `S4_w2_review.trec` in `data/interim/`. Keep first-round grades private during independent judging. The public checkout alone cannot reproduce this experiment.
- These runs used depth 100 and the default W2 lexical configuration. S4 used local BGE-M3 revision `5617a9f`, batch size 4 and maximum length 512. The recorded figures used Matplotlib 3.11.2.
- To regenerate both reports, add the classifier and `data/eval/intent_titles_review.tsv` from [PR #61 at 4121753](https://github.com/DoanQuocKien/LUMEN/tree/4121753), supply the 857-post `data/processed/w2/docs.jsonl` and run `python scripts/report_w4_eval.py --with-intent`. The script checks these extra inputs only in this mode.

See the [UIT cases](report_error_analysis.md) and [standard Cranfield analysis](report_cranfield_analysis.md) for evidence at query level.
