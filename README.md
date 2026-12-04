# Lab Day 20 · Xưởng nhãn video Road/SVM

**AI20K K5 · L2A · Ngày 20 · 09:30–13:00** — repo của nhóm `teamA` (đổi trong `team.json`).

Nhóm tự thu thập **10 video giao thông Việt Nam** quay từ camera trên xe, cắt thành **10 clip × 20 frame = 200 frame**, rồi đi hết quy trình gán nhãn: pre-label → gán độc lập → đo đồng thuận → xử lý ca khó → guideline v1 → kiểm tra chất lượng → quyết định **Release / Hold / Rework**.

> 🧑‍💻 **Lớp không cung cấp sẵn script** — nhóm tự viết code (Python + ffmpeg) và nộp trong thư mục **`code/`**. Được dùng trợ lý AI, nhưng nhóm phải giải thích được code tính số liệu thế nào: xem [`docs/giai_thich_code.md`](docs/giai_thich_code.md) và chạy `make handcheck` (ví dụ tính tay) trước khi chạy dữ liệu thật.

> 🔒 **Dữ liệu không nằm trong repo.** `raw/` (video) và `frames/` (ảnh) đã có trong `.gitignore`. Theo đề, dữ liệu chỉ lưu trong thư mục Drive của lớp, không đăng công khai. Repo chỉ chứa script, guideline, file nhãn CVAT (XML) và báo cáo.

---

## 1. Phân vai (nhóm 5 người: 3 người gán nhãn + 1 Reviewer + 1 Guideline owner)

| Người | Round 1 | Round 2 (Task 6, đổi vai 1 lần) | Clip gán ở Task 3 |
|---|---|---|---|
| A | Người gán nhãn **kiêm Data lead** | Người gán nhãn | c01, c02 (overlap) + c03, c04 |
| B | Người gán nhãn | **Reviewer** | c01, c02 (overlap) + c05, c06 |
| C | Người gán nhãn | **Guideline owner** | c01, c02 (overlap) + c07, c08 |
| D | **Reviewer** | Người gán nhãn | c09 |
| E | **Guideline owner** | Người gán nhãn | c10 |

- **Data lead:** điều phối Task 0, giữ `sources.csv`, cắt frame, tạo task CVAT, trả lời coach về nguồn/giấy phép lúc 10:05.
- **Người gán nhãn:** làm 2 overlap clip **trước**, không trao đổi với nhau cho đến Task 5; rồi làm clip riêng.
- **Reviewer:** kiểm chéo clip riêng, chốt **team-gold**, kiểm mẫu bằng Phiếu QC 2 (gồm cả nguồn dữ liệu).
- **Guideline owner:** giữ guideline v0/v1 + `changelog.md`, gửi form, quản lý tên file/thư mục/Sheet.

Chi tiết từng người theo giờ: mở `docs/phan_viec.html` trong trình duyệt. Số clip mỗi vai đúng theo đề; số thứ tự clip và vai round 2 là gợi ý.

## 2. Lịch buổi

| Giờ | Task | Lệnh hỗ trợ |
|---|---|---|
| 09:30–09:40 | Kickoff: chia vai, quy tắc, an toàn & quyền riêng tư | |
| 09:40–10:05 | **T0** Thu thập & chuẩn hoá: 10 clip × 20 frame, `sources.csv`, task CVAT · *coach kiểm 10:05* | `make clips`, `make check` |
| 10:05–10:20 | **T1** Guideline v0 (1 trang), gán thử 3 frame | `guideline/guideline_v0.md` |
| 10:20–10:35 | **T2** Pre-label 1 clip, đếm giữ / sửa / xoá / bỏ sót | `code/prelabel_acceptance.py` |
| 10:35–11:05 | **T3** Round 1: gán độc lập, export CVAT for video 1.1 | `code/check_tracks.py` |
| 11:05–11:20 | **T4** Đồng thuận v0 | `make iaa-v0` |
| 11:30–11:50 | **T5** Phân loại bất đồng A/B/C/D, ≥5 edge case, ≥3 form, guideline v1 | `reports/edge_cases.csv`, `reports/cr_forms.csv` |
| 11:50–12:10 | **T6** Đổi vai, Round 2, đồng thuận v1, QC ≥ 60 nhãn, quyết định | `make iaa-v1 iaa-report gold decide check` |
| 12:10–12:20 | **T7** Khuôn 5 slide | `present/present_outline.md` |
| 12:20–13:00 | Present 4′+1′ · exit ticket · retro | `present/retro.md` |

## 3. Cài đặt (1 lần)

Chỉ cần **Python 3.9+** và **ffmpeg**. Không cần thư viện Python nào khác.

```bash
# macOS
brew install ffmpeg
# (tuỳ chọn, để tải video Creative Commons) brew install yt-dlp

git clone https://github.com/LeVinhKhai/K5-L2A-DAY20-2A202603140-RoadSVM-Video-Labeling.git
cd K5-L2A-DAY20-2A202603140-RoadSVM-Video-Labeling
make handcheck       # ví dụ tính tay F1, flicker, kappa, ID switch -> "TẤT CẢ ĐÚNG"
make selftest        # chạy thử mọi đoạn code trên dữ liệu giả -> "TẤT CẢ ĐẠT"
```

Sửa `team.json` → `"team": "<tên nhóm>"` (dùng cho tên file `<team>_c01_001.jpg`).

## 4. Cấu trúc repo

```
├── team.json                  # tên nhóm, tham số clip (5 fps, 20 frame, rộng 1280)
├── sources.csv                # nguồn + giấy phép từng clip (bắt buộc trước khi gán)
├── raw/                       # video gốc v01.mp4 … (KHÔNG commit)
├── frames/cXX/                # 20 frame mỗi clip (KHÔNG commit)
├── contact/, contact_sheet.jpg# ảnh ghép xem nhanh (KHÔNG commit, nộp lên Drive)
├── guideline/
│   ├── guideline_v0.md        # → xuất guideline_v0.pdf
│   ├── guideline_v1.md        # → xuất guideline_v1.pdf
│   └── changelog.md           # mỗi dòng ghi mã form
├── cvat/labels_road_v2.json   # 9 lớp Road v2.0 để dán vào CVAT (Constructor → Raw)
├── cvat_export/               # file CVAT for video 1.1: teamA_c01_ann1.xml, teamA_c01_gold.xml …
├── reports/
│   ├── prelabel_report.md     # Task 2
│   ├── iaa_report.md          # Task 4 + 6 (v0 → v1)
│   ├── edge_cases.csv         # ≥ 5 ca
│   ├── cr_forms.csv           # bản sao các form đã gửi (≥ 3) + kết quả duyệt
│   ├── qc2_sheet.csv          # Phiếu QC 2 (≥ 60 nhãn)
│   └── decision.md            # memo 5 dòng
├── present/                   # khuôn 5 slide, retro
├── docs/
│   ├── phan_viec.html         # phân việc chi tiết + tóm tắt toàn bộ đề
│   └── giai_thich_code.md     # code tính số liệu thế nào (trả lời coach)
└── code/                      # code nhóm tự viết — NỘP KÈM (mục 5)
```

## 5. Code nhóm tự viết (`code/`)

Chỉ dùng Python chuẩn + ffmpeg, không cần cài thư viện. Phần dùng chung nằm ở `code/lab20/` (đọc XML CVAT, hình học, chỉ số, quy tắc quyết định).

| File | Task | Làm gì |
|---|---|---|
| `make_clips.py` | T0 | Đọc `sources.csv`, cắt `raw/<video_file>` từ `start_time` thành 20 frame 1280 px, đặt tên đúng mẫu, tạo contact sheet. Bỏ qua clip chưa có giấy phép. |
| `import_frames.py` | T0 | Chép frame đã cắt sẵn ở nơi khác vào `frames/cXX/` và đổi tên đúng mẫu. |
| `check_dataset.py` | T0, T6 | Kiểm QCD-25 (nguồn, giấy phép), QCD-27 (20 frame, 1280 px, tên/thứ tự, frame trùng), đủ 4 loại cảnh, đúng 2 overlap. |
| `prelabel.py` | T2, T3 | **Pre-label tự động**: YOLO11s (COCO) cho đèn + YOLOv8s-OIV7 cho biển, chạy ở 1280 px (có track ID, đoán màu đèn và nhóm biển theo màu), YOLOP (`hustvl/yolop`) cho vạch làn (polyline, L1/R1/L2/R2, solid/dashed, white/yellow) + vùng xe chạy (polygon). Xuất CVAT for video 1.1 để **Upload annotations** vào task. Cài trong venv: `python3 -m venv .venv && source .venv/bin/activate && pip install -r code/requirements-prelabel.txt`. |
| `prelabel_acceptance.py` | T2 | So pre-label với bản đã sửa: giữ / sửa / xoá / bỏ sót theo track, ID switch trước khi sửa. |
| `iaa_video.py` | T4, T6 | F1 theo lớp (IoU ≥ 0,5), độ lệch đường vạch (đạt ≤ 5 px), Cohen's kappa theo thuộc tính, ID switch, flicker; 3 chỗ thấp nhất; so v0 → v1. |
| `check_tracks.py` | T3, T6 | Gợi ý lỗi QCV-21…24 (đứt/trùng/đổi ID, flicker, hình giật > 10 px, vòng đời track). |
| `gold_compare.py` | T6 | So từng người với team-gold, quy ra điểm chất lượng nhãn (13đ theo F1). |
| `decide.py` | T6 | Áp quy tắc Release / Hold / Rework từ `qc2_sheet.csv` + `cr_forms.csv`, viết nháp memo 5 dòng. |
| `hand_check.py` | trước T4 | Ví dụ tính tay nhỏ (IoU, F1, flicker, kappa, ID switch) so với kết quả code — đề yêu cầu làm trước khi chạy dữ liệu thật. |
| `selftest.py` | — | Chạy thử mọi đoạn code trên dữ liệu giả. |

### Chạy theo từng Task

```bash
# T0 — có video trong raw/ và dòng tương ứng trong sources.csv
make clips                         # = python3 code/make_clips.py
make check                         # = python3 code/check_dataset.py
# đã có frame cắt sẵn ở chỗ khác:
python3 code/import_frames.py ~/Downloads/lab_day20_clips/c01 c01

# T2/T3 — pre-label tự động. Cài 1 lần (Python Homebrew bắt buộc dùng venv):
#   python3 -m venv .venv && source .venv/bin/activate && pip install -r code/requirements-prelabel.txt
# Mỗi terminal mới: source .venv/bin/activate
make prelabel CLIP=c03 FRAMES=~/Downloads/c03    # -> cvat_export/<team>_c03_prelabel.xml
# CVAT: task c03 -> Actions -> Upload annotations -> CVAT 1.1 -> chọn file xml -> sửa từng track
# T2 — đánh giá pre-label (export cả bản trước và sau khi sửa)
# Không có pre-label dự phòng của lớp: model nặng không chạy được thì đổi model nhẹ chạy CPU
# (vd YOLO bản nhỏ nhất) hoặc gán tay clip thử — ghi rõ trong reports/prelabel_report.md
python3 code/prelabel_acceptance.py --pre cvat_export/teamA_c03_prelabel.xml \
    --fixed cvat_export/teamA_c03_ann1.xml --model "YOLOP + YOLOv8-COCO" --first 10

# T3 — tự kiểm trước khi nộp
python3 code/check_tracks.py cvat_export/teamA_c03_ann1.xml

# T4 — đồng thuận v0 trên 2 overlap clip
make handcheck                     # kiểm code bằng ví dụ tính tay trước
make iaa-v0 OVERLAP="c01 c02"      # 5 frame cách đều/clip: python3 code/iaa_video.py --clips c01 c02 --tag v0 --sample 5
# nếu code chưa chạy kịp: tính tay trên 10 frame cách đều (5 frame/clip) và ghi rõ trong báo cáo

# T6 — sau Round 2
make iaa-v1 OVERLAP="c01 c02"
make iaa-report                    # reports/iaa_report.md (v0 → v1)
make gold OVERLAP="c01 c02"        # cần cvat_export/teamA_c01_gold.xml, teamA_c02_gold.xml
make check                         # QCD-25…27 trên toàn bộ dữ liệu
make decide                        # reports/decision.md
```

Không có `make` (Windows): chạy trực tiếp các lệnh `python3 code/...` ghi trong `Makefile`.

## 6. Quy ước

- **Clip:** đoạn liên tục 4 s, 5 frame/giây → 20 frame; rộng 1280 px; video gốc ≥ 720p, quay ngang, camera nhìn về phía trước gắn trên ô tô/xe máy.
- **Tên frame:** `frames/c01/teamA_c01_001.jpg … teamA_c01_020.jpg`.
- **Tên file nhãn:** `cvat_export/nhom_clip_nguoigan.xml` (vd `teamA_c01_ann1.xml`); team-gold: `teamA_c01_gold.xml`.
- **Mã form:** `CR-<nhóm>-<số>`; mỗi thay đổi guideline có 1 dòng trong `guideline/changelog.md`.
- **Mức lỗi trong `qc2_sheet.csv`:** `ok` / `nhẹ` / `chính` / `nặng`; mã QC1-01…12, QC2-13…20, QCV-21…24, QCD-25…27.

### Quy tắc quyết định (xét theo thứ tự)
1. Mẫu kiểm < 60 nhãn → kiểm thêm.
2. ≥ 1 lỗi nặng → **Rework** (riêng QCD-25 do thiếu thông tin nguồn → **Hold**).
3. Lỗi chính > 5% số nhãn đã kiểm → **Rework**.
4. Còn ca chờ coach duyệt → **Hold**.
5. Còn lại → **Release**.

## 7. Nguồn video hợp lệ

| Nguồn | Điều kiện |
|---|---|
| Tự quay (nên dùng) | Người quay **không phải người lái**; giá kẹp cố định; tuân thủ luật |
| Dashcam người thân | Chủ xe đồng ý dùng nội bộ lớp |
| YouTube Creative Commons | Trang ghi rõ CC BY; ghi URL, kênh, giấy phép, thời điểm cắt |

**Không dùng:** YouTube giấy phép chuẩn · video đăng lại TikTok/Facebook không rõ chủ · clip tai nạn · dataset chưa đọc điều khoản (WoodScape, BDD100K…). Clip không có dòng hợp lệ trong `sources.csv` thì không đưa vào CVAT.

**Quyền riêng tư:** ảnh đưa vào slide/form/bảng chung phải làm mờ biển số, mặt người, che toạ độ GPS.

## 8. Checklist nộp (thư mục Drive nhóm)

- [ ] `sources.csv`, `contact_sheet.jpg`, `frames/` (10 × 20) — *không gửi video gốc qua email*
- [ ] `guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md`
- [ ] `cvat_export/` (mỗi clip 1 file; overlap mỗi người 1 file + team-gold)
- [ ] `iaa_report.md` (v0 và v1)
- [ ] `prelabel_report.md`
- [ ] `edge_cases.csv` (≥ 5 ca) + mã ≥ 3 form
- [ ] `qc2_sheet.csv`, `decision.md`
- [ ] `present.pdf` (5 slide)
- [ ] `code/` — code nhóm tự viết

## 9. Điểm & trừ điểm nhanh

Thu thập 10 · Guideline 10 · Đồng thuận 12 · Edge case & form 13 · QC & quyết định 13 · Chất lượng nhãn 22 (F1 vs team-gold: ≤0,50 → 0, ≥0,85 → 13; lỗi chính ≤5% → 9) · Slide 10 · Exit ticket + retro 10.
Trừ: −5 mỗi kết luận không có số liệu (tối đa −10) · −5 sửa quy tắc không qua form · data dự phòng → thu thập tối đa 3/10 · clip quay khi đang lái → thu thập 0/10.
