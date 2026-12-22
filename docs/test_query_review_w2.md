# W2 candidate review notes

The evidence notes and follow-up questions below describe the [original peer worksheet](../data/eval/test_peer_review.tsv). For the approved wording and labels, use the [142 candidates](../data/eval/test_candidates_142.tsv) and [decision ledger](../data/eval/test_candidate_decisions.tsv). The notes below support query review only. Keep them separate from retrieval inputs and blind judging. The [protocol proposal](test_protocol_proposal.md) is still pending.

## Follow-up on the 28 CHECK rows

The [proposed revisions](w2_check_proposals.tsv) cover all 24 time-sensitive and four attachment questions marked CHECK by C. The original sheet records C's decisions. The public table contains proposed wording and labels only. The answer key and evidence URLs stay private. Keep proposals out of test runs and blind rating sheets.

| Proposed action | Count | QIDs |
|---|---:|---|
| KEEP | 10 | T083, T084, T086, T088, T089, T095, T096, T098, T102, T146 |
| EDIT | 16 | T085, T087, T090–T094, T099–T101, T113, T120, T126, T128, T147, T148 |
| REPLACE | 2 | T097, T103 |

T097 points outside the captured 2025 schedule and overlaps D006. T103 asks for a deadline absent from the rollout notice. Both proposed replacements change the information need. The local revision assigns Q to T097 and T103, A to T090 and T094 because the details occur in attachments, and K to T120 because the code occurs in HTML. The [two revised dev queries](w2_dev_revisions.tsv) belong only to the 50-query development pool. All 28 retain generated provenance and remain ineligible under the current rule in #56. The 75 unreviewed rows and 47 KEEP decisions are unchanged.

Evidence uses the 857-post W2 snapshot identified in [the attachment notes](w2_attachment_evidence.md). Each source list starts with the parent page and includes the file link when applicable. The dates describe that snapshot. See also the [separate dev recheck](dev_recheck_w2.md).

## Attachment questions

For T104–T128 and T150 use the [26 attachment checks](w2_attachment_evidence.md). The six follow-up checks were T111, T112, T117, T123, T125 and T127. The [proposals](w2_check_proposals.tsv) addressed T113, T120, T126 and T128. The final set has 27 A questions, including T063, T090 and T094. T120 is K and T121 is Q because HTML also provides their answers.

## Scope checks for X

### Current T129–T133

The [current questions](../data/eval/test_candidates_142.tsv) retain X. Count distinct parent posts using the normalization below on titles, bodies and extracted attachment text only. These are topic or phrase matches. No direct answer was located in the inspected text. Recheck after OCR changes.

| QID | Search terms | Posts | Why the match falls short |
|---|---|---:|---|
| T129 | EAP, eduroam, Wi-Fi, wifi, 802.1X, PEAP | 5 | Wi-Fi mentions omit Android authentication settings. |
| T130 | mất vé, nhà xe, bãi xe, vé giữ xe, thẻ giữ xe, vé gửi xe | 3 | Parking instructions omit proof required after losing a ticket. |
| T131 | MATLAB, MathWorks | 2 | Course software lists omit licensing terms. |
| T132 | cầu lông, mượn vợt, thuê vợt, dụng cụ thể thao | 6 | Events and equipment advice give no racket loan location. |
| T133 | tủ gửi đồ, tủ đựng đồ, tủ cá nhân, ngăn tủ, locker, gửi đồ qua đêm | 1 | Accent folding matched “thư từ cá nhân”, unrelated to overnight storage. |

### Original worksheet scope checks

The following T129–T133 rows refer only to superseded wording. T134–T138 remain unchanged.

The table counts distinct parent posts in the 857-post W2 snapshot that contain at least one listed phrase. For each post, join the title, body, attachment filenames and extracted texts with spaces. Lowercase, remove accents, map đ to d and replace runs of non-ASCII-alphanumeric characters with a space. Match complete token sequences. Count each post once across the phrases for that row. The worksheet uses a narrower term list and reports individual counts.

Open the numbered posts to check the context. For example, folding can match “nha khoa” inside “nhà khoa học”. A term hit alone cannot determine a relevance grade. Scans without extracted text remain outside this check. Review plausible scans and general rules before concluding that an answer is absent.

| QID | Vietnamese search phrases | Posts | W2 parent links |
|---|---|---:|---|
| T129 | sản khoa, sổ trực, trực sản, hộ sinh | 11 | [1](https://ctsv.uit.edu.vn/bai-viet/thong-bao-nhac-nho-sinh-vien-ve-viec-tu-bao-quan-tai-san-ca-nhan-1) · [2](https://ctsv.uit.edu.vn/bai-viet/canh-bao-hinh-thuc-lua-dao-gia-mao-hoc-bong-du-hoc-quoc-te) · [3](https://ctsv.uit.edu.vn/bai-viet/chuc-nang-nhiem-vu-cac-phong-ban) · [4](https://ctsv.uit.edu.vn/bai-viet/nhap-hoc-dang-ky-ky-tuc-xa-dhqg-hcm) · [5](https://ctsv.uit.edu.vn/bai-viet/nhap-hoc-huong-dan-chuan-bi-ho-so-sinh-vien-ban-giay-danh-cho-tan-sinh-vien-he-tu-xa-qua) · [6](https://ctsv.uit.edu.vn/bai-viet/nhap-hoc-huong-dan-tao-ho-so-truc-tuyen-danh-cho-tan-sinh-vien) · [7](https://daa.uit.edu.vn/thong-bao-ve-viec-nhan-bang-tot-nghiep-dot-1-nam-2026) · [8](https://daa.uit.edu.vn/thong-bao-ve-viec-nhan-bang-tot-nghiep-dot-4-nam-2025) · [9](https://daa.uit.edu.vn/thong-bao-ve-viec-nhan-bang-tot-nghiep-dot-3-nam-2025) · [10](https://daa.uit.edu.vn/thong-bao-ve-viec-nhan-bang-tot-nghiep-dot-1-nam-2025) · [11](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) |
| T130 | hòa âm, đàn phím, nhạc viện | 1 | [1](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) |
| T131 | giờ bay, phi công, thực hành bay | 1 | [1](https://ctsv.uit.edu.vn/bai-viet/thong-bao-chuong-trinh-tang-ve-xe-buyt-mien-phi-danh-cho-sinh-vien-uit) |
| T132 | đi biển, neo cảng, hàng hải | 1 | [1](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) |
| T133 | thiết kế rập, máy may, rập may | 3 | [1](https://daa.uit.edu.vn/content/cu-nhan-nganh-cong-nghe-thong-tin-ap-dung-tu-khoa-18-2023) · [2](https://daa.uit.edu.vn/content/cu-nhan-nganh-cong-nghe-thong-tin-ap-dung-tu-khoa-19-2024) · [3](https://daa.uit.edu.vn/content/cu-nhan-nganh-cong-nghe-thong-tin-chuong-trinh-lien-thong) |
| T134 | thú y, ca tiêm, thú y viên | 1 | [1](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) |
| T135 | điêu khắc, portfolio | 1 | [1](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) |
| T136 | nha khoa, răng hàm mặt | 9 | [1](https://ctsv.uit.edu.vn/bai-viet/thong-bao-moi-sinh-vien-tham-du-le-khai-khoa-nam-2026-dhqg-hcm-voi-khat-vong-vuon-minh-cua) · [2](https://ctsv.uit.edu.vn/bai-viet/talkshow-4-gioi-thieu-dien-gia-ts-pham-hy-hieu-thanh-vien-phat-trien-grok-3) · [3](https://ctsv.uit.edu.vn/bai-viet/moi-sinh-vien-tham-du-chuong-trinh-khach-moi-cua-dai-hoc-quoc-gia-talkshow-cong-nghe-ket) · [4](https://ctsv.uit.edu.vn/bai-viet/chuc-nang-nhiem-vu-cac-phong-ban) · [5](https://daa.uit.edu.vn/thong-bao-nhan-don-nhap-hoc-lai-bao-luu-chuyen-nganh-song-nganh-thoi-hoc-hk-1-2026-2027) · [6](https://daa.uit.edu.vn/thong-tin-ve-khoa-hoc-chuyen-de-optimization-and-control-theory-and-applications-information) · [7](https://daa.uit.edu.vn/01-quyet-dinh-ve-viec-ban-hanh-quy-che-dao-tao-theo-hoc-che-tin-chi) · [8](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) · [9](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-dhqg-hcm) |
| T137 | thanh nhạc, thi hát, thu âm | 1 | [1](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-bo-gddt) |
| T138 | quy hoạch đô thị, mô hình vật lý | 2 | [1](https://daa.uit.edu.vn/quy-che-quy-dinh-dao-tao-dai-hoc-cua-dhqg-hcm) · [2](https://daa.uit.edu.vn/content/bang-tom-tat-mon-hoc) |

## Historical review prompts

The original working sheet contains leads for 106 of the other 114 candidates. Some leads match generic terms only. Do not treat them as verified answers. The eight replacements T001, T063, T068, T069, T072, T100, T102 and T147 had no source lead in that sheet. Consult the current candidate table for later changes. The following table preserves earlier review prompts.

| QID | Follow-up for the reviewer |
|---|---|
| T011, T012 | Look for lost-property procedures and grade appeals respectively. The tuition notice and graduate admissions session do not establish those procedures. |
| T024, T028 | Distinguish award criteria from committee appointments and the hospital directory from the course catalog. |
| T145 | Verify whether the exam postponement process allows medical certificates to be submitted online. An admissions document checklist does not resolve this. |
| T146 | The proposal targets the semester 1 notice for 2026–27. The previous lead covered semester 2 of 2025–26. |
| T148 | The proposal targets the first graduation round of 2026 and asks about collection hours. The previous lead covered the second round. |
