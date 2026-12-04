# Form đề xuất sửa guideline (CR) · teamA

Lớp không dùng Google Form và không có coach duyệt, nên form được nộp trong repo. Mỗi form duyệt **nội bộ nhóm** (Guideline owner C + E, cả nhóm thống nhất) lúc 18:45 ngày 04/12/2026, căn cứ IAA v0 (`reports/iaa_v0.md`) và `reports/edge_cases.csv`. Bản máy đọc: `reports/cr_forms.csv`.

**Tổng:** 6 form · 6 Approve (1 Approve có sửa đề xuất) · 0 Reject. Đều là ca loại **B** (quy tắc mơ hồ); lỗi loại A (một người gán sai) không gửi form mà tự sửa ở Round 2.

---

### CR-teamA-1 · Bảng đếm ngược cạnh cụm đèn
- **Bằng chứng:** c02 f00–f12 (ann1 gộp bảng 55→53 vào hộp đèn) · c09 f00–f19 (ann4 chỉ ôm vỏ đèn) · EC-01, EC-06
- **Quy tắc đang dùng (v0 §2, §5):** hộp sát vỏ đèn, không gồm cần treo; bảng đếm ngược để ở "ca chưa rõ".
- **Vấn đề:** 2 cách hiểu ngược nhau: gộp bảng vào hộp `traffic_light` hay chỉ ôm 3 bóng đèn.
- **Đề xuất ban đầu:** gắn liền cùng khung thì gộp; tách cột thì không gộp.
- **Quyết định:** ✅ **Approve có sửa**: chọn **không gộp** trong mọi trường hợp. Lý do: giữ đúng "hộp sát vỏ đèn" của v0, một quy tắc duy nhất dễ kiểm, và hộp đèn nhỏ (8–15 px) nên thêm bảng đếm ngược làm IoU giữa người gán lệch mạnh (F1 `traffic_light` v0 chỉ 0.197 ở c02).
- **Ảnh hưởng:** `traffic_light` c02 (ann1 ~5 track thu hộp), c09.

### CR-teamA-2 · Vạch mờ và biên drivable khi có xe đỗ sát lề
- **Bằng chứng:** c04 f00–f19 (vạch vàng giữa rất mờ, xe máy đỗ sát lề) · EC-02 · IAA v0: F1 `drivable` c04 = **0.033**, F1 `lane` c04 = 0.072
- **Quy tắc đang dùng (v0 §2, §5):** vạch mờ còn bao nhiêu thì gán và biên drivable ở hẻm đang để mở.
- **Vấn đề:** có cố đoán vạch mờ (gây lệch > 5 px) không; biên drivable kéo tới lề bê tông hay dừng ở hàng xe đỗ.
- **Đề xuất:** (1) chỉ gán `lane` khi thấy vệt sơn ≥ 3 frame liên tiếp, mất > 70% nét thì không gán; (2) biên `direct` dừng ở mép trong hàng xe đỗ.
- **Quyết định:** ✅ **Approve**: hai ngưỡng đều đo được trên hình.
- **Ảnh hưởng:** `lane` (0–2 track), `drivable` (1 track) c04; đoạn mờ ở c08.

### CR-teamA-3 · Crosswalk bị xe che kéo dài / mờ ban đêm
- **Bằng chứng:** c02 f09–f16 (bị che, gồm f11) · c07 f10 (mờ ban đêm) · EC-03, EC-08 · IAA v0: F1 `crosswalk` c02 = **0.000**
- **Quy tắc đang dùng (v0 §3, §5):** che ≤ 5 frame giữ ID + `occluded`; crosswalk bị che gần kín để mở.
- **Vấn đề:** chỉ vẽ phần thấy hay vẽ cả vùng ước lượng; frame bắt đầu/kết thúc track khác nhau.
- **Đề xuất:** 1 polygon bao toàn dải vạch có căn cứ, không khoét theo xe, `occluded`; che kín > 5 frame không xác định được biên thì `outside`, hiện lại mở track mới.
- **Quyết định:** ✅ **Approve**: khớp cách vẽ `drivable` (không khoét lỗ) và quy tắc 2 về che.
- **Ảnh hưởng:** `crosswalk` c02 (8 frame), c07.

### CR-teamA-4 · Khi nào gán drivable `alternative`
- **Bằng chứng:** c02 f00–f19 (làn ngoài cùng phải sát xe buýt, vỉa hè) · c09 f00–f19 (mặt đường dưới cầu vượt, lan can ngăn) · EC-04, EC-07
- **Quy tắc đang dùng (v0 §1, §2):** drivable có direct/alternative; không gồm lề, vỉa hè, dải đỗ.
- **Vấn đề:** chưa có điều kiện để một làn bên cạnh được tính `alternative`.
- **Đề xuất:** chỉ làn cùng chiều, cùng mặt bằng, xe ego chuyển sang hợp lệ; không bị vạch liền / lan can / dải phân cách cứng ngăn; không phải làn buýt hay dải đỗ sát lề.
- **Quyết định:** ✅ **Approve**.
- **Ảnh hưởng:** `drivable` c02, c04, c09 (~1 track mỗi clip).

### CR-teamA-5 · Đèn tắt đúng 1 frame
- **Bằng chứng:** c07 f03 (đỏ → tắt 1 frame → đỏ ở f04) · EC-05 · IAA v0: kappa `traffic_light.color` c02 = **0.328**
- **Quy tắc đang dùng (v0 §3 quy tắc 5):** không đổi thuộc tính qua lại giữa 2 frame liền nhau.
- **Vấn đề:** gán `off` theo ảnh thì script tính flicker; giữ `red` thì lệch ảnh.
- **Đề xuất:** tắt ≤ 1 frame kẹp giữa 2 frame cùng màu → giữ màu trước; `off` chỉ khi tắt ≥ 2 frame liên tiếp.
- **Quyết định:** ✅ **Approve**: hết mâu thuẫn với định nghĩa flicker.
- **Ảnh hưởng:** `traffic_light.color` c07 (sửa f03 off → red ở Round 2), c05.

### CR-teamA-6 · Định nghĩa `facing`
- **Bằng chứng:** c04 f00–f19 · EC-09 · IAA v0: kappa `traffic_light.facing` c04 = **0.000** trên 14 cặp (chỗ thấp thứ 2 của v0)
- **Quy tắc đang dùng (v0 §1):** có thuộc tính `facing` front/side/back nhưng không định nghĩa.
- **Vấn đề:** đèn nhìn chéo người gán `front`, người gán `side`.
- **Đề xuất:** thấy mặt bóng (kính màu) ≥ 50% → `front`; cạnh vỏ hoặc < 50% → `side`; chỉ lưng vỏ → `back`; áp dụng tương tự cho biển.
- **Quyết định:** ✅ **Approve**.
- **Ảnh hưởng:** `traffic_light.facing` c02, c04 (~3 track).
