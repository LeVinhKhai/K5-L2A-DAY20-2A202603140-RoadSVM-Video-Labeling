# Báo cáo pre-label (Task 2)

> Chạy `python3 code/prelabel_acceptance.py --pre cvat_export/teamA_c07_prelabel.xml --fixed cvat_export/teamA_c07_prelabel_fixed.xml --model "YOLO11s + YOLOv8s-OIV7 + YOLOP" --first 10` rồi điền bảng vào đây.

- Clip thử: `c07` (clip riêng ban đêm, giao lộ có đèn chuyển đỏ sang xanh + nhiều biển + vạch qua đường; 20 frame 1280×720)
- Model theo lớp (chạy CPU, `imgsz=1280`, `conf=0.25`, ByteTrack):
  - Vạch làn / vùng xe chạy (`lane`, `drivable`): `YOLOP (hustvl/yolop)` (letterbox 640×384; candidate tạo 14 track `lane` + 1 track `drivable`)
  - Đèn / biển (`traffic_light`, `traffic_sign`): `YOLO11s (yolo11s.pt, COCO)` cho đèn (5 track / 51 hình) + `YOLOv8s-OIV7 (yolov8s-oiv7.pt)` cho biển (0 hình); `crosswalk` không có model tự động (gán tay)
- Kết quả candidate trước sửa (`cvat_export/teamA_c07_prelabel.xml`): 20 track tổng cộng; `check_tracks.py` ghi 71 gợi ý cần xem (12 QCV-21, 30 QCV-24, 29 QCV-23).
- Tỉ lệ trên 10 track đầu (CHỜ B chạy `prelabel_acceptance.py` sau khi sửa trên CVAT): giữ __ · sửa __ · xoá __ · bỏ sót __
- ID switch trước khi sửa (CHỜ B chạy `prelabel_acceptance.py`): __

## 3 chỗ model bỏ sót (CHỜ B + D chốt và đưa vào `reports/edge_cases.csv`)
1. (Gợi ý từ audit `c07`: biển báo giao thông — `YOLOv8s-OIV7` trả 0 hình trong `c07`)
2. (Gợi ý từ audit `c07`: vạch qua đường `crosswalk` — không có model tự động)
3. (Chờ B + D xác nhận ca bỏ sót cụ thể thứ 3 kèm clip/frame)

## Chốt pre-label cho Round 1 (2 dòng lý do — rà soát lại sau khi có số liệu từ `prelabel_acceptance.py`)
1. Dùng `YOLO11s + YOLOv8s-OIV7 + YOLOP` ở 1280 px vì đã dựng sẵn khung `drivable`, `lane`, `traffic_light` (20 track ở `c07`), giúp giảm công vẽ mới từ đầu.
2. Yêu cầu người gán nhãn bắt buộc rà soát lại từng track: vẽ bổ sung `traffic_sign` (hay bị sót trên đường VN), tự vẽ `crosswalk`, và nối/sửa các đoạn `lane` đứt quãng (QCV-21/24).
