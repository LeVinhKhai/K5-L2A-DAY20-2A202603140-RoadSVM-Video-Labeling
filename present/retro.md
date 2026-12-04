# Retro (3 câu, 3 điểm)

1. **Chỉ số nào làm nhóm bất ngờ nhất, vì sao?**
   - **F1 chung tăng mạnh từ `0.230 → 0.424` (+0.194)**, đồng thời **ID switch (`1 → 0`)** và **Flicker (`2 → 0`)** đều giảm về `0`, nhưng **Kappa trung bình lại giảm từ `0.816 → 0.713` (−0.103)**.
   - Nguyên nhân: `CR-teamA-5` giúp `traffic_light.color` ở `c02` tăng từ `0.328 → 1.000`, nhưng `CR-teamA-3` yêu cầu bật `occluded` làm phát sinh 2 cặp thuộc tính mới (`crosswalk.occluded` và `traffic_light.occluded` ở `c02`) có `kappa = 0.000` vì các annotator chưa thống nhất frame nào bật `occluded`. Nếu bỏ 2 cặp `occluded` mới phát sinh này, kappa trung bình ở `c02` tăng từ `0.822 → 0.889`.

2. **Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?**
   - Nhóm quy tắc định nghĩa biên và ngưỡng gán cho **`lane`, `drivable`, `crosswalk` và `traffic_light`** (`CR-teamA-1` đến `CR-teamA-6`):
     - **`CR-teamA-2` & `CR-teamA-4` (`lane`, `drivable`):** Chốt ngưỡng `lane` mờ chỉ gán khi thấy liên tục `≥ 3 frame` (mất > 70% nét thì bỏ), biên `drivable (direct)` dừng ở mép trong hàng xe đỗ sát lề, và `alternative` chỉ gán cho làn cùng chiều, cùng mặt bằng, không bị vạch liền/lan can cứng ngăn (giúp F1 `drivable` ở `c04` tăng `0.033 → 0.267`).
     - **`CR-teamA-1` & `CR-teamA-6` (`traffic_light`):** Thống nhất không gộp bảng đếm ngược vào hộp đèn và định nghĩa ngưỡng `≥ 50%` mặt bóng cho `facing` (giúp F1 `traffic_light` ở `c04` tăng `0.190 → 0.623`).
     - **`CR-teamA-3` (`crosswalk`):** Quy định vẽ 1 polygon bao toàn dải có căn cứ, không khoét theo xe và bật `occluded` (giúp F1 `crosswalk` ở `c02` tăng `0.000 → 0.207`).

3. **Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?**
   - **Nguồn:** Kết hợp video tự quay / dashcam thay vì 9/9 clip lấy từ Creative Commons để đạt đủ **10/10 clip** (hiện mới có 9/10) và tránh chữ giờ/tốc độ/GPS/logo in đè trên khung hình (`c03`, `c08`).
   - **Loại cảnh:** Bổ sung thêm điều kiện thời tiết đa dạng hơn (mưa, sương nhẹ) bên cạnh 7 clip ngày và 2 clip đêm (`c05`, `c07`).
   - **Cách chọn overlap clip:** Vẫn giữ 1 clip giao lộ có đèn (`c02`) và 1 clip vạch mờ (`c04`), nhưng chọn clip hẻm/vạch mờ có ranh giới làn tối thiểu đủ rõ để tránh tình trạng toàn bộ `lane` bị lọc bỏ khiến `F1 lane c04 = 0.000` ở v1.
