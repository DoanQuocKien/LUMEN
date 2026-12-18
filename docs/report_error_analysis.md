# UIT retrieval cases on the W2 development set

These examples use the reviewed first-round pool. We selected contrasting outcomes from informal and attachment-related queries to diagnose failures. The first direct hit is the rank of the first grade-2 post within ten results. A dash means no such hit in the top ten. The metric tables also reward grade 1, so these ranks answer a stricter question.

## Informal input (N)

Across ten queries, S2 achieved 0.5207 nDCG@10 and S4 achieved 0.0774. The three examples below cover all N queries with a judged direct answer.

| QID and input | S2 | S4 | Diagnosis |
|---|---:|---:|---|
| D023 · nop don phuc khao o dau v | 4 | — | S2 first retrieves exam regulations, graded 1. The student procedures post at rank 4 supplies the submission instructions. S4 ranks a broad ministry regulations page first. |
| D024 · bao luu 1 hk can giay to gi | 2 | 8 | Both systems find a notice accepting leave applications. S2 initially retrieves a scholarship notice containing the semester abbreviation. S4 starts with general regulations. |
| D025 · thieu drl thi lm sao | 5 | — | The first S2 hit concerns social-policy paperwork. The direct conduct-assessment notice appears only at rank 5. The first S4 hit is a collection of university regulations. |

Accent folding preserves the lexical overlap between “phuc khao” and “phúc khảo”. It cannot by itself expand “drl” into “điểm rèn luyện”. The ranking evidence suggests a vocabulary problem, but attribution would require paired runs with and without abbreviation expansion. Reviewing the first direct hit also exposes partial matches that binary MRR rewards.

## Attachment-dependent input (A)

The seven recorded A queries averaged 0.6223 for S2 and 0.8960 for S4 on nDCG@10. The evidence source matters when interpreting that gap.

| QID and need | S2 | S4 | Evidence and interpretation |
|---|---:|---:|---|
| D037 · remove a selected class | 1 | 1 | The HTML is empty. Section 4, step 3 of dkhp_doc_0.pdf identifies the Delete control. Both systems lead with the right guide. |
| D038 · VSTEP exemptions and graduation | 1 | 2 | Decision 956 covers the 2026 intake onward. Tables 2 and 5 address different parts of the question. A correct post still needs a cohort check. |
| D041 · recipients of the June–July 2025 UIT Global award | 5 | 1 | S2 leads with a 2026–27 program announcement. S4 leads with Decision 987/2025. A human checked the scan. Finding the correct post does not demonstrate that S4 read the count from the scan. |
| D042 · network and submission rules in computer labs | 1 | 1 | Article 8(6) of Decision 1139 supplies the instructions. Two other posts share a scan of Decision 135. Recheck those partial judgments during adjudication. |

### Two annotation issues to resolve

**D040 — cohort ambiguity.** S4 returns the 2024 and 2025 transfer timetables at ranks 1 and 2. Both have grade 2, but the HTML lists an evening exam for MA003.P11.LT and slot 5 for MA003.Q11.LT. S2 has no direct top-ten hit. This is weak evidence for attachment retrieval because the answer is visible in HTML. Retaining the recorded labels but removing D040 from the A average gives 0.7260 for S2 and 0.8828 for S4 across six queries. Specify the cohort and revisit the style in the next dataset revision.

**D048 — scope mismatch.** The question concerns postponing a badminton exam after injury. Its notes describe a dance-exam search. General postponement rules and tournament notices received partial credit. This single query accounts for all positive S4 nDCG@10 in style X. Verify the badminton-specific terms and distinguish a course examination from a tournament before adjudication. A positive X score here reflects related material, not proof that the system detected an unanswerable question.

The [query inventory](../data/eval/queries_dev.tsv) records source details. See the [full first-round results](../experiments/results/w4_dev_first_round.md) for group sizes and uncertainty.
