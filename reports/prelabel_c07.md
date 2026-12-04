# Đánh giá pre-label · clip c07

Acceptance status: PROVISIONAL — chưa có human review.

> Các con số bên dưới là kết quả đối chiếu tự động giữa pre-label và candidate. “Giữ” chỉ nghĩa là track được giữ nguyên trong candidate; không phải accuracy, human acceptance hay nghiệm thu chính thức.

- Model: YOLO11s + YOLOv8s-OIV7 + YOLOP; hai traffic-sign track được bổ sung thủ công ở candidate.
- File pre-label: `teamA_c07_prelabel.xml` · candidate: `teamA_c07_signs_pending_review.xml`
- SHA-256 pre-label: `8fe0741d335c1c1cdecb6ea312f40e95b68a4a2e4ee90ec0cfce60764212ef6f`
- SHA-256 candidate: `231260857643cf3f051d6eb0e268221b56c82ab568154e1f345724779005bc7b`
- Số track pre-label được đối chiếu: 20

| Kết quả đối chiếu tự động | Số track | Tỉ lệ |
|---|---:|---:|
| Track pre-label giữ nguyên trong candidate | 20 | 100% |
| Track pre-label chỉnh sửa | 0 | 0% |
| Track pre-label bị xóa | 0 | 0% |
| Track mới được bổ sung | 2 | — |
| ID switch được checker phát hiện | 0 | — |

| Lớp | Giữ nguyên | Chỉnh sửa | Xóa | Bổ sung |
|---|---:|---:|---:|---:|
| drivable | 1 | 0 | 0 | 0 |
| lane | 14 | 0 | 0 | 0 |
| traffic_light | 5 | 0 | 0 | 0 |
| traffic_sign | 0 | 0 | 0 | 2 |

## Các vật thể bị bỏ sót có bằng chứng

- Track 20 — traffic_sign, prohibitory: biển nhỏ ở xa, phía trái giao lộ; mặt biển nhìn thấy qua nhiều frame nhưng chiếm ít pixel trong cảnh đêm.
- Track 21 — traffic_sign, mandatory: biển nhỏ ở cùng cụm phía trái giao lộ; kích thước nhỏ và tương phản thấp khiến pre-label không tạo track.
- Chưa xác nhận ca bỏ sót thứ ba; không thêm mục phỏng đoán. Hai track trên vẫn cần người review box, group, facing và thời gian xuất hiện.

## Lý do chọn pre-label làm baseline Round 1

1. Giữ nguyên 20 track ban đầu để bảo toàn ID và trạng thái theo frame làm baseline cần review; cảnh báo checker và sai lệch hình học vẫn phải được xử lý riêng.
2. Bổ sung hai biển báo có thể nhìn thấy trong ảnh gốc vào candidate để người review xác nhận; đây là candidate chưa nghiệm thu, không phải bản final.
