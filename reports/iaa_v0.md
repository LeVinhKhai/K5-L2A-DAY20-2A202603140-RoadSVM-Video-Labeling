# Báo cáo đồng thuận v0

## Clip c02

Người gán: teamA_c02_ann1, teamA_c02_ann2, teamA_c02_ann3

| Lớp | F1 | Số nhãn | Độ lệch vạch (px) | Đạt ≤5px |
|---|---|---|---|---|
| crosswalk | 0.000 | 52 | - | - |
| drivable | 0.325 | 200 | - | - |
| lane | 0.421 | 122 | 3.6 | ✔ |
| traffic_light | 0.197 | 762 | - | - |
| traffic_sign | 0.871 | 194 | - | - |

| Lớp · thuộc tính | Cohen's kappa | Số cặp | Đánh giá |
|---|---|---|---|
| drivable · area_type | 1.000 | 20 | tốt (≥0,8) |
| lane · color | 1.000 | 26 | tốt (≥0,8) |
| lane · kind | 1.000 | 26 | tốt (≥0,8) |
| lane · position | 0.556 | 26 | cần sửa quy tắc (<0,6) |
| lane · style | 1.000 | 26 | tốt (≥0,8) |
| traffic_light · color | 0.328 | 85 | cần sửa quy tắc (<0,6) |
| traffic_light · facing | 1.000 | 85 | tốt (≥0,8) |
| traffic_light · type | 1.000 | 85 | tốt (≥0,8) |
| traffic_sign · facing | 1.000 | 84 | tốt (≥0,8) |
| traffic_sign · group | 0.333 | 84 | cần sửa quy tắc (<0,6) |

- **F1 chung:** 0.322
- **Độ lệch vạch TB:** 3.6 px
- **Kappa TB:** 0.822
- **ID switch (giữa các người):** 1
- **Flicker (A→B→A, B chỉ 1 frame):** teamA_c02_ann1=0 (đổi 2 lần), teamA_c02_ann2=2 (đổi 6 lần), teamA_c02_ann3=0 (đổi 3 lần)

  - flicker teamA_c02_ann2: track 1 (lane.position) frame 8: other->L2->other
  - flicker teamA_c02_ann2: track 1 (lane.position) frame 9: L2->other->L2

## Clip c04

Người gán: teamA_c04_ann1, teamA_c04_ann2, teamA_c04_ann3

| Lớp | F1 | Số nhãn | Độ lệch vạch (px) | Đạt ≤5px |
|---|---|---|---|---|
| drivable | 0.033 | 120 | - | - |
| lane | 0.072 | 74 | 1.3 | ✔ |
| traffic_light | 0.190 | 98 | - | - |

| Lớp · thuộc tính | Cohen's kappa | Số cặp | Đánh giá |
|---|---|---|---|
| drivable · area_type | 1.000 | 2 | tốt (≥0,8) |
| lane · color | 1.000 | 4 | tốt (≥0,8) |
| lane · kind | 1.000 | 4 | tốt (≥0,8) |
| lane · position | 1.000 | 4 | tốt (≥0,8) |
| lane · style | 1.000 | 4 | tốt (≥0,8) |
| traffic_light · color | 1.000 | 14 | tốt (≥0,8) |
| traffic_light · facing | 0.000 | 14 | cần sửa quy tắc (<0,6) |
| traffic_light · type | 1.000 | 14 | tốt (≥0,8) |

- **F1 chung:** 0.139
- **Độ lệch vạch TB:** 1.3 px
- **Kappa TB:** 0.875
- **ID switch (giữa các người):** 0
- **Flicker (A→B→A, B chỉ 1 frame):** teamA_c04_ann1=0 (đổi 2 lần), teamA_c04_ann2=0 (đổi 3 lần), teamA_c04_ann3=0 (đổi 0 lần)


## 3 chỗ đồng thuận thấp nhất (đưa vào Task 5)

1. c02 · f1 · crosswalk = 0.000
2. c04 · kappa · traffic_light.facing = 0.000
3. c04 · f1 · drivable = 0.033

## Tổng 2 overlap clip (điền vào Sheet lớp)

| F1 | Độ lệch vạch (px) | Kappa TB | ID switch | Flicker |
|---|---|---|---|---|
| 0.230 | 3.0 | 0.816 | 1 | 2 |

## Phân tích 3 chỗ thấp nhất (Task 4 → đưa sang Task 5)

| # | Chỗ | Số đo | Hai cách hiểu trong nhóm | Loại | CR |
|---|---|---|---|---|---|
| 1 | c02 · `crosswalk` | F1 = 0.000 | Người vẽ toàn vùng vạch kể cả phần bị xe che, người chỉ vẽ phần thấy; frame bắt đầu/kết thúc track khác nhau (f09–f16 bị che) | B | CR-teamA-3 |
| 2 | c04 · `traffic_light.facing` | kappa = 0.000 (14 cặp) | Đèn nhìn chéo được gán `front` hay `side`; guideline v0 chưa định nghĩa góc | B | cần CR mới |
| 3 | c04 · `drivable` | F1 = 0.033 | Biên xa kéo tới cuối đường thấy được hay dừng sớm; biên hai bên dừng ở lề hay mép hàng xe đỗ | B | CR-teamA-2 |

Các chỉ số thấp khác: `traffic_light.color` kappa 0.328 ở c02 (đèn tắt 1 frame, CR-teamA-5) · `traffic_sign.group` kappa 0.333 ở c02 · `lane.position` kappa 0.556 ở c02 (flicker `position` của ann2 track 1, f08–f09) · `traffic_light` F1 ≈ 0.19–0.20 do hộp đèn chỉ 8–15 px nên lệch vài px là IoU < 0,5.

Đạt: độ lệch vạch 3.0 px (≤ 5 px), kappa TB 0.816 (≥ 0,8). Chưa đạt: F1 chung 0.230.
