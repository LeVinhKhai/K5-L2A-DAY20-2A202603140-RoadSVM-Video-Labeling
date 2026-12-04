# Cấu hình nhãn cho CVAT

- `labels_road_v2.json`: **5 lớp nhóm đã chọn trong guideline v0** (lane, drivable, traffic_light, traffic_sign, crosswalk). Tên và giá trị thuộc tính giữ đúng Road v1.0 (Ngày 11). **Mọi người dùng đúng file này** để code đo đồng thuận ghép được nhãn.
- `labels_road_v2_all9.json`: đủ 9 lớp phần tử đường, chỉ dùng khi nhóm đổi lựa chọn lớp.

Cách dùng: khi tạo task trong CVAT, mở **Constructor → Raw**, dán nội dung file, rồi bấm **Done**.
Advanced → **Sorting method: Lexicographical** (để frame 0–19 khớp ảnh 001–020 ở máy mọi người).

`mutable: true` (thuộc tính được đổi theo frame) chỉ có `traffic_light.color` và `lane.position`. Các thuộc tính khác cố định suốt track.
Không có nhãn xe hay người: đề không gán các vật này. Phần tử đường bị chúng che thì bật cờ `occluded` có sẵn trong CVAT.
