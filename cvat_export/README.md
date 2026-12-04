# cvat_export/

Export từ CVAT theo định dạng **CVAT for video 1.1**, đặt tên `nhom_clip_nguoigan.xml`:

| File | Ý nghĩa |
|---|---|
| `teamA_c01_ann1.xml`, `teamA_c01_ann2.xml`, `teamA_c01_ann3.xml` | overlap clip, mỗi người gán nhãn 1 file |
| `teamA_c01_gold.xml` | team-gold do Reviewer chốt (Task 6) |
| `teamA_c03_ann1.xml` | clip riêng |
| `teamA_c03_prelabel.xml` | pre-label trước khi sửa (Task 2) |

Chỉ chứa nhãn (XML), không chứa ảnh, nên được đẩy lên repo.
