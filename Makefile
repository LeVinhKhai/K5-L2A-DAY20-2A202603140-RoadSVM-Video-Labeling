# Lệnh tắt. Dùng: make <tên>   (cần python3 và ffmpeg)
PY ?= python3
OVERLAP ?= c01 c02

.PHONY: help report handcheck selftest clips check iaa-v0 iaa-v1 iaa-report tracks gold decide

help:
	@echo "make handcheck    - ví dụ tính tay (F1, flicker, kappa, ID switch) so với code"
	@echo "make selftest     - chạy thử mọi code trên dữ liệu giả"
	@echo "make clips        - Task 0: cắt raw/ -> frames/ theo sources.csv + contact sheet"
	@echo "make check        - Task 0/6: kiểm dữ liệu (QCD-25, QCD-27, loại cảnh, overlap)"
	@echo "make iaa-v0       - Task 4: đồng thuận v0 trên OVERLAP=\"$(OVERLAP)\""
	@echo "make iaa-v1       - Task 6: đồng thuận v1"
	@echo "make iaa-report   - so v0 -> v1, ghi reports/iaa_report.md"
	@echo "make tracks       - kiểm QCV-21..24 trên mọi file cvat_export/*.xml"
	@echo "make gold         - so từng người với team-gold"
	@echo "make decide       - Release / Hold / Rework + memo"
	@echo "make report       - BẢNG TỔNG HỢP ra terminal: ĐẠT/CHƯA ĐẠT + số liệu + quyết định"

handcheck:
	$(PY) code/hand_check.py
selftest:
	$(PY) code/selftest.py
clips:
	$(PY) code/make_clips.py
check:
	$(PY) code/check_dataset.py
iaa-v0:
	$(PY) code/iaa_video.py --clips $(OVERLAP) --tag v0
iaa-v1:
	$(PY) code/iaa_video.py --clips $(OVERLAP) --tag v1
iaa-report:
	$(PY) code/iaa_video.py --compare v0 v1
tracks:
	$(PY) code/check_tracks.py cvat_export/*.xml
gold:
	$(PY) code/gold_compare.py --clips $(OVERLAP)
decide:
	$(PY) code/decide.py
report:
	$(PY) code/report.py
prelabel:
	$(PY) code/prelabel.py --clip $(CLIP) $(if $(FRAMES),--frames "$(FRAMES)",)
