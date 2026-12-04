# So với team-gold

| Clip | Người gán | F1 | Precision | Recall | Kappa TB | ID switch |
|---|---|---|---|---|---|---|
| c02 | ann1 | 0.434 | 0.454 | 0.416 | 1.000 | 0 |
| c02 | ann2 | 0.946 | 0.954 | 0.938 | 1.000 | 0 |
| c02 | ann3 | 0.595 | 0.476 | 0.792 | 0.722 | 0 |
| c04 | ann1 | 0.707 | 0.854 | 0.603 | 0.889 | 0 |
| c04 | ann2 | 0.955 | 1.000 | 0.914 | 1.000 | 0 |
| c04 | ann3 | 0.432 | 0.453 | 0.414 | 1.000 | 0 |

- **F1 trung bình so với team-gold:** 0.678
- **Điểm F1 (13đ):** 6.62 (≤0,50 → 0đ; ≥0,85 → 13đ; ở giữa tính tỉ lệ)

## Gợi ý quyết định (theo qc2_sheet.csv)

- Mẫu kiểm: 61 nhãn · lỗi nặng 0 · lỗi chính 0.0% · lỗi nhẹ 1 · form chờ duyệt 0
- Điểm lỗi chính ≤ 5% (9đ): đạt
- **Release** — không có lỗi nặng, lỗi chính 0.0% ≤ 5%, không còn ca chờ duyệt
