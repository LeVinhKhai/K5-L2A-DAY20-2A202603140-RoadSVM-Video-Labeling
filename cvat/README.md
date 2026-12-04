# Cấu hình nhãn cho CVAT

`labels_road_v2.json` gồm đủ 9 lớp phần tử đường. Khi tạo Project/Task trong CVAT: tab **Constructor → Raw**, dán nội dung file, rồi **xoá các lớp nhóm không chọn** trong guideline v0.

> Thuộc tính ở đây là bản gợi ý. **Đối chiếu và sửa theo Guideline Road v2.0 phát trong buổi** trước khi tạo task.
> `traffic_light.color` để `mutable: true` (màu đổi theo thời gian); các thuộc tính khác cố định theo track.

Mỗi clip tạo 1 task từ 20 ảnh trong `frames/cXX/`. Overlap clip: mỗi người gán nhãn 1 task riêng (`teamA_c01_ann1`, `teamA_c01_ann2`, …).
