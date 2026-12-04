# Guideline v1 · Nhóm `teamA` · Lab Ngày 20 (video Road)

**Phiên bản:** v1 (04/12/2026) = v0 + 6 form CR đã duyệt (`CR-teamA-1` … `CR-teamA-6`). Mỗi chỗ sửa có mã CR trong ngoặc vuông; chi tiết ở `changelog.md` và `reports/cr_forms.md`.
**Dựa trên:** Road v1.0 (Ngày 11) cho cách vẽ và thuộc tính, danh sách lớp Road v2.0 của đề Ngày 20.
**Phạm vi:** 9 clip (`c01`–`c09`) × 20 frame (4 s, 5 fps), camera trước trên ô tô hoặc xe máy, đường Việt Nam (7 ngày, 2 đêm `c05, c07`; overlap `c02, c04`). Xuất **CVAT for video 1.1**.
**Không gán:** xe máy, ô tô, xe tải, xe buýt, người đi bộ, xe đạp. Khi các vật này che phần tử đường thì bật `occluded` cho phần tử đó.

## 1. Lớp chọn (5) và lý do — giữ nguyên v0

| Label | Dạng | Thuộc tính | Lý do chọn |
|---|---|---|---|
| `lane` | polyline | position L1/R1/L2/R2/other · style solid/dashed · color white/yellow/other · kind single/double | 6/9 clip có vạch (rõ: `c01, c03, c06`; mờ: `c04, c08, c09`) |
| `drivable` | polygon | area_type direct/alternative | 3/9 clip hẻm / vạch mờ (`c04, c08, c09`) |
| `traffic_light` | rectangle | color red/yellow/green/off/unknown (**đổi theo frame**) · type · facing front/side/back | 4/9 clip giao lộ có đèn (`c02, c04, c07, c09`) |
| `traffic_sign` | rectangle | group prohibitory/mandatory/warning/information/supplementary/other · facing | 6/9 clip nhiều biển |
| `crosswalk` | polygon | — | ≥ 4/9 clip có vạch qua đường (`c02, c05, c07, c08`) |

## 2. Cách vẽ

- **lane:** tâm vệt sơn, từ gần ra xa; vạch đứt vẽ **một** polyline; đoạn bị che ngắn nối liền + `occluded`; lệch ≤ **5 px**; position tính theo làn đang đi.
  - **[CR-teamA-2]** Vạch mờ: chỉ gán khi nhìn thấy vệt sơn liên tục ở **≥ 3 frame liên tiếp**. Mất nét > 70% chiều dài hoặc chỉ còn vệt loang thì **không gán** `lane`.
- **drivable:** phần "đi được nếu đường trống"; không khoét lỗ quanh xe; không gồm lề, vỉa hè, thân xe mình.
  - **[CR-teamA-2]** Đường không có vạch mép mà có hàng xe đỗ sát lề: biên `direct` dừng ở **mép trong hàng xe đỗ**, không gồm dải đỗ và lề bê tông.
  - **[CR-teamA-4]** `alternative` chỉ gán cho làn **cùng chiều, cùng mặt bằng**, xe ego chuyển sang được hợp lệ: không bị vạch liền, lan can hay dải phân cách cứng ngăn, không phải làn xe buýt hoặc dải đỗ sát lề. Mặt đường khác tầng (dưới cầu vượt) **không gán**.
- **traffic_light / traffic_sign:** vẽ khi cao **≥ 8 px**; hộp sát vỏ đèn hoặc mép biển, không gồm cần treo; `color` = màu đang sáng trong frame; biển phụ vẽ hộp riêng (supplementary); biển in trên xe / phản chiếu không gán.
  - **[CR-teamA-1]** Bảng **đếm ngược** cạnh cụm đèn: **không gộp** vào hộp `traffic_light`, kể cả khi gắn chung khung. Hộp chỉ ôm vỏ các bóng đèn màu.
  - **[CR-teamA-6]** `facing`: thấy mặt bóng (kính màu) **≥ 50%** → `front`; chỉ thấy cạnh vỏ hoặc < 50% mặt bóng → `side`; chỉ thấy lưng vỏ → `back`. Áp dụng cho cả biển (mặt biển thay cho mặt bóng).
- **crosswalk [CR-teamA-3]:** vẽ **một** polygon bao toàn bộ dải vạch có căn cứ (từ vạch nhìn thấy và frame lân cận), **không khoét** theo xe, bật `occluded` ở frame bị che. Bị che hoàn toàn > 5 frame không xác định được biên → `outside`, hiện lại thì mở track mới. Ban đêm mờ: chỉ vẽ phần thấy rõ vạch.

## 3. Năm quy tắc cho video

1. **Giữ ID:** một vật một track suốt clip; xe chuyển làn chỉ đổi `position`, giữ ID.
2. **Bị che:** che ≤ **5 frame liên tiếp** và chắc cùng vật → giữ ID, vẽ vị trí ước lượng + `occluded`. Che > 5 frame hoặc không chắc → quy tắc 3, 4 và ghi `edge_cases.csv`.
3. **Kết thúc track:** `outside` ở frame đầu tiên vật ra khỏi hình, đèn/biển < 8 px, hoặc vạch hết thấy.
4. **Mở track mới:** vật mới vào hình, hoặc sau khi track cũ kết thúc theo quy tắc 3.
5. **Thuộc tính theo thời gian:** đổi đúng frame thật, không đổi qua lại. **[CR-teamA-5]** Đèn tắt **≤ 1 frame** kẹp giữa hai frame cùng màu (LED / màn trập ban đêm) → **giữ màu frame trước**, không ghi `off`. Chỉ ghi `off` khi tắt **≥ 2 frame liên tiếp**.

**Cách vẽ:** keyframe ở frame đầu, khoảng mỗi 5 frame và tại frame thuộc tính đổi; để CVAT nội suy; chỉ sửa frame lệch > 5 px.

## 4. Vùng không gán — giữ nguyên v0

Chữ giờ / tốc độ / GPS / logo camera (`c03`, `c08`) · nắp capo, taplo, thân xe mình (`c03, c04, c06`) · vết bẩn, giọt nước, phản chiếu trên kính.

## 5. Ca còn để mở (chưa có CR)

- Vạch đôi một liền một đứt (QCVN 1.4): `style` chọn theo nửa phía làn đang đi.
- Biển cũ và mới cùng cột, biển bị quảng cáo che một phần.
