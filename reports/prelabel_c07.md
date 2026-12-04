# Báo cáo pre-label c07 (candidate AI, chưa nghiệm thu)

> Trạng thái: **HUMAN REVIEW REQUIRED**. Đây là candidate tự động. Chưa có bản fixed do chưa thể vào CVAT để người gán nhãn xem từng track. Không dùng số liệu này như kết quả chấp nhận pre-label hoặc nhãn đã được con người duyệt.

## Thiết lập đã chạy

- Clip: `c07`, 20 frame, mỗi ảnh 1280×720, tên từ `teamA_c07_001.jpg` đến `teamA_c07_020.jpg`.
- Pipeline: YOLO11s COCO (`yolo11s.pt`) cho `traffic_light`; YOLOv8s OIV7 (`yolov8s-oiv7.pt`) cho `traffic_sign`; YOLOP từ `hustvl/yolop` cho `lane` và `drivable`.
- Ultralytics 8.4.226; PyTorch 2.15.0+cpu; `torch.cuda.is_available()` là `False`. Máy có RTX 3050 nhưng wheel CUDA chưa cài thành công, nên inference thực tế chạy CPU.
- YOLO inference size 1280; confidence 0.25; tracker ByteTrack; device CPU. YOLOP letterbox ảnh về 640×384 theo kiến trúc hiện tại trong code.
- Weights SHA-256: `yolo11s.pt` = `85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5`; `yolov8s-oiv7.pt` = `4663086e1b8edbc4202a9ec589b03195ed149ef8aa8bee4b503e0e35ff1731a`.

## Candidate output

- XML: `cvat_export/teamA_c07_prelabel.xml` (CVAT for video 1.1, 20 frame).
- Track: `drivable` 1, `lane` 14, `traffic_light` 5; 20 track tổng cộng.
- XML có 51 hình `traffic_light`; YOLO không trả hình `traffic_sign`. Pipeline không có model crosswalk.
- `code/check_tracks.py` ghi 71 gợi ý cần xem: QCV-21 mức chính 12, QCV-24 mức chính 30, QCV-23 mức nhẹ 29. Đây là cảnh báo trên candidate, chưa khẳng định mọi dòng là lỗi nhãn.

## Review chưa hoàn tất

- Overlay nội bộ `.tmp_sheet/prelabel_c07_overlay.jpg` đã tạo để kiểm tra nhanh clip. Lane, drivable và đèn cần xem phóng lớn trên ảnh gốc; chưa xác nhận box sát vật thể, polygon đúng ranh giới, lifecycle của track, màu đèn, thuộc tính, hoặc biển/crosswalk bị bỏ sót.
- Ưu tiên người review: cả 14 lane, đặc biệt track ngắt/quay lại hoặc chỉ tồn tại một frame; polygon `drivable` ở mọi frame; 5 track đèn và các điểm bắt đầu/kết thúc giữa clip; tìm biển và crosswalk trên cả 20 frame.
- Chưa tạo `teamA_c07_prelabel_fixed.xml`; chưa chạy `prelabel_acceptance.py`; chưa có số giữ/sửa/xóa/bỏ sót, tỷ lệ hoặc ID switch trước sửa đáng tin cậy. Chưa ghi nhận human-reviewed.

## Bước bàn giao

1. Tạo/mở task CVAT `teamA_c07_prelabel` với 20 frame theo thứ tự Lexicographical.
2. Import candidate; người review kiểm tra và sửa toàn bộ lớp, tự vẽ crosswalk khi bằng chứng rõ, ghi ít nhất ba miss thực tế nếu tìm thấy.
3. Export `cvat_export/teamA_c07_prelabel_fixed.xml`, chạy `code/prelabel_acceptance.py` với tên model thực tế ở trên, rồi cập nhật báo cáo bằng số liệu thật.

Candidate hiện chưa đủ điều kiện bàn giao như pre-label đã được con người nghiệm thu.
