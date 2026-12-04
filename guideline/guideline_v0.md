# Guideline v0 · Nhóm `teamA` · Road v2.0 (bản rút gọn cho dữ liệu của nhóm)

> Một trang. Guideline owner giữ file này. Mọi thay đổi sau Task 1 đi qua **form** → ghi vào `changelog.md` → bản mới ở `guideline_v1.md`.
> Nộp bản PDF: `guideline_v0.pdf`.

## 1. Lớp đã chọn (4–5 lớp) và lý do

| Lớp | Cách vẽ | Thuộc tính bắt buộc | Lý do chọn (có số liệu từ contact sheet) |
|---|---|---|---|
| `lane` | polyline | `type` (solid/dashed/double_solid/solid_dashed), `color` (white/yellow), `occluded` | vd: 7/10 clip có vạch làn |
| `drivable` | polygon | `occluded` | vd: 4/10 clip là hẻm không vạch |
| `traffic_light` | box | `color` (red/yellow/green/off/unknown), `occluded` | vd: ≥2 giao lộ có đèn |
| `traffic_sign` | box | `group` (cam/nguy_hiem/hieu_lenh/chi_dan/phu), `occluded` | vd: 2 đoạn nhiều biển |
| `crosswalk` *(tuỳ chọn)* | polygon | `occluded` | |

Không gán: xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các vật này che phần tử đường → đánh dấu `occluded` cho phần tử đó.

## 2. Năm quy tắc quan trọng nhất cho video

1. **Giữ ID:** vật còn trong cảnh thì giữ nguyên ID suốt clip.
2. **Bị xe máy che:** bị che ≤ __ frame liên tiếp và chắc là cùng vật → giữ ID cũ, đánh dấu `occluded`; không chắc → mở track mới và ghi `edge_cases.csv`.
3. **Kết thúc track:** khi vật ra khỏi khung hình (hoặc bị che quá __ frame) → đặt `outside` ở frame đầu tiên không còn thấy.
4. **Mở track mới:** chỉ khi xuất hiện vật mới / sau khi đã kết thúc track cũ theo quy tắc 3.
5. **Đổi thuộc tính theo thời gian:** chỉ đổi đúng tại frame thực tế đổi (vd đèn đỏ → xanh). Không để thuộc tính nhảy qua lại giữa 2 frame liền nhau.

Cách vẽ: vẽ ở **keyframe**, để CVAT nội suy; chỉ sửa frame bị lệch.

## 3. Vùng không gán

- Chữ giờ, tốc độ, toạ độ GPS in trên hình (góc: ____)
- Nắp capo / taplo xe ở mép dưới hình
- Vết bẩn, phản chiếu trên kính

## 4. Ca còn chưa rõ (cập nhật trong Task 1, chuyển sang `reports/edge_cases.csv`)

- [ ] Vạch đứt bị xe máy che hơn __ frame: giữ ID hay mở mới?
- [ ] Đèn đếm ngược: có gán là `traffic_light` không?
- [ ] Biển phụ dưới biển chính: gộp 1 box hay tách?
- [ ] Hẻm không vạch: mép `drivable` lấy theo mép bê tông hay theo vật cản?
