# Đồng thuận v0 → v1

Overlap `c02`, `c04` · v0 = 3 bản độc lập Round 1 (A ann1, B ann2, C ann3) · v1 = cùng 3 bản sau khi sửa theo guideline v1 (A sửa ann1, D sửa ann2, E sửa ann3). Chi tiết: `iaa_v0.md`, `iaa_v1.md`; so team-gold: `gold_compare.md`.

| Chỉ số (tổng 2 clip) | v0 | v1 | Đánh giá |
|---|---|---|---|
| F1 chung | 0.230 | **0.424** | tăng +0.194 |
| Độ lệch vạch | 3.0 px | 3.6 px | cả hai ĐẠT ≤ 5 px |
| Kappa TB | 0.816 | 0.713 | giảm: v1 có thêm 2 cặp `occluded` (CR-3) chưa thống nhất, kappa = 0.000 |
| ID switch | 1 | **0** | hết |
| Flicker | 2 | **0** | hết (lane.position của ann2 đã sửa) |

## Phân tích bất đồng

1. **CR hiệu quả:** `traffic_light.color` c02 kappa 0.328 → **1.000** (CR-5) · `crosswalk` c02 F1 0.000 → 0.207 (CR-3, A thêm crosswalk) · `traffic_light` c04 F1 0.190 → **0.623** và `facing` c04 kappa 0.000 → 0.333 (CR-6) · `drivable` c04 F1 0.033 → 0.267 (CR-2).
2. **Còn thấp:** `occluded` của crosswalk/traffic_light c02 kappa 0.000 — CR-3 nói "bật occluded" nhưng không nói rõ frame nào, mỗi người bật một khác; `traffic_sign.group` c02 0.333 (chưa có CR); `lane.position` c02 0.556; `lane` c04 F1 0.000 vì theo CR-2 chỉ ann1 còn giữ 1 vạch mờ.
3. **Nếu bỏ 2 cặp `occluded` mới phát sinh,** kappa TB: c02 0.822 → **0.889** (tăng); c04 0.875 → 0.833 (giảm nhẹ vì v1 không còn cặp `lane` để so, 4 thuộc tính lane = 1.000 ở v0 biến mất).

## Bảng đầy đủ (sinh bởi `iaa_video.py --compare v0 v1`)

| Clip | Chỉ số | Mục | v0 | v1 | Thay đổi |
|---|---|---|---|---|---|
| TOTAL | f1 | ALL | 0.2304 | 0.4241 | +0.194 |
| TOTAL | flicker | ALL | 2 | 0 | -2.000 |
| TOTAL | id_switch | ALL | 1 | 0 | -1.000 |
| TOTAL | kappa_mean | ALL | 0.8164 | 0.713 | -0.103 |
| TOTAL | line_dist_px | ALL | 3.0166 | 3.5893 | +0.573 |
| c02 | f1 | ALL | 0.322 | 0.3852 | +0.063 |
| c02 | f1 | crosswalk | 0.0 | 0.2069 | +0.207 |
| c02 | f1 | drivable | 0.325 | 0.3333 | +0.008 |
| c02 | f1 | lane | 0.4206 | 0.4773 | +0.057 |
| c02 | f1 | traffic_light | 0.1968 | 0.252 | +0.055 |
| c02 | f1 | traffic_sign | 0.8709 | 0.8709 | +0.000 |
| c02 | flicker | ALL | 2 | 0 | -2.000 |
| c02 | id_switch | ALL | 1 | 0 | -1.000 |
| c02 | kappa | crosswalk.occluded | - | 0.0 | - |
| c02 | kappa | drivable.area_type | 1.0 | 1.0 | +0.000 |
| c02 | kappa | lane.color | 1.0 | 1.0 | +0.000 |
| c02 | kappa | lane.kind | 1.0 | 1.0 | +0.000 |
| c02 | kappa | lane.position | 0.5556 | 0.5556 | +0.000 |
| c02 | kappa | lane.style | 1.0 | 1.0 | +0.000 |
| c02 | kappa | traffic_light.color | 0.3281 | 1.0 | +0.672 |
| c02 | kappa | traffic_light.facing | 1.0 | 1.0 | +0.000 |
| c02 | kappa | traffic_light.occluded | - | 0.0 | - |
| c02 | kappa | traffic_light.type | 1.0 | 1.0 | +0.000 |
| c02 | kappa | traffic_sign.facing | 1.0 | 1.0 | +0.000 |
| c02 | kappa | traffic_sign.group | 0.3333 | 0.3333 | +0.000 |
| c02 | kappa_mean | ALL | 0.8217 | 0.7407 | -0.081 |
| c02 | line_dist_px | ALL | 3.5893 | 3.5893 | +0.000 |
| c02 | line_dist_px | lane | 3.59 | 3.59 | +0.000 |
| c04 | f1 | ALL | 0.1388 | 0.463 | +0.324 |
| c04 | f1 | drivable | 0.0333 | 0.2667 | +0.233 |
| c04 | f1 | lane | 0.0721 | 0.0 | -0.072 |
| c04 | f1 | traffic_light | 0.1905 | 0.6234 | +0.433 |
| c04 | flicker | ALL | 0 | 0 | +0.000 |
| c04 | id_switch | ALL | 0 | 0 | +0.000 |
| c04 | kappa | drivable.area_type | 1.0 | 1.0 | +0.000 |
| c04 | kappa | lane.color | 1.0 | - | - |
| c04 | kappa | lane.kind | 1.0 | - | - |
| c04 | kappa | lane.position | 1.0 | - | - |
| c04 | kappa | lane.style | 1.0 | - | - |
| c04 | kappa | traffic_light.color | 1.0 | 1.0 | +0.000 |
| c04 | kappa | traffic_light.facing | 0.0 | 0.3333 | +0.333 |
| c04 | kappa | traffic_light.type | 1.0 | 1.0 | +0.000 |
| c04 | kappa_mean | ALL | 0.875 | 0.8333 | -0.042 |
| c04 | line_dist_px | ALL | 1.2984 | - | - |
| c04 | line_dist_px | lane | 1.3 | - | - |

Chi tiết: [iaa_v0.md](iaa_v0.md), [iaa_v1.md](iaa_v1.md)
