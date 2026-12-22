# UIT mixed-source test protocol (#56, #57)

**Candidate review only.** B prepared option B for review. All 142 retained questions have confirmed wording. The team still needs to confirm course eligibility and record the freeze. Under option A, replace generated questions with independently sourced questions and repeat review.

## Audit trail

Start with the [150 original rows](../data/eval/test_peer_review.tsv). Join the [decision ledger](../data/eval/test_candidate_decisions.tsv) by QID, then use the [142 retained rows](../data/eval/test_candidates_142.tsv) for the current wording. The ledger records the original source and action. The candidate sheet records the source of the current text. T015 and T055 changed source groups. The group field combines both AI origin tags for reporting.

| Action relative to the original worksheet | Count |
|---|---:|
| KEEP | 79 |
| EDIT | 22 |
| REPLACE | 35 |
| RELABEL without wording change | 6 |
| DROP | 8 |

- First half (#56) excluded T008, T012, T016, T036, T037, T049, T064 and T071. T004, T009, T011, T014 and T017 became X. T013 stays N.
- Second half retained the 47 initial KEEP decisions at the peer-review stage. The [28 CHECK decisions](w2_check_proposals.tsv) contributed 10 keeps, 16 edits and two replacements.
- Follow-up review replaced T019, T031, T045, T063, T068 and T069 and edited T046, T057, T059 and T077. T063 changed from N to A. T025, T026, T035 and T140 stayed unchanged.
- An earlier review replaced T129–T133 with campus questions. T134 and every style in the preceding 142-row version are unchanged. B [approved these five phrasings](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7885189354). The separate #68 rewrites are excluded.
- On 21 December Bảo approved W2 HTML-based replacements for T023 (K), T027 (K) and T044 (Q) and retained T074 (N) verbatim. All four retain their original AI provenance.

- Bảo supplied and approved student question 03 verbatim for T055 (Q). Its source is user-reported. The original post URL and date were not supplied. The original AI draft remains in the peer worksheet.

- Bảo approved student posts 06 and 08 verbatim for T002 (N) and T010 (T). The peer sheet retains the prior posts. The new source descriptions are user-supplied, without post URLs or dates. Before judging, verify the meaning of ĐHT and whether the K2025 notice applies to T010. Wording approval alone does not establish relevance.

- Bảo approved an AI-generated replacement for T015 (T) on the expected timing of English exemption results in round 3 of semester 2, 2025–2026. The original student question remains in the peer worksheet.

- The W2 review sheet records 15 wording decisions by `bdgb`. T001, T030, T039, T142 and T145 were replaced, T081 was edited and nine texts retained. Five retained X labels remain RELABEL relative to the peer sheet. Later approvals for T002, T010 and T015 take precedence over the deferred entries.
- In the next W2 review, `bdgb` retained 13 texts, edited T105 and T148 and replaced T028, T048, T052, T056, T092 and T141. T056 uses the reviewer’s shortened wording. All labels stayed unchanged. The ledger compares against the original peer sheet, so T077 and T101 remain EDIT.
- In the 83-question W2 sheet, `bdgb` confirmed 23 decisions, retaining 19 texts including T003 and T006, editing T038 and replacing T047, T051 and T143. All labels stayed unchanged.
- Following the TSV review, `bdgb` explicitly approved all 60 remaining questions unchanged in chat. This completes wording confirmation for 142 of 142 retained questions. No labels, sources or original reviewer assignments changed.

- In the final review, `bdgb` retained 36 texts unchanged, edited T031, replaced T043 and relabeled T121 from A to Q without changing its text. T031 remains REPLACE relative to the original worksheet. Hoang reviewed its earlier version. Existing wording credits remain for unchanged texts.

## Candidate version W2-142-8906d232c767

The current distribution is K 27, Q 29, N 22, T 22, A 27 and X 15. The version suffix uses the first 12 characters of the candidate file SHA-256. Compute hashes on UTF-8 text without a BOM and with LF line endings.

| Reviewed input | SHA-256 |
|---|---|
| `test_candidates_142.tsv` | `8906d232c767e59826b1adcaa3b13d1d34a2fbca60cdacf91df5aa3ed737a3ea` |
| `test_candidate_decisions.tsv` | `6a682ed67970c54f0c86ae7c1d917dfb7ed53b4ccb846c82b6201027c4ea9f73` |
| `test_peer_review.tsv` | `ea4dddd896ca7aa04c03224305fbade7ce1113d55b88e02ab5b441a0ec8ede27` |
| `docs.jsonl` | `2c22fdd0138e946c156bc4dc7bcd1acf981d64ab9e2f86faf0d04e8839b50f4b` |

The duplicate check normalized case, accents, punctuation and spacing across candidates, pilot and development queries. It found no exact matches. Related intents can still share documents. The 11 overlaps with the older test version are T003, T004, T005, T006, T007, T009, T011, T013, T014, T017 and T018. Record this prior exposure when reporting results.

## Release criteria

1. Record the team decision and reviewers in #56. Individual label review has been reported. Check the final wording record, privacy, source, overlap and [W2 evidence](test_query_review_w2.md) separately. Resolve uncertain scans or diagrams before assigning final grades.
2. Follow the [judging guidelines](judging_guidelines.md). Archive a manifest with eligible IDs, source counts, file hashes and fixed system configurations. Eleven texts overlap the 18 legacy questions. Keep releases separate even when QIDs coincide.
3. Run fixed systems once after freeze. Keep answer keys private. Report the [evaluation method](report_test_methodology.md) and recalculate counts on the released version. If approval is incomplete, report test evaluation as pending.

## Reviewer evidence and unresolved wording

The ledger's `reviewer` identifies the person who reviewed the original candidate or decision. It does not confer approval of the final version. Kiên reviewed T076–T150 in the peer worksheet, including 28 CHECK rows. Hoàng [reported the first-half decisions](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7882896930) for the non-generated entries and drops, then [confirmed T013 and nine revisions](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7885916071). For 44 original AI rows with retained QIDs, [the group confirmation](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7883995354) does not name the individual reviewer. These rows say `unconfirmed`. Record a name when evidence becomes available.

`wording_confirmed_by` records explicit confirmations of current text only. Bảo confirmed T002, T010, T015, T023, T027, T044, T055, T074 and T129–T133. The ledger records 120 confirmations as `bdgb`, 13 as `Bao` and 9 as `Hoang`. The eight dropped rows say `n/a`. Neither field freezes the mixed-source set.

### Comparison with [#68](https://github.com/DoanQuocKien/LUMEN/pull/68)

The eight draft rewrites were compared by QID against an earlier 142-row sheet. None were applied from #68. Later W2 reviews changed several of those candidates.

| QID | Recommendation for review |
|---|---|
| T045 | Keep #57. The draft asks about refunds instead of withdrawal eligibility after the adjustment deadline. |
| T046 | Keep #57. The draft omits low enrollment and the adjustment period and asks about switching subjects. |
| T057 | Keep #57. Applicant eligibility differs from who sets the criteria. |
| T048 | Keep the reviewed question about the form for domestic credit recognition. The earlier exchange-program step was replaced. |
| T053 | Equivalent contact request for an impersonation call. Optional phrasing change. |
| T055 | Keep the student post. The #68 proposal applies to the superseded AI draft. |
| T056 | Keep the reviewed class meeting attendance question. The volunteer-credit draft was superseded. |
| T060 | Equivalent location request for a missed health check. Optional phrasing change. |

Keep AI provenance for any adopted rewrite and obtain fresh confirmation for the new text.
