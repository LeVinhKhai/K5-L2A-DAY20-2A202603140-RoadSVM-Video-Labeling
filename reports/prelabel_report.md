# Báo cáo pre-label (Task 2)

> Lệnh: `python3 code/prelabel_acceptance.py --pre cvat_export/teamA_c07_prelabel.xml --fixed cvat_export/teamA_c07_ann3.xml --model "YOLO11s + YOLOv8s-OIV7 + YOLOP" --first 10`

- Clip thử: `c07` (clip riêng ban đêm, giao lộ có đèn đỏ + nhiều biển + vạch qua đường; 20 frame 1280×720).
- Model theo lớp (`code/prelabel.py`, `imgsz=1280`, ByteTrack, chạy CPU/MPS):
  - Vạch làn / vùng xe chạy (`lane`, `drivable`): **YOLOP** (hustvl/yolop, BDD100K).
  - Đèn (`traffic_light`): **YOLO11s** (COCO, `conf=0.2`). Biển (`traffic_sign`): **YOLOv8s-OIV7** (Open Images, `sign-conf=0.1`).
  - `crosswalk`: không có model, gán tay.
- File trước sửa: `cvat_export/teamA_c07_prelabel.xml` (8 track: 1 drivable, 2 lane, 5 traffic_light). File sau sửa: `cvat_export/teamA_c07_ann3.xml` (11 track, C sửa trên CVAT).

## Tỉ lệ trên 10 track đầu (thực tế 8 track pre-label)

| Kết quả | Số track | Tỉ lệ |
|---|---|---|
| Giữ (accept) | 0 | 0% |
| Sửa (edit) | 3 | 38% |
| Xoá (delete) | 5 | 62% |
| Bỏ sót (missed, người vẽ thêm) | 8 | - |
| ID switch trước khi sửa | 0 | - |

| Lớp | Giữ | Sửa | Xoá | Bỏ sót |
|---|---|---|---|---|
| crosswalk | 0 | 0 | 0 | 1 |
| drivable | 0 | 1 | 0 | 1 |
| lane | 0 | 0 | 2 | 0 |
| traffic_light | 0 | 2 | 3 | 4 |
| traffic_sign | 0 | 0 | 0 | 2 |

## 3 chỗ model bỏ sót (đã có trong `reports/edge_cases.csv`)

1. `c07` `traffic_sign` (2 track, f00–f19): YOLOv8s-OIV7 trả 0 hình trên clip đêm; biển cấm và biển hiệu lệnh nhỏ (~17 px) bị ngược sáng → C vẽ tay.
2. `c07` `crosswalk` (1 track, f00–f19): không có model cho lớp này → luôn phải vẽ tay (liên quan EC-08, CR-teamA-3).
3. `c07` `traffic_light` (4 track): YOLO11s bắt được đèn sáng nhưng bỏ sót đèn tắt/khuất và đèn ở cột xa; 3 track đèn bị xoá vì chỉ là đốm sáng < 8 px hoặc đèn đường.

Ngoài ra 2 track `lane` của YOLOP bị xoá hết: ban đêm mặt đường tối, YOLOP vẽ vạch theo vệt đèn xe chứ không phải vạch sơn.

## Chốt pre-label cho Round 1 (2 dòng lý do)

1. **Dùng** pre-label cho `drivable` và `traffic_light`: 3/3 track được giữ lại đều chỉ cần sửa hình (38% sửa, 0 ID switch), tiết kiệm công vẽ khung và giữ ID ổn định qua 20 frame.
2. **Không tin** pre-label cho `lane` ban đêm, `traffic_sign` và `crosswalk`: 62% track bị xoá, 8 track phải vẽ thêm → người gán bắt buộc rà từng track và tự vẽ biển, vạch qua đường; clip đêm thì xoá lane của YOLOP rồi vẽ tay.
