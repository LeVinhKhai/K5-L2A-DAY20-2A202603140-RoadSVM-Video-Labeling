# Tổng hợp

> Mục 1 (frame, QCD-27) lấy theo `reports/check_dataset.md` (chạy trên máy có đủ 9 thư mục `frames/`: 9 × 20 frame, 1280 px, 0 lỗi). Ảnh không nằm trong repo nên chạy lại `make report` trên máy thiếu ảnh sẽ báo sai mục này.

| Trạng thái | Tiêu chí | Số liệu | Yêu cầu |
|---|---|---|---|
| | **1. Thu thập dữ liệu (10đ)** | | |
| CHƯA ĐẠT | Số clip trong sources.csv | 9/10 | 10; ≥8 vẫn làm tiếp |
| ĐẠT | Tổng số frame | 180 | 9×20 |
| ĐẠT | QCD-25 nguồn & giấy phép | 0 lỗi | 0 lỗi |
| ĐẠT | QCD-27 quy cách frame | 0 lỗi | 0 lỗi |
| ĐẠT | Đủ 4 loại cảnh (mỗi loại ≥2) | đủ | ≥2 mỗi loại |
| ĐẠT | Đúng 2 overlap clip | 2 | 2 |
| | **2. Guideline v0 → v1 (10đ)** | | |
| ĐẠT | guideline_v0.pdf | có |  |
| ĐẠT | guideline_v1.pdf | có |  |
| ĐẠT | changelog có dòng ghi mã form | 6 dòng | ≥1 |
| | **Pre-label (Task 2)** | | |
| ĐẠT | Đã chạy prelabel_acceptance | prelabel_c07 |  |
| | **3. Đo đồng thuận (12đ)** | | |
|  | F1 chung v0 | 0.230 |  |
| ĐẠT | Độ lệch đường vạch v0 | 3.0 px | ≤5 px |
| ĐẠT | Kappa TB v0 | 0.816 | ≥0,8 tốt; <0,6 sửa quy tắc |
|  | ID switch v0 | 1 |  |
|  | Flicker v0 | 2 |  |
|  | F1 chung v1 | 0.424 |  |
| ĐẠT | Độ lệch đường vạch v1 | 3.6 px | ≤5 px |
| CHƯA ĐẠT | Kappa TB v1 | 0.713 | ≥0,8 tốt; <0,6 sửa quy tắc |
|  | ID switch v1 | 0 |  |
|  | Flicker v1 | 0 |  |
|  | F1 v0 → v1 | 0.230 → 0.424 (+0.194) |  |
| ĐẠT | Có cả v0 và v1 | có | v0 + v1 |
| | **4. Edge case và form (13đ)** | | |
| ĐẠT | Edge case có bằng chứng | 10 ca | ≥5 |
| ĐẠT | Form đề xuất đã gửi | 6 form | ≥3 |
| ĐẠT | Form được Approve | 6 form | ≥1 |
|  | Phân loại bất đồng | A:1 · B:9 |  |
| | **5. Kiểm tra và quyết định (13đ) + Chất lượng nhãn (22đ)** | | |
| ĐẠT | Mẫu kiểm (nhãn) | 61 | ≥60 |
| ĐẠT | Lỗi nặng | 0 | 0 |
| ĐẠT | Lỗi chính | 0.0% (0) | ≤5%  → 9đ |
|  | Lỗi nhẹ | 1 |  |
|  | Lỗi dữ liệu (QCD) | 0 |  |
| ĐẠT | Form còn chờ coach duyệt | 0 | 0 |
|  | F1 trung bình so với team-gold | 0.678 |  |
|  | Điểm F1 (13đ) | 6.62 (≤0,50 → 0đ; ≥0,85 → 13đ; ở giữa tính tỉ lệ) |  |
| ĐẠT | Memo 5 dòng (decision.md) | đã điền đủ | make decide |
| | **6. Slide present (10đ)** | | |
| CHƯA CÓ | present.pdf |  |  |
| ĐẠT | Thư mục code/ (nộp kèm) | có |  |

**QUYẾT ĐỊNH: Release** — không có lỗi nặng, lỗi chính 0.0% ≤ 5%, không còn ca chờ duyệt
