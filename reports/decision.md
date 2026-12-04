# Memo quyết định

```
Nhóm: teamA  Guideline: v1  Ngày: 04/12/2026  Dữ liệu: 9 clip / 180 frame (0 tự quay, 0 dashcam người thân, 9 Creative Commons)
Mẫu kiểm: 61 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 0.0% (0) · lỗi nhẹ: 2 · lỗi dữ liệu (QCD): 1
Đồng thuận (2 overlap clip): F1 0.23 → 0.42, kappa 0.82 → 0.71, ID switch 1 → 0
Quyết định: Release — lý do: không có lỗi nặng, lỗi chính 0.0% ≤ 5%, không còn ca chờ duyệt
Rủi ro còn lại: kappa TB v1 0.713 < 0,8 — giảm vì v1 có thêm cặp `occluded` (CR-3) chưa thống nhất (crosswalk/traffic_light.occluded c02 = 0.000), `traffic_sign.group` c02 0.333, `lane.position` c02 0.556, `traffic_light.facing` c04 0.333; F1 v1 mới 0.424 (lane c04 = 0.000 vì chỉ ann1 còn gán vạch mờ); 2/9 clip đêm (c05, c07), chưa có mưa; 6 CR duyệt nội bộ nhóm (không có coach); QC 61 nhãn do B làm có hỗ trợ AI; team-gold ghép theo lớp từ bản đồng thuận cao nhất (c02, c04: ann2 + crosswalk ann1 / lane ann1).
```

## Lỗi theo mã

- QCD-27: 1
- QCV-23: 1
