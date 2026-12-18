# W2 candidate review notes

Use the QIDs in the [peer worksheet](../data/eval/test_peer_review.tsv). The notes below support query review only. Keep them separate from retrieval inputs and blind judging. The [protocol proposal](test_protocol_proposal.md) is still pending.

## Attachment questions

For T104–T128 and T150 use the [26 attachment checks](w2_attachment_evidence.md). The six follow-up checks were T111, T112, T117, T123, T125 and T127. Keep T113, T120, T126 and T128 open for clarification. In particular, check whether T120 actually requires the circular when the program page also supplies the code.

## Scope checks for X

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

## Other candidates

The original working sheet contains leads for 106 of the other 114 candidates. Some leads match generic terms only. Do not treat them as verified answers. The eight replacements T001, T063, T068, T069, T072, T100, T102 and T147 had no source lead in that sheet. Check their current wording and provenance in the peer worksheet.

| QID | Follow-up for the reviewer |
|---|---|
| T011, T012 | Look for lost-property procedures and grade appeals respectively. The tuition notice and graduate admissions session do not establish those procedures. |
| T024, T028 | Distinguish award criteria from committee appointments and the hospital directory from the course catalog. |
| T145 | Verify whether the exam postponement process allows medical certificates to be submitted online. An admissions document checklist does not resolve this. |
| T146 | Check semester 1 of 2026–27. The previous lead covers semester 2 of 2025–26. |
| T148 | Check the first graduation round of 2026. The previous lead covers the second round. |
