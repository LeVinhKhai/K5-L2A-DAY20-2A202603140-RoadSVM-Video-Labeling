# Báo cáo Lab Day 20 — Vai trò B

**Nguyễn Thanh Quang · 2A202603083 · teamA · 2026-12-04**

> Trạng thái tổng thể: **PARTIAL**. Có bằng chứng cho workspace, dữ liệu 8/9 clip, code/pre-label và các kiểm tra tự động. Round 1, CVAT review, gold, QC ≥60 và IAA vẫn chưa hoàn tất; không có kết quả nào được đánh dấu là con người đã duyệt.

## Git và Flow

- Nhánh đang dùng: `ThanhQuang`; HEAD `034f87c88fb594d162f287ed2d7a773c9247e040`. Sau `git fetch origin`, `origin/ThanhQuang` và `origin/main` tồn tại và cùng commit với HEAD; nhánh local track `origin/ThanhQuang`.
- Commit `481c18a` đã push lên `origin/ThanhQuang`. Draft PR [#1](https://github.com/LeVinhKhai/K5-L2A-DAY20-2A202603140-RoadSVM-Video-Labeling/pull/1) vào `main` đã mở để Khải xem xét; chưa merge. Candidate c07 vẫn không phải annotation cuối.
- File riêng `Flow_Lab_Day_20_latestupdates.html` không có trong workspace/Downloads. `docs/flow.html` ở HEAD mô tả 10 clip và overlap c01/c02; yêu cầu tiếp tục do người dùng gửi chỉ định clip B hiện tại c07/c02/c04/c05/c06. Không thay thế Flow bị thiếu bằng suy đoán. `team.json:n_clips` được giữ ở **10** theo cấu hình chuẩn; dữ liệu hiện có là 9 clip và `min_clips` là 8.

## Workspace và dữ liệu

- Python 3.11.9; venv `.venv` được tạo và cài `code/requirements-prelabel.txt`; Ultralytics 8.4.226, PyTorch 2.15.0+cpu, OpenCV 5.1.0.95.
- FFmpeg 9.1 có trong gói WinGet nhưng không nằm trong PATH mặc định; đã thêm vào PATH của tiến trình kiểm thử.
- CVAT local 2.74.1: `cvat-sdk==2.74.1` installed in `.venv`; SDK login succeeded as `ThanhQuang`. Project `Lab20` (ID 5) was created with `cvat/labels_road_v2.json`. Five tasks received 20 images each and candidate imports; task/job IDs: 29/29 (c07), 30/30 (c02), 31/31 (c04), 32/32 (c05), 33/33 (c06). Details and URLs are in `reports/cvat_lab20_setup.md`. Candidates are not human-reviewed; no final exports exist. No password, token, or cookie was saved.
- GPU: NVIDIA GeForce RTX 3050 4 GB, driver hiển thị CUDA 13.4. Torch trong venv là CPU-only; cài wheel CUDA 12.8 chính thức dừng lại trước khi tải gói 2.87 GB. Inference thực tế dưới đây chạy CPU.
- Tìm thấy 20 frame cho c01, c02, c03, c04, c05, c06, c07 và c09. c08 chưa tìm thấy trong các gói được rà soát. Các frame B c02/c04/c05/c06 lấy từ `Downloads/cvat_tasks_by_person.zip`; c07 chỉ dùng cho pre-label thử nghiệm. c09 lấy từ `D:\reviewer_or_extra` và chỉ dùng kiểm tra khả dụng dữ liệu; không dùng annotation của D. c01/c03 chỉ bổ sung cho kiểm tra dataset.
- Checker xác nhận 8 clip có frame đều đủ 20 ảnh, rộng 1280 px, tên đúng mẫu và giải mã được. Không có SHA-256 trùng trong các clip B đã kiểm; các cặp gần nhau theo perceptual hash ở c02/c07 là cảnh nối tiếp, cần phân biệt với frame trùng bằng mắt.
- `code/check_dataset.py`: **1 lỗi QCD-27** — thiếu `frames/c08`; cảnh báo 9/10 clip, 8 clip còn lại hợp lệ. Nguồn/giấy phép trong `sources.csv`, 2 overlap c02/c04 và phân bố cảnh đạt kiểm tra script. Thiếu c08 không chặn phần việc riêng B ở c07/c02/c04/c05/c06.

## Task 1 — Guideline test

- Đã xem c02 frame 11: giao lộ, nhiều đèn xanh, vạch qua đường và xe che một phần crosswalk.
- Ghi một ca chưa rõ vào `reports/edge_cases.csv`: polygon crosswalk có nên nối qua phần bị xe che hay chỉ theo phần nhìn thấy và dùng `occluded`. Đây là ghi nhận cần Coach/D xác nhận, không phải thay đổi guideline.
- Chưa tạo annotation CVAT một-frame; cần phiên CVAT đăng nhập để lưu đúng task/job và thực hiện chỉnh sửa theo luồng lớp.

## Task 2 — Pre-label c07

- Cập nhật `code/prelabel.py` để dùng riêng YOLO11s COCO cho đèn, YOLOv8s-OIV7 cho biển, nhận `--light-model`, `--sign-model`, `--imgsz` (mặc định 1280), và đưa YOLOP lên device được chọn. Mặc định mô hình/size khớp Flow mới.
- Chạy c07 với `imgsz=1280`, `conf=0.25`, ByteTrack, CPU. Model thực tế: `yolo11s.pt`, `yolov8s-oiv7.pt`, YOLOP `hustvl/yolop`; Ultralytics 8.4.226. YOLO phát hiện 51 hình đèn trong 20 frame, 0 biển; XML có 5 track đèn, 14 lane, 1 drivable, tổng 20 track. Crosswalk không có model tự động.
- Candidate: `cvat_export/teamA_c07_prelabel.xml`, CVAT for video 1.1, 20 frame; kiểm tra cấu trúc cho thấy không có điểm vượt kích thước ảnh.
- `check_tracks.py` tạo 71 gợi ý cần review: QCV-21 12, QCV-24 30, QCV-23 29. Đây là cảnh báo trên candidate, chưa khẳng định tất cả là lỗi thật.
- SHA-256 pre-label gốc: `8fe0741d335c1c1cdecb6ea312f40e95b68a4a2e4ee90ec0cfce60764212ef6f`. Tạo `reports/c07_warning_audit.csv` đủ 71 hàng (warning ID, clip/frame/track/label, loại cảnh báo, ảnh tham chiếu, nguyên nhân khả dĩ, đề xuất review, trạng thái HUMAN REVIEW REQUIRED); không tự sửa cảnh báo nào.
- Overlay nội bộ tại `.tmp_sheet/prelabel_c07_overlay.jpg`. Candidate chưa được import vào CVAT hoặc người gán nhãn sửa; chưa tạo XML fixed và chưa chạy `prelabel_acceptance.py`. Vì vậy không có số giữ/sửa/xóa/bỏ sót, tỷ lệ hoặc ID switch trước sửa đã được xác minh. Chi tiết ở `reports/prelabel_c07.md`.

## Round 1 — B và candidate hỗ trợ

- B chưa có XML Round 1 cho c02, c04, c05, c06. Không có annotation nào được tạo giả hoặc ghi đè.
- Đã tạo candidate tạm (không thuộc artifact nộp, nằm trong `.tmp_sheet/`): c02 9 track đèn + 8 lane + 1 drivable; c04 11 lane + 1 drivable, không có đèn/biển ở conf 0.25 hoặc 0.15; c05 10 lane + 1 drivable, không đèn/biển ở conf 0.25 hoặc 0.15; c06 10 lane + 1 drivable. Chưa người review. Candidate c02 cũ trong `cvat_export/` được giữ nguyên.
- Overlay xem nhanh ở `.tmp_sheet/prelabel_c02-c06_overlay.jpg` cho thấy cần kiểm thủ công biên drivable, vị trí/track lane, biển bị bỏ sót và track lifecycle. Candidate không phải annotation cuối.
- CVAT task/job IDs: all five Lab20 tasks were created, uploaded, and populated with candidate annotations. See `reports/cvat_lab20_setup.md`.

## IAA, gold, QC, slide

- Round 1 XML c02/c04 của ba annotator chưa sẵn có trong workspace; IAA v0/v1 chưa chạy trên dữ liệu thật.
- Guideline v1 đang là mẫu, chưa có form được Coach approve; không chốt team-gold c02/c04.
- c09 hiện chỉ có frame, không có XML annotation của D. QC2 sheet vẫn chỉ có header; chưa kiểm nhãn thật, không khai `checked_by` và không tính đủ 60.
- Chưa tạo số liệu gold comparison hoặc Slide 3 vì thiếu IAA/gold thật. Quyết định Release/Hold/Rework để C kết luận sau QC đủ điều kiện.

## Reviewer automation đã chuẩn bị

- `code/reviewer_workflow.py compare` nhận từ 2 XML trở lên, ghép hình học theo ngưỡng hiện có, tạo queue bất đồng geometry/attribute/missing-extra và overlay frame bất đồng nếu có ảnh tương ứng. Công cụ chỉ đọc XML.
- `code/reviewer_workflow.py qc-sample` tạo mẫu ngẫu nhiên tái lập theo seed, chỉ xuất phiếu trống; `error_code`, `severity`, `note`, `checked_by` được để trống. Chưa tạo mẫu QC thật do thiếu XML annotation hợp lệ.
- `iaa_video.py` hiện hỗ trợ ghép geometry, F1, lane distance, kappa thuộc tính, ID switch và flicker. Chưa có đủ 3 XML overlap để tạo báo cáo thật.

## Kiểm tra đã chạy

- `hand_check.py`: **TẤT CẢ ĐÚNG**.
- `selftest.py`: **TẤT CẢ ĐẠT** (dữ liệu tổng hợp; 16 mục).
- `prelabel.py --help` (bao gồm alias `--yolo`), `compileall`, kiểm tra XML c07: đạt.
- `check_tracks.py` c07: 71 cảnh báo; audit 71 hàng được tạo, chờ review bằng mắt.
- `check_dataset.py`: chưa đạt do thiếu c08; cảnh báo dataset 9/10 clip.

## Files changed/created

- Sửa: `code/prelabel.py`, `reports/check_dataset.md`, `reports/edge_cases.csv`; `team.json` giữ `n_clips=10` (không thay mục tiêu chưa được phê duyệt).
- Tạo: `code/audit_prelabel_warnings.py`, `code/reviewer_workflow.py`, `cvat_export/teamA_c07_prelabel.xml`, `reports/check_tracks.csv`, `reports/check_tracks.md`, `reports/c07_warning_audit.csv`, `reports/prelabel_c07.md`, báo cáo này.
- `.venv`, model weights, frames và overlay đều nằm ngoài commit theo `.gitignore`. Không có token, password, cookie, frame hay model weight nào được stage.

## Trạng thái theo rubric

| Hạng mục | Trạng thái | Bằng chứng / blocker |
|---|---|---|
| Workspace, nhánh, kiểm tra code | DONE / PARTIAL | `ThanhQuang` track `origin/ThanhQuang`; kiểm tra cơ bản pass. |
| Dataset | PARTIAL | 8/9 clip có frame; c08 thiếu, mục tiêu cấu hình 10. |
| Guideline test | PARTIAL | Đã xem c02 frame 11, ghi 1 ca chưa rõ; chưa có quyết định Coach/D. |
| Pre-label c07 | PARTIAL | Candidate imported into CVAT task 29; 71 warnings remain for visual review; no fixed XML or acceptance yet. |
| B Round 1 | HUMAN REVIEW REQUIRED | Five Lab20 tasks contain images and candidate annotations; visual review, fixes, and final XML exports remain. |
| IAA/team-gold | BLOCKED | Thiếu đủ Round 1/2 exports và guideline v1 được duyệt. |
| QC ≥60 | BLOCKED | Không có XML annotation c09 của D và chưa có nhãn được người kiểm; c08 cũng thiếu. |
| Slide 3 | BLOCKED | Chưa có metric IAA/gold thực tế. |
| Commit/PR | PARTIAL | `481c18a` đã push; draft PR #1 mở vào `main`, chờ Khải review. |

## Cần để tiếp tục đến hết

1. Review every frame in the Lab20 tasks, fix candidates in CVAT, export final XML, and run acceptance.
2. Bổ sung bộ frame c08 đúng nguồn.
3. Cần các Round 1/2 XML của overlap c02/c04 và XML D c09 để đo đồng thuận, chốt gold, QC và slide bằng dữ liệu thật.
4. Nhánh remote `ThanhQuang` đã tồn tại; khi có artifact hoàn tất và đủ bằng chứng, có thể push lên nhánh này và mở PR vào `main` để Khải duyệt.
