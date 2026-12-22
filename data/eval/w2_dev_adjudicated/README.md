# W2 adjudicated development release

Use this release for the paired S7 experiment in #60. Both variants must use these same 50 queries and the W2 snapshot with 857 parent posts and URL-path IDs. Keep the [first round](../w2_dev_first_round/) for agreement calculations.

| File | SHA-256 of UTF-8 with LF endings |
|---|---|
| [queries_dev.tsv](queries_dev.tsv) | `655a82bc6d4bcc4cd7c5b4d01dba82f475bfda13af10578aa6a8db425f0dd0bc` |
| [qrels_dev.txt](qrels_dev.txt) | `90b96a763f4576bbfe69f5840e15a6dca130b04819647fdde765862b9bc10409` |
| [changes.tsv](changes.tsv) | `99a985405aeeff93d0634a529d9fec232ae155a4499734c1c67164e80af6850b` |

The 1,135 query–post keys are unchanged. Grades are 0 (906), 1 (181) and 2 (48). The two review passes changed 14 and two grades respectively. Applying only review29 in changes.tsv reconstructs the intermediate grades. Never append the ledger to qrels. Join by both QID and document ID.

B approved the decisions after AI-assisted review. D016 items 1.27, 1.29, 1.30 and 1.31 stayed at 1 because the program-specific diagrams give partial coverage. D018 items 0.147 and 0.158 both include Decision 790, Article 22, which identifies contacts when an exam cannot be attended. They received 1. Item 0.153 stayed at 0 because the personal deferral procedure does not address overlapping exams.

The second worksheet used mixed rating methods. This release incorporates adjudication and cannot be used to estimate pre-discussion agreement. No test queries are included.
