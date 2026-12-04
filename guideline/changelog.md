# Nhật ký thay đổi guideline v0 → v1

Mỗi dòng có mã form. Không sửa guideline bằng lời nói (−5 điểm). Lớp không có coach duyệt form: các CR được **duyệt nội bộ nhóm** (Guideline owner C + E, cả nhóm thống nhất) lúc 18:45 ngày 04/12/2026, căn cứ số liệu IAA v0 (`reports/iaa_v0.md`).

| Ngày giờ | Mã form | Mục guideline | Quy tắc cũ (v0) | Quy tắc mới (v1) | Ảnh hưởng nhãn đã gán | Duyệt |
|---|---|---|---|---|---|---|
| 04/12 18:45 | CR-teamA-1 | §2 đèn/biển | Hộp sát vỏ đèn; bảng đếm ngược để ở "ca chưa rõ" | Không gộp bảng đếm ngược vào hộp `traffic_light`; hộp chỉ ôm vỏ bóng đèn | `traffic_light` c02 (ann1 ~5 track phải thu hộp), c09 | Approve (sửa đề xuất: chọn "không gộp") |
| 04/12 18:45 | CR-teamA-2 | §2 lane, drivable | Vạch mờ / biên hẻm để mở | Lane mờ: gán khi thấy ≥ 3 frame liên tiếp, mất > 70% thì bỏ. Biên `direct` dừng ở mép trong hàng xe đỗ | `drivable` c04 (F1 v0 = 0.033), `lane` c04, c08 | Approve |
| 04/12 18:45 | CR-teamA-3 | §2 crosswalk | Bị che ≤ 5 frame giữ ID; crosswalk bị che kín để mở | 1 polygon bao toàn dải có căn cứ, không khoét, `occluded`; che kín > 5 frame → `outside` | `crosswalk` c02 (F1 v0 = 0.000), c07 | Approve |
| 04/12 18:45 | CR-teamA-4 | §2 drivable | `alternative` chưa có điều kiện | Chỉ làn cùng chiều, cùng mặt bằng, chuyển sang hợp lệ; không làn buýt / dải đỗ / khác tầng | `drivable` c02, c04, c09 (~1 track mỗi clip) | Approve |
| 04/12 18:45 | CR-teamA-5 | §3 quy tắc 5 | Không đổi qua lại giữa 2 frame | Tắt ≤ 1 frame giữ màu trước; `off` chỉ khi tắt ≥ 2 frame | `traffic_light.color` c07 f03 (sửa off → red), c05; kappa c02 = 0.328 | Approve |
| 04/12 18:45 | CR-teamA-6 | §2 đèn/biển | `facing` chưa định nghĩa | ≥ 50% mặt bóng → front; cạnh vỏ / < 50% → side; lưng → back | `traffic_light.facing` c04 (kappa v0 = 0.000), c02 | Approve |
