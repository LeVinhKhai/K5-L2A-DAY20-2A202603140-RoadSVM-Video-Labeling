#!/usr/bin/env python3
"""Chép frame đã cắt sẵn ở nơi khác vào frames/<clip>/ và đặt lại tên đúng mẫu
<team>_<clip>_001.jpg ... (sắp theo tên file gốc).

Dùng:
    python3 code/import_frames.py ~/Downloads/lab_day20_clips/c01 c01
    python3 code/import_frames.py ~/Downloads/lab_day20_clips/c02 c02
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20.config import ROOT, load_config  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", help="thư mục chứa ảnh .jpg")
    ap.add_argument("clip", help="mã clip, ví dụ c01")
    a = ap.parse_args()
    cfg = load_config()
    src = Path(a.src).expanduser()
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
    if not files:
        sys.exit(f"Không thấy ảnh .jpg trong {src}")
    out = ROOT / "frames" / a.clip
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.jpg"):
        old.unlink()
    for i, f in enumerate(files, 1):
        shutil.copy2(f, out / f"{cfg['team']}_{a.clip}_{i:03d}.jpg")
    n = len(files)
    note = "" if n == cfg["frames_per_clip"] else f"  (CẢNH BÁO: cần {cfg['frames_per_clip']})"
    print(f"Đã chép {n} frame vào {out}{note}")


if __name__ == "__main__":
    main()
