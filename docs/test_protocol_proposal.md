# Proposed amendment for the UIT test candidates (#56)

**Pending team approval.** The [judging guidelines](judging_guidelines.md) still exclude generated drafts from the official test split. This proposal changes neither eligibility nor the frozen data. Keep the [candidate worksheet](../data/eval/test_peer_review.tsv) separate from `queries_test.tsv`.

## What the team needs to decide

Option A preserves the existing rule. Replace generated questions with independently sourced student questions, then repeat peer review before running retrieval.

Option B retains the 150 candidates for a mixed-source evaluation, subject to course requirements and human review. The worksheet contains 12 trimmed student posts, 5 human proposals, 124 AI drafts and 9 AI replacements. Reviewing or editing a generated question does not change its origin. Some candidates were revised against W2 content. This can favor corpus vocabulary and overstate coverage.

## Proposed safeguards for option B

1. Record the team decision, date and reviewers in #56. Confirm that the course permits this change. If adopted, update the decision log, judging guidelines and report together before inspecting test rankings.
2. Have a human check each candidate against its source, dev overlap, duplicate intent, personal data and assigned style. Verify the date and cohort for T, the HTML and attachment evidence for A, and the search scope for X. Keep relevance grades blind. Resolve CHECK, EDIT and REPLACE rows and record the outcome. KEEP alone cannot establish eligibility.
3. Preserve a QID-to-source map and the original worksheet. Freeze only accepted queries, recalculate counts and record file hashes and the system configuration. If replacements change a question, verify its source and repeat review. Do not reuse judgments from a different question.
4. Report the student-post, human-proposed and generated subsets separately with sample sizes. Treat the small human subsets descriptively. Label any combined score as a mixed-source result. Do not infer performance on real student traffic from this mixture. Report unanswerable cases separately from answerable retrieval.
5. Run the fixed systems once after approval and freeze. Keep the pre-adjudication dev analysis separate. If approval or review is incomplete, report the test evaluation as pending.

## Draft decision-log row if adopted

| Date | Decision | Options considered | Reason | Owner |
|---|---|---|---|---|
| YYYY-MM-DD | Permit reviewed synthetic candidates for a separately disclosed mixed-source UIT evaluation under #56. Preserve original source tags and report subgroup counts and scores. | Replace all generated candidates with new student questions or retain reviewed candidates with provenance controls. | Independent student questions are scarce. Synthetic wording and corpus-informed edits limit external validity. | Team |

## Draft limitation for the report

The candidate set contained 12 trimmed student posts, 5 human proposals and 133 generated questions. Some generated questions were revised using W2 documents. This process may increase lexical overlap with indexed posts. The mixture does not estimate the distribution of real student searches. Report the final accepted counts and exclusions at freeze.
