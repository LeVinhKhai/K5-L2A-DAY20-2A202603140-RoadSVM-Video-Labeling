# Báo cáo đồng thuận v0 → v1

Overlap: `c02`, `c04` · 3 người gán độc lập: ann1 (A), ann2 (B), ann3 (C). Chi tiết theo lớp: `reports/iaa_v0.md`, số thô: `reports/iaa_v0.csv`, bảng tổng: `reports/bang_dong_thuan.csv`.

| Vòng | F1 | Độ lệch vạch (px) | Kappa TB | ID switch | Flicker |
|---|---|---|---|---|---|
| v0 (Task 4) | 0.230 | 3.0 ✔ | 0.816 ✔ | 1 | 2 |
| v1 (Task 6) | | | | | |

3 chỗ thấp nhất v0: c02 crosswalk F1 0.000 · c04 traffic_light.facing kappa 0.000 · c04 drivable F1 0.033 (phân tích ở cuối `reports/iaa_v0.md`).

> Task 6: chạy `make iaa-v1` rồi `make iaa-report` để ghi đè file này bằng bảng so v0 → v1.
