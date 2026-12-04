# Tổng hợp

| Trạng thái | Tiêu chí | Số liệu | Yêu cầu |
|---|---|---|---|
| | **1. Thu thập dữ liệu (10đ)** | | |
| CHƯA ĐẠT | Số clip trong sources.csv | 9/10 | 10; ≥8 vẫn làm tiếp |
| CHƯA ĐẠT | Tổng số frame | 160 | 9×20 |
| ĐẠT | QCD-25 nguồn & giấy phép | 0 lỗi | 0 lỗi |
| CHƯA ĐẠT | QCD-27 quy cách frame | 1 lỗi | 0 lỗi |
| ĐẠT | Đủ 4 loại cảnh (mỗi loại ≥2) | đủ | ≥2 mỗi loại |
| ĐẠT | Đúng 2 overlap clip | 2 | 2 |
| | **2. Guideline v0 → v1 (10đ)** | | |
| ĐẠT | guideline_v0.pdf | PDF hợp lệ |  |
| CHƯA CÓ | guideline_v1.pdf | chưa có PDF hợp lệ |  |
| CHƯA CÓ | changelog có dòng ghi mã form | 0 dòng | ≥1 |
| | **Pre-label (Task 2)** | | |
|  | So sánh pre-label provisional | 20→22 track; cần human review | chưa phải human acceptance |
| | **3. Đo đồng thuận (12đ)** | | |
| CHƯA CÓ | Đồng thuận v0 | chưa chạy | make iaa-v0 |
| CHƯA CÓ | Đồng thuận v1 | chưa chạy | make iaa-v1 |
| CHƯA ĐẠT | Có cả v0 và v1 | thiếu | v0 + v1 |
| | **4. Edge case và form (13đ)** | | |
| CHƯA ĐẠT | Edge case có bằng chứng | 2 ca | ≥5 |
| CHƯA ĐẠT | Form đề xuất đã gửi | 0 form | ≥3 |
| CHƯA ĐẠT | Form được Approve | 0 form | ≥1 |
|  | Phân loại bất đồng | ?:1 · B:1 |  |
| | **5. Kiểm tra và quyết định (13đ) + Chất lượng nhãn (22đ)** | | |
| CHƯA CÓ | Phiếu QC 2 | reports/qc2_sheet.csv trống | ≥60 nhãn |
| CHƯA CÓ | So với team-gold | thiếu gold XML c02/c04 hoặc report có metric | gold + gold_compare |
| CHƯA CÓ | Memo 5 dòng (decision.md) | chưa tạo | make decide |
| | **6. Slide present (10đ)** | | |
| CHƯA CÓ | present.pdf | chưa có nội dung PDF hợp lệ |  |
| ĐẠT | Thư mục code/ (nộp kèm) | có |  |

**QUYẾT ĐỊNH: chưa đủ dữ liệu** (chưa có qc2_sheet.csv)
