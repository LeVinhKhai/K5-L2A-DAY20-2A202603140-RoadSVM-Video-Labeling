# Báo cáo đồng thuận v1

## Clip c02

Người gán: teamA_c02_ann1, teamA_c02_ann2, teamA_c02_ann3

| Lớp | F1 | Số nhãn | Độ lệch vạch (px) | Đạt ≤5px |
|---|---|---|---|---|
| crosswalk | 0.207 | 74 | - | - |
| drivable | 0.333 | 120 | - | - |
| lane | 0.477 | 106 | 3.6 | ✔ |
| traffic_light | 0.252 | 774 | - | - |
| traffic_sign | 0.871 | 194 | - | - |

| Lớp · thuộc tính | Cohen's kappa | Số cặp | Đánh giá |
|---|---|---|---|
| crosswalk · occluded | 0.000 | 9 | cần sửa quy tắc (<0,6) |
| drivable · area_type | 1.000 | 20 | tốt (≥0,8) |
| lane · color | 1.000 | 26 | tốt (≥0,8) |
| lane · kind | 1.000 | 26 | tốt (≥0,8) |
| lane · position | 0.556 | 26 | cần sửa quy tắc (<0,6) |
| lane · style | 1.000 | 26 | tốt (≥0,8) |
| traffic_light · color | 1.000 | 107 | tốt (≥0,8) |
| traffic_light · facing | 1.000 | 107 | tốt (≥0,8) |
| traffic_light · occluded | 0.000 | 90 | cần sửa quy tắc (<0,6) |
| traffic_light · type | 1.000 | 107 | tốt (≥0,8) |
| traffic_sign · facing | 1.000 | 84 | tốt (≥0,8) |
| traffic_sign · group | 0.333 | 84 | cần sửa quy tắc (<0,6) |

- **F1 chung:** 0.385
- **Độ lệch vạch TB:** 3.6 px
- **Kappa TB:** 0.741
- **ID switch (giữa các người):** 0
- **Flicker (A→B→A, B chỉ 1 frame):** teamA_c02_ann1=0 (đổi 2 lần), teamA_c02_ann2=0 (đổi 2 lần), teamA_c02_ann3=0 (đổi 3 lần)


## Clip c04

Người gán: teamA_c04_ann1, teamA_c04_ann2, teamA_c04_ann3

| Lớp | F1 | Số nhãn | Độ lệch vạch (px) | Đạt ≤5px |
|---|---|---|---|---|
| drivable | 0.267 | 120 | - | - |
| lane | 0.000 | 10 | - | - |
| traffic_light | 0.623 | 164 | - | - |

| Lớp · thuộc tính | Cohen's kappa | Số cặp | Đánh giá |
|---|---|---|---|
| drivable · area_type | 1.000 | 16 | tốt (≥0,8) |
| traffic_light · color | 1.000 | 52 | tốt (≥0,8) |
| traffic_light · facing | 0.333 | 52 | cần sửa quy tắc (<0,6) |
| traffic_light · type | 1.000 | 52 | tốt (≥0,8) |

- **F1 chung:** 0.463
- **Độ lệch vạch TB:** - px
- **Kappa TB:** 0.833
- **ID switch (giữa các người):** 0
- **Flicker (A→B→A, B chỉ 1 frame):** teamA_c04_ann1=0 (đổi 1 lần), teamA_c04_ann2=0 (đổi 0 lần), teamA_c04_ann3=0 (đổi 0 lần)


## 3 chỗ đồng thuận thấp nhất (đưa vào Task 5)

1. c02 · kappa · crosswalk.occluded = 0.000
2. c02 · kappa · traffic_light.occluded = 0.000
3. c04 · f1 · lane = 0.000

## Tổng 2 overlap clip (điền vào Sheet lớp)

| F1 | Độ lệch vạch (px) | Kappa TB | ID switch | Flicker |
|---|---|---|---|---|
| 0.424 | 3.6 | 0.713 | 0 | 0 |
