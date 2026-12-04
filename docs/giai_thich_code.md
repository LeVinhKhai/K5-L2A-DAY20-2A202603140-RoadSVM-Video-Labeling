# Giải thích code (để trả lời coach)

> Đề: *"Được dùng trợ lý AI để viết code, nhưng nhóm phải giải thích được code tính số liệu thế nào khi coach hỏi."*
> Trước khi chạy dữ liệu thật: `python3 code/hand_check.py` (ví dụ tính tay F1, flicker, kappa, ID switch, IoU).

Toàn bộ code chỉ dùng Python chuẩn + ffmpeg, nằm trong `code/`.

## 1. Đọc file CVAT for video 1.1 — `code/lab20/cvat_io.py`

- Đọc XML bằng `xml.etree.ElementTree`.
- Mỗi `<track id label>` là **một vật**. Bên trong là `<box>` / `<polyline>` / `<polygon>` theo từng `frame`, kèm `<attribute name>`.
- **Bỏ qua shape có `outside="1"`** (CVAT dùng nó để đánh dấu vật đã ra khỏi hình).
- Kết quả: `tracks[id] = Track(label, shapes{frame: Shape})`, mỗi Shape có điểm, `occluded`, thuộc tính.

## 2. Ghép cặp nhãn giữa 2 người — `code/lab20/geometry.py`

Làm **trong từng frame, từng lớp**:

| Kiểu hình | Độ giống | Ngưỡng ghép |
|---|---|---|
| box | IoU = diện tích giao / diện tích hợp | IoU ≥ 0,5 |
| polygon | IoU tính bằng lưới điểm 2 px (đếm điểm nằm trong mỗi polygon) | IoU ≥ 0,5 |
| polyline (vạch) | Khoảng cách trung bình đối xứng: chia mỗi đường thành 30 điểm, đo khoảng cách từ từng điểm tới đường kia, lấy trung bình 2 chiều | ≤ 20 px |

**Ghép tham lam**: tính độ giống của mọi cặp, sắp từ cao xuống, nhận cặp nếu cả 2 nhãn chưa được ghép.

## 3. Chỉ số đồng thuận — `code/lab20/metrics.py`, chạy bằng `code/iaa_video.py`

- **Precision** = số cặp khớp / số nhãn của người A · **Recall** = số cặp khớp / số nhãn của người B
- **F1** = 2 × khớp / (nhãn A + nhãn B). Cộng dồn trên mọi frame, tính riêng từng lớp.
  Ví dụ: A vẽ 5, B vẽ 4, khớp 3 → F1 = 6/9 = 0,667.
- **Độ lệch đường vạch** = trung bình khoảng cách (px) của các cặp vạch đã ghép. Đạt khi ≤ 5 px.
- **Cohen's kappa** (từng thuộc tính, trên các cặp đã ghép): κ = (pₒ − pₑ) / (1 − pₑ),
  pₒ = tỉ lệ cặp giống nhau, pₑ = xác suất giống do ngẫu nhiên = Σ (tỉ lệ giá trị k của A × tỉ lệ k của B).
- **ID switch**: với mỗi track của A, theo dõi track B được ghép theo thời gian; mỗi lần đổi sang track B khác = 1 switch. Làm cả chiều B→A rồi cộng.
- **Flicker**: trong cùng 1 track, một giá trị thuộc tính chỉ kéo dài **1 frame** (0,2 s) và bị kẹp giữa 2 đoạn cùng giá trị, ví dụ đỏ → xanh → đỏ.
  Ví dụ chuỗi đỏ đỏ xanh đỏ đỏ xanh xanh: đổi 3 lần, flicker 1 (đoạn xanh ở frame 2).
- Nhiều hơn 2 người: tính từng cặp rồi lấy trung bình.

## 4. Pre-label — `code/prelabel_acceptance.py`

Ghép track pre-label với track bản đã sửa khi cùng lớp và ≥ 50% frame chung ghép được.
- **giữ**: ghép được, cùng tập frame, mỗi frame gần như trùng (IoU ≥ 0,95 / lệch ≤ 2 px) và thuộc tính y hệt
- **sửa**: ghép được nhưng có thay đổi · **xoá**: không ghép được · **bỏ sót**: track bản sửa không ghép với pre-label nào

## 5. Kiểm lỗi track — `code/check_tracks.py`

QCV-21 track đứt rồi xuất hiện lại / 2 track trùng nhau / track nối tiếp cùng vị trí · QCV-22 flicker ·
QCV-23 tâm hình nhảy > 10 px so với chuyển động trung bình (median) của track · QCV-24 track bắt đầu/kết thúc giữa clip khi vật ở xa mép hình mà không occluded.
Chỉ là **gợi ý** để Reviewer xem lại, không tự động kết luận lỗi.

## 6. Dữ liệu — `code/make_clips.py`, `code/check_dataset.py`

- Cắt: `ffmpeg -ss <start_time> -i raw/vXX.mp4 -vf "fps=5,scale=1280:-2" -frames:v 20 -q:v 2 frames/cXX/<team>_cXX_%03d.jpg`
- Contact sheet: bộ lọc `tile=5x4` của ffmpeg.
- Kiểm: đếm 20 file, đọc chiều rộng từ header JPEG, tên đúng mẫu và liền số, **frame trùng bằng mã băm MD5**, `sources.csv` đủ cột nguồn/giấy phép (QCD-25, QCD-27), đủ 4 loại cảnh, đúng 2 overlap.

## 7. Quyết định — `code/lab20/decision.py`, `code/decide.py`

Xét theo thứ tự: < 60 nhãn → kiểm thêm · ≥ 1 lỗi nặng → Rework (QCD-25 thiếu thông tin → Hold) · lỗi chính > 5% → Rework · còn form chờ duyệt → Hold · còn lại → Release.
Điểm chất lượng nhãn (`gold_compare.py`): F1 ≤ 0,50 → 0đ, ≥ 0,85 → 13đ, ở giữa = 13 × (F1 − 0,50) / 0,35.
