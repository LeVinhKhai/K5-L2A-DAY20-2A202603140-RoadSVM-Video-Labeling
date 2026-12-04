# Đánh giá pre-label · clip c07

- Model: YOLO11s + YOLOv8s-OIV7 + YOLOP
- File pre-label: `teamA_c07_prelabel.xml` · file đã sửa: `teamA_c07_ann3.xml`
- Số track pre-label xét: 8 (10 track đầu)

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

## 3 chỗ model bỏ sót (điền tay, đưa vào edge_cases.csv)

- c07 track 10 (traffic_light) frame 0–19: <mô tả vì sao model bỏ sót>
- c07 track 3 (traffic_light) frame 0–19: <mô tả vì sao model bỏ sót>
- c07 track 5 (drivable) frame 0–19: <mô tả vì sao model bỏ sót>

## Chốt pre-label cho Round 1 (2 dòng lý do)

1. 
2. 
