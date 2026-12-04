# Guideline v0 · Nhóm `teamA` · Lab Ngày 20 (video Road)

**Dựa trên:** Road v1.0 (Ngày 11) cho cách vẽ và thuộc tính, cùng danh sách lớp Road v2.0 của đề Ngày 20. Chỗ nào khác Road v2.0 phát trong buổi thì **làm theo Road v2.0**.
**Phạm vi:** 9 clip (`c01`–`c09`) × 20 frame (4 s, 5 fps; chuẩn 10 clip, đạt mức tối thiểu ≥ 8 clip để làm tiếp), camera trước gắn trên ô tô hoặc xe máy, đường Việt Nam (7 clip ngày, 2 clip đêm `c05, c07`; 2 clip overlap `c02, c04`). Xuất **CVAT for video 1.1**.
**Không gán:** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các vật này che phần tử đường thì bật `occluded` cho phần tử đó.

## 1. Lớp chọn (5) và lý do

| Label | Dạng CVAT | Thuộc tính (tên giữ như Road v1.0) | Lý do chọn |
|---|---|---|---|
| `lane` | polyline | position L1/R1/L2/R2/other · style solid/dashed · color white/yellow/other · kind single/double | 6/9 clip có vạch rõ (`c01, c03, c06`) hoặc vạch mờ (`c04, c08, c09`), kèm các giao lộ (`c02, c07`) |
| `drivable` | polygon | area_type direct/alternative | 3/9 clip là hẻm / vạch mờ / không vạch (`c04, c08, c09`): chỉ lớp này mô tả được làn đi được |
| `traffic_light` | rectangle | color red/yellow/green/off/unknown (**đổi theo frame**) · type vehicle/pedestrian/beacon · facing front/side/back | 4/9 clip là giao lộ có đèn (`c02, c04, c07, c09`) |
| `traffic_sign` | rectangle | group prohibitory/mandatory/warning/information/supplementary/other · facing | 6/9 clip nhiều biển (`c02, c03, c05, c07, c08, c09`) |
| `crosswalk` | polygon | — | ≥ 4/9 clip có vạch qua đường / giao lộ (`c02, c05, c07, c08`) |

Không chọn `road_curb`, `stop_line`, `road_arrow`, `road_text`: xuất hiện không đồng đều trên 9 clip (3/9 clip hẻm/vạch mờ và 2/9 clip đêm `c05, c07` khó quan sát sơn đường); ưu tiên 5 lớp cốt lõi. Mép đường không sơn được tính vào biên của `drivable`.
**group** theo QCVN 41:2024: prohibitory = biển cấm · mandatory = hiệu lệnh · warning = nguy hiểm và cảnh báo · information = chỉ dẫn · supplementary = biển phụ.

## 2. Cách vẽ (giữ nguyên Road v1.0)

- **lane:** đặt trên tâm vệt sơn, vẽ từ gần xe ra xa. Vạch đứt vẽ thành **một** polyline. Đoạn bị che ngắn thì nối liền qua và bật `occluded`. Dừng ở điểm xa nhất còn thấy vạch. Lệch tối đa **5 px**. Position tính theo làn đang đi.
- **drivable:** phần đường "đi được nếu đường trống". Không khoét lỗ quanh xe khác. Không gồm lề, vỉa hè, thân xe mình, dải đỗ sát lề.
- **Đèn / biển:** vẽ khi cao **≥ 8 px**. Hộp sát vỏ đèn hoặc mép biển, không gồm cần treo. `color` là màu đang sáng trong frame đó. Biển phụ vẽ hộp riêng với group supplementary. Biển in trên xe hoặc ảnh phản chiếu thì không gán.

## 3. Năm quy tắc cho video

1. **Giữ ID:** một vật một track suốt clip. Xe chuyển làn thì chỉ đổi thuộc tính `position`, ID giữ nguyên.
2. **Bị xe máy che:** che (một phần hoặc toàn bộ) **≤ 5 frame liên tiếp (1 s)** và chắc là cùng vật thì giữ ID cũ. Các frame bị che vẫn vẽ hình ở vị trí ước lượng (để nội suy) và bật `occluded`. Che hơn 5 frame hoặc không chắc là cùng vật thì áp dụng quy tắc 3 và 4, và ghi vào `edge_cases.csv`.
3. **Kết thúc track:** đặt `outside` ở frame đầu tiên vật ra khỏi khung hình, đèn/biển còn nhỏ hơn 8 px, hoặc vạch hết thấy.
4. **Mở track mới:** khi có vật mới vào hình, hoặc sau khi track cũ đã kết thúc theo quy tắc 3.
5. **Thuộc tính theo thời gian:** chỉ đổi đúng tại frame thực tế đổi (đèn đỏ → xanh). **Không** để thuộc tính đổi qua lại giữa hai frame liền nhau. Đèn LED nháy tối ở đúng 1 frame thì giữ màu của frame trước.

**Cách vẽ:** đặt keyframe ở frame đầu, khoảng mỗi 5 frame và tại frame thuộc tính đổi. Để CVAT nội suy phần giữa. Chỉ sửa frame nào lệch quá 5 px.

## 4. Vùng không gán

- Chữ giờ, tốc độ, toạ độ GPS, logo do camera in lên hình (vd: góc dưới phải `c03`, logo góc trên trái `c08`).
- Nắp capo, taplo, thân xe mình ở mép dưới hình (vd: `c03`, `c04`, `c06`).
- Vết bẩn, giọt nước, phản chiếu trên kính.
- Không dùng tag ảnh trong CVAT video. Ghi `timeofday` và `weather` vào cột `conditions` của `sources.csv`, theo định nghĩa clear/overcast/rain/fog của Road v1.0.

## 5. Ca còn chưa rõ (ghi vào `reports/edge_cases.csv`, sửa qua form)

- Bảng đèn **đếm ngược** cạnh cụm đèn: gộp vào hộp `traffic_light` hay bỏ?
- Vạch đôi một liền một đứt (QCVN 1.4): `style` chọn theo nửa nào?
- Vạch **mờ chỉ còn vệt**: còn thấy bao nhiêu thì vẫn gán `lane`?
- Hẻm không vạch, mép bê tông lẫn vỉa hè: biên `drivable` đặt ở đâu?
- Biển cũ và biển mới cùng cột, hoặc biển bị quảng cáo che một phần.
- Xe máy / ô tô dừng trên vạch qua đường, che gần kín `crosswalk` (vd: `B-T1-c02-f11` ở `c02` frame 11: vẽ theo phần nhìn thấy hay nối qua vùng khuất + bật `occluded`?).
