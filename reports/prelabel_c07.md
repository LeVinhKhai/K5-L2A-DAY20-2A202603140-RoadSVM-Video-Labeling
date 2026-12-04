# Đánh giá pre-label · clip c07

Acceptance status: PROVISIONAL

> So sánh tự động chỉ là kết quả provisional; không xác nhận human review hay nghiệm thu chính thức.

- Model: YOLO11s + YOLOv8s-OIV7 + YOLOP + manual sign candidate
- File pre-label: `teamA_c07_prelabel.xml` · file đã sửa: `teamA_c07_signs_pending_review.xml`
- SHA-256 pre-label: `8fe0741d335c1c1cdecb6ea312f40e95b68a4a2e4ee90ec0cfce60764212ef6f`
- SHA-256 fixed: `231260857643cf3f051d6eb0e268221b56c82ab568154e1f345724779005bc7b`
- Số track pre-label xét: 20

| Kết quả | Số track | Tỉ lệ |
|---|---|---|
| Giữ (accept) | 20 | 100% |
| Sửa (edit) | 0 | 0% |
| Xoá (delete) | 0 | 0% |
| Bỏ sót (missed, người vẽ thêm) | 2 | - |
| ID switch trước khi sửa | 0 | - |

| Lớp | Giữ | Sửa | Xoá | Bỏ sót |
|---|---|---|---|---|
| drivable | 1 | 0 | 0 | 0 |
| lane | 14 | 0 | 0 | 0 |
| traffic_light | 5 | 0 | 0 | 0 |
| traffic_sign | 0 | 0 | 0 | 2 |

## 3 chỗ model bỏ sót (điền tay, đưa vào edge_cases.csv)

- c07 track 20 (traffic_sign) frame 0–19: <mô tả vì sao model bỏ sót>
- c07 track 21 (traffic_sign) frame 0–19: <mô tả vì sao model bỏ sót>
- <clip, frame, mô tả>

## Chốt pre-label cho Round 1 (2 dòng lý do)

1.
2.

> ⚠ Tỉ lệ sửa = 0: thường là chưa xem kỹ từng track (xem cảnh báo ở Task 3).
