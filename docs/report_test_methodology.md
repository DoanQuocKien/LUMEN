# Mixed-source test design

The original worksheet contained 12 student posts, five human proposals and 133 generated items. Review removed eight items. The remaining 142 candidates include 10 student posts (7.04%), four human proposals (2.82%) and 128 AI-origin questions (90.14%). The primary styles are K 27, Q 29, N 22, T 22, A 27 and X 15. T015 replaces a student post with a generated question based on W2 HTML. T055 uses a verbatim student question supplied by B in place of the AI draft. Source counts use the current candidate text. Some edits used W2 documents, which may increase lexical overlap. The combined score describes this mixture and cannot estimate performance on real student traffic.

Five X questions (T129–T133) now ask about UIT services. Related material in the 857 searchable posts did not resolve the specific requests. This finding is limited by missing attachment text. X describes the scope of the corpus. A pool with no grade 2 receives the separate flag `no_answer`, even if some documents earn grade 1.

After approval in [#56](https://github.com/DoanQuocKien/LUMEN/issues/56) and freeze, pool the top ten posts from each fixed system per query, deduplicate by parent post and judge blind on the 0–2 scale. Keep unresolved files pending. Apply nDCG@10, MRR@10, P@5, Recall@10, Recall@100 and MAP to the entire frozen set and each source group, reporting denominators and judged coverage. Report grade-2 hits at ten for queries with a known direct answer and count pools without one separately. Interpret the two small human groups descriptively. Compare systems on matched queries using paired bootstrap intervals and a two-sided randomization test for nDCG@10.

## Versions and interpretation

B approved three new questions based on W2 HTML (T023, T027 and T044) and kept the original T074. B approved T129–T133 in [#56](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7885189354). T134 stayed unchanged. [Team approval and the freeze](test_protocol_proposal.md) remain pending. No test rankings have been inspected.

Use all frozen QIDs for macro averages. Empty results and undefined ratios contribute zero. For nDCG use exponential gain and logarithmic discount. Grades 1 and 2 count as relevant for binary metrics. Score at most 100 results and treat unjudged hits as non-relevant for scoring while disclosing judged coverage.

Keep the [revised development results](https://github.com/DoanQuocKien/LUMEN/pull/70) separate. That run used 50 questions and 1,135 first-round pairs including 43 approved ratings for D040_v2 and D048_v3. The 240 pairs in #58 are a subset. Stratify the second review by rating method and record exposure to earlier grades and AI suggestions. A pooled coefficient would describe mixed methods.
