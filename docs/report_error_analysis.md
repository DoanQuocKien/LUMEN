# UIT retrieval errors on the revised W2 development set

**S2 missed one known direct answer in the top ten. S4 missed four, on different questions.** The two lists together contain a direct answer for all 26 questions with one in the pool. This is a diagnostic upper bound for those candidates. A combined ranking would still have to select and order ten posts without access to relevance grades.

## Where direct answers are lost

A direct hit requires a grade-2 post. The first three count columns partition all 50 queries by the best grade in their pool. The next two count queries with a direct hit by rank ten. Mean nDCG@10 includes every query in the style, even when it has no positive grades.

| Style | Direct available | Partial only | No positive | S2 direct hits | S4 direct hits | S2 nDCG@10 | S4 nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| K · keyword | 6 | 1 | 1 | 6 | 6 | 0.6356 | 0.5936 |
| Q · natural question | 6 | 4 | 0 | 5 | 5 | 0.3735 | 0.6441 |
| N · informal | 3 | 6 | 1 | 3 | 1 | 0.5207 | 0.0774 |
| T · time-sensitive | 6 | 2 | 1 | 6 | 5 | 0.6029 | 0.5746 |
| A · attachment | 5 | 1 | 0 | 5 | 5 | 0.7260 | 0.8828 |
| X · out of scope | 0 | 0 | 7 | 0 | 0 | 0.0000 | 0.0000 |
| **All** | **26** | **14** | **10** | **25** | **22** | **0.4762** | **0.4486** |

S2 placed a direct answer first on 13 questions and S4 on 10. Each system also placed a grade-1 post first on 12 questions. Binary MRR@10 gives full credit in all those cases. The ranks below use the stricter direct-answer criterion. A dash means no grade-2 hit in the top ten.

## Keyword and natural questions (K, Q)

| Query and need | S2 | S4 | What the ranking shows |
|---|---:|---:|---|
| D001 · health insurance renewal deadline | 2 | 10 | S4 leads with a tuition extension. The shared idea of an extension is insufficient without the insurance subject. S2 starts with card validity information. |
| D010 · notifying UIT about insurance bought elsewhere | 4 | — | S4 leads with a general handbook. S2 reaches the insurance update notice after a partially useful purchase announcement. |
| D012 · returning after a leave of absence | 7 | 1 | S2 leads with a WeTalk session about what to do next. S4 leads with a notice accepting applications to resume study. |
| D014 · proof of enrollment for military service deferral | — | 3 | S2 leads with a defense education schedule. S4 first offers residence confirmation, then finds the relevant student handbook at rank 3. |

D014 is the only grade-2 opportunity S2 missed. D010 is one of four missed by S4. The difference on Q also reflects ordering. For D012 alone, S4 scored 0.9731 against S2’s 0.1187. For these cases, a useful follow-up is to check whether the top result supports the requested action and the right administrative procedure.

### D018 · Overlapping exam times

Two posts include Decision 790, Article 22. Both give contacts for students unable to sit an exam. Neither explicitly describes a timetable clash, so the review awarded partial credit. The personal deferral procedure alone stayed at zero. The known relevant set grew from three to five posts in the second pass. S2 had both additions at ranks 9 and 7, increasing D018 nDCG@10 from 0.2346 to 0.3847. S4 had them at 22 and 23. Its top-ten gain stayed fixed while ideal gain rose, reducing nDCG@10 from 0.9010 to 0.6512. These shifts reflect judgment changes alone.

## Informal input (N)

Across ten queries, S2 achieved 0.5207 nDCG@10 and S4 achieved 0.0774. The three examples below cover all N queries with a judged direct answer.

| QID and input | S2 | S4 | Diagnosis |
|---|---:|---:|---|
| D023 · nop don phuc khao o dau v | 4 | — | S2 first retrieves exam regulations, graded 1. The student procedures post at rank 4 supplies the submission instructions. S4 ranks a broad ministry regulations page first. |
| D024 · bao luu 1 hk can giay to gi | 2 | 8 | Both systems find a notice accepting leave applications. S2 initially retrieves a scholarship notice containing the semester abbreviation. S4 starts with general regulations. |
| D025 · thieu drl thi lm sao | 5 | — | The first S2 hit concerns social-policy paperwork. The direct conduct-assessment notice appears only at rank 5. The first S4 hit is a collection of university regulations. |

Accent folding preserves the lexical overlap between “phuc khao” and “phúc khảo”. It cannot by itself expand “drl” into “điểm rèn luyện”. The ranking evidence suggests a vocabulary problem, but attribution would require paired runs with and without abbreviation expansion. Reviewing the first direct hit also exposes partial matches that binary MRR rewards.

## Time-sensitive input (T)

**D040_v2 · Which exam slot applies to MA003.Q11.LT?** The [2025 transfer cohort timetable](https://daa.uit.edu.vn/lich-thi-cuoi-ky-hoc-phan-2-hoc-ky-1-nam-hoc-2025-2026-lop-lien-thong-chinh-quy-khoa-2025) lists linear algebra on 6 March 2026 in **slot 5**. The [2024 cohort](https://daa.uit.edu.vn/lich-thi-cuoi-ky-hoc-phan-2-hoc-ky-1-nam-hoc-2024-2025-lop-lien-thong-chinh-quy-khoa-2024) has MA003.P11.LT in an evening slot. Both answers are visible in HTML. The revised question names the cohort and class code and moves from A to T.

S1 and S2 put the right timetable first. S4 put the previous cohort first (grade 1) and the correct one second (grade 2). All three receive reciprocal rank 1, but their nDCG@10 scores are 1.0000, 0.9832 and 0.7766 respectively. The original D040 allowed both timetables as direct hits. Its score mixed cohort ambiguity with the attachment comparison.

**D032 · Conduct evidence for semester 2 of 2025–26.** S2 ranks the conduct assessment notice first. S4 leads with a social-policy application notice in the correct semester and misses the direct answer in its top ten. Together with D040_v2, this shows why a date match alone cannot resolve the query. A reranking experiment should check topic and class identifiers alongside the semester.

## Attachment-dependent input (A)

After moving D040 to T, six A queries remain. S2 and S4 both find a direct answer for all five questions with one available. S1 finds none of those five in its top ten. S4’s higher nDCG here reflects rank positions and partial matches. D039 has only partial evidence in the pool.

| QID and need | S2 | S4 | Evidence and interpretation |
|---|---:|---:|---|
| D037 · remove a selected class | 1 | 1 | The HTML is empty. Section 4, step 3 of dkhp_doc_0.pdf identifies the Delete control. Both systems lead with the right guide. |
| D038 · VSTEP exemptions and graduation | 1 | 2 | Decision 956 covers the 2026 intake onward. Tables 2 and 5 address different parts of the question. A correct post still needs a cohort check. |
| D041 · recipients of the June–July 2025 UIT Global award | 5 | 1 | S2 leads with a 2026–27 program announcement. S4 leads with Decision 987/2025. A human checked the scan. Finding the correct post does not demonstrate that S4 read the count from the scan. |
| D042 · network and submission rules in computer labs | 1 | 1 | Article 8(6) of Decision 1139 supplies the instructions. Two other posts share a scan of Decision 135. Recheck those partial judgments during adjudication. |

## Out-of-scope input (X)

**D048_v3 · “Ở Thư viện Trung tâm ĐHQG-HCM, mỗi lần em được đặt phòng học nhóm tối đa mấy tiếng?”** The question asks for a per-booking time limit. The original badminton question overlapped with general exam deferral procedures. Six grade-1 posts gave S4 an nDCG@10 of 0.9877 on that original question despite the absence of a direct answer.

The revised pool contains 26 distinct posts. S0 returns nothing. S1 leads with a degree program, S2 with foreign-language requirements and S4 with dormitory registration. UIT student handbooks mention library access and an internal extension. Neither establishes a booking rule for the VNU-HCM Central Library. The [adviser instructions](https://ctsv.uit.edu.vn/bai-viet/thong-tin-va-huong-dan-danh-cho-co-van-hoc-tap) found in a separate corpus check apply to classroom meetings.

Four posts required an additional check of 15 attachment references. Three files appeared twice. Local Vietnamese OCR covered all 146 pages of the 12 distinct PDFs. The library references concerned facilities, learning materials and program requirements. No passage provided a booking procedure or time limit. All 26 grades are zero after this review. OCR supported the judgments and did not feed the search indexes.

All seven X queries now score zero for every system. For D048_v3, S0 returned nothing and S4 returned 100 posts with no positive judgments in the top ten. Both receive the same score. Evaluating refusal to answer would require an explicit decision rule and a separate measure of false answers and missed answerable questions. D002, D022 and D029 also lack positive judgments, but remain in scope pending further evidence.

See the [evaluation protocol](report_evaluation_section.md), [full results](../experiments/results/w4_dev_adjudicated.md) and [input inventory](reproduction.md#4-rebuild-the-revised-w2-report). These results use adjudicated dev grades.
