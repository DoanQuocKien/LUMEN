# UIT mixed-source test protocol (#56, #57)

**Candidate review only.** B prepared option B for review. The team still needs to confirm course eligibility, approve the wording and record the freeze. Under option A, replace generated questions with independently sourced questions and repeat review.

## Audit trail

Start with the [150 original rows](../data/eval/test_peer_review.tsv). Join the [decision ledger](../data/eval/test_candidate_decisions.tsv) by QID, then use the [142 retained rows](../data/eval/test_candidates_142.tsv) for wording review. The source field describes the original row. The action describes what happened to it. All replacements in this version are AI-origin. The group field combines both AI origin tags for reporting.

| Action relative to the original worksheet | Count |
|---|---:|
| KEEP | 101 |
| EDIT | 20 |
| REPLACE | 16 |
| RELABEL without wording change | 5 |
| DROP | 8 |

- First half (#56) excluded T008, T012, T016, T036, T037, T049, T064 and T071. T004, T009, T011, T014 and T017 became X. T013 stays N.
- Second half retained the 47 initial KEEP decisions at the peer-review stage. The [28 CHECK decisions](w2_check_proposals.tsv) contributed 10 keeps, 16 edits and two replacements.
- Follow-up review replaced T019, T031, T045, T063, T068 and T069 and edited T046, T057, T059 and T077. T063 changed from N to A. T001, T025, T026, T035 and T140 stayed unchanged.
- An earlier review replaced T129–T133 with campus questions. T134 and every style in the preceding 142-row version are unchanged. B [approved these five phrasings](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7885189354). The separate #68 rewrites are excluded.
- On 21 December Bảo approved W2 HTML-based replacements for T023 (K), T027 (K) and T044 (Q) and retained T074 (N) verbatim. All four retain their original AI provenance.

## Release criteria

1. Record the team decision and reviewers in #56. Individual label review has been reported. Confirm final wording, privacy, source, overlap and [W2 evidence](test_query_review_w2.md) separately. Resolve uncertain scans or diagrams before assigning final grades.
2. Follow the [judging guidelines](judging_guidelines.md). Archive a manifest with eligible IDs, source counts, file hashes and fixed system configurations. Fourteen texts overlap the 18 legacy questions. Keep releases separate even when QIDs coincide.
3. Run fixed systems once after freeze. Keep answer keys private. Report the [evaluation method](report_test_methodology.md) and recalculate counts on the released version. If approval is incomplete, report test evaluation as pending.

## Reviewer evidence and unresolved wording

The ledger's `reviewer` identifies the person who reviewed the original candidate or decision. It does not confer approval of the final version. Kiên reviewed T076–T150 in the peer worksheet, including 28 CHECK rows. Hoàng [reported the first-half decisions](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7882896930) for the non-generated entries and drops, then [confirmed T013 and nine revisions](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7885916071). For 44 retained AI-origin rows, [the group confirmation](https://github.com/DoanQuocKien/LUMEN/issues/56#issuecomment-7883995354) does not name the individual reviewer. These rows say `unconfirmed`. Record a name when evidence becomes available.

`wording_confirmed_by` records explicit confirmations of current text only. Bảo confirmed T023, T027, T044, T074 and T129–T133. Other entries without explicit confirmation say `pending`, or `n/a` for drops. Neither field freezes the mixed-source set.

### Comparison with [#68](https://github.com/DoanQuocKien/LUMEN/pull/68)

The eight draft rewrites were compared by QID against the 142-row sheet. No wording changes were applied.

| QID | Recommendation for review |
|---|---|
| T045 | Keep #57. The draft asks about refunds instead of withdrawal eligibility after the adjustment deadline. |
| T046 | Keep #57. The draft omits low enrollment and the adjustment period and asks about switching subjects. |
| T057 | Keep #57. Applicant eligibility differs from who sets the criteria. |
| T048 | Equivalent request for the credit recognition step. Optional phrasing change. |
| T053 | Equivalent contact request for an impersonation call. Optional phrasing change. |
| T055 | Equivalent request for the university's loan confirmation procedure. Optional phrasing change. |
| T056 | Equivalent evidence requirement for volunteer credit. Optional phrasing change. |
| T060 | Equivalent location request for a missed health check. Optional phrasing change. |

Keep AI provenance for any adopted rewrite and obtain fresh confirmation for the new text.
