# Relevance judging guidelines

## Pilot taxonomy

K is a keyword phrase. Q is a natural-language question. N tests informal spelling,
abbreviations or missing accents. T requires a specific period, notice number or
the latest applicable version. A requires information found only inside an
attachment. X represents a need outside the indexed corpus. Choose the main
retrieval difficulty. Secondary features may be noted when helpful.

Keep the original wording and provenance of real questions. Keep the
`llm-draft` tag for generated pilot/dev material. Reviewing a query does not
establish who contributed it. Generated drafts remain excluded from the official test
split unless the team approves the [mixed-source protocol](test_protocol_proposal.md)
in #56. The 142 rows in #57 are candidates.

## W2 candidate review and freeze

Keep the original source and QID through each edit. For a replacement from a different source, preserve the original in the decision ledger and record the new source on the candidate sheet. Record a replacement
separately from a label correction. Verify the new wording even when the
label stays the same. Review personal data, duplicate intent, overlap with
pilot and dev, dates and cohorts for T, and evidence inside attachments for A.
For X, search titles, bodies and available attachment text with synonyms.
A question about UIT can be X when the indexed snapshot lacks the requested
fact. Inspect nearby matches and flag plausible unread scans for review.
Recheck X after changes to OCR or corpus coverage.

If #56 is approved, record reviewers, eligible QIDs, wording, labels, sources,
corpus and query hashes, and system settings before running retrieval.
Keep the 18 legacy queries in a separate version. Never transfer judgments
by QID alone. Pool changed needs afresh. Keep query-review notes, source
groups, answers, system identities, ranks and previous grades off blind sheets.
Report sample sizes and metrics by source alongside the combined results.

## W1 pilot scope

For the W1 pilot, use the rows in `data/eval/queries_pilot.tsv` directly;
the QIDs intentionally have gaps. Corpus evidence refers to the 795-post
CTSV + DAA snapshot (docs.jsonl SHA-256
`d1f67c023bb4343e712fe84b7e3cf26ac4bd11e79f1498b637052bb43b8a1ec9`).
For X, review title, body and available attachment text using synonyms,
abbreviations and subject terms. Notes may identify near matches and why they miss the
need. Missing OCR or external files limit an absence claim to this snapshot's
searchable content. Recheck X labels when the corpus expands.

Two examples from that snapshot:

- P56 is A: the DAA post has an empty body; the attached registration guide
  gives the login steps and course-registration procedure.
- P62 is X: language requirements and mock TOEIC exams do not provide an
  external four-skills teacher near the dorm with suitable pricing.

## Judging a query–document pair

Judge each (query, post) pair by reading the post title, body **and** attachment text.

| Grade | Meaning | Example (query: "danh sách đăng ký HB KKHT HK1 2026-2027") |
|---|---|---|
| 2 | Directly answers the query: the post a student needs | "Thông báo số 2 về danh sách đăng ký HB KKHT HK1 2026-2027" |
| 1 | Related and partly useful: same topic, older or adjacent notice, or a regulation behind it | Notice số 1 of the same series; the HB KKHT regulation |
| 0 | Not useful | A scholarship from a different sponsor; an unrelated decision |

Rules:
- Judge without seeing which system retrieved the post or at what rank.
- For time-bound queries, an outdated semester counts as 1 at most.
- If you can't decide between two grades, choose the lower one and add a note.
- Mark a query `no_answer` if nothing in the pool deserves 2.
- Never copy student names or MSSV into notes.

Record the document ID and a brief reason. Check that the semester applies to
the scholarship or decision itself; the semester used to compute eligibility
can differ. For relative dates, use the collection date when available and
flag an ambiguous reference date. A missing attachment is insufficient evidence
to assign 0: leave the grade pending until the document can be inspected.

For A, verify that the attachment contains the answer after
checking the HTML body. A file or page reference can help reviewers. For X, check the indexed corpus. An empty retrieval
result does not establish X. A pool containing grade 1 but no grade 2 qualifies
as `no_answer` under the rule above and still contains related material.
