#!/usr/bin/env python3
"""Task 0 + Task 6 · Kiểm dữ liệu theo QCD-25 (nguồn) và QCD-27 (quy cách),
kèm kiểm đủ 4 loại cảnh và 2 overlap clip.

Kiểm:
  - sources.csv đủ cột, mỗi clip có source_type hợp lệ, url_or_owner, licence_or_consent
  - đủ 10 clip (tối thiểu 8), đúng 2 overlap
  - loại cảnh: >=2 giao lộ có đèn, >=2 vạch rõ, >=2 hẻm/vạch mờ/không vạch, >=2 nhiều biển
  - frames/<clip>/: đúng 20 frame, rộng 1280 px, tên <team>_<clip>_001..020.jpg liền mạch,
    không có frame trùng (trùng hệt hoặc gần như trùng)
Ghi kết quả ra reports/check_dataset.md và in ra màn hình. Mã thoát 1 nếu có lỗi.

Dùng:
    python3 code/check_dataset.py
"""
from __future__ import annotations

import csv
import hashlib
import re
import struct
import subprocess
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20.config import ROOT, load_config  # noqa: E402

REQUIRED_COLS = ["clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent",
                 "recorded_date", "location", "start_time", "scene", "conditions", "overlap", "note"]
SOURCE_TYPES = {"tu_quay", "dashcam_nguoi_than", "creative_commons"}
BANNED_HINTS = ["standard youtube", "tiktok", "facebook", "bdd100k", "woodscape", "tai nạn", "tai nan"]
SCENES = {
    "giao lộ có đèn": ["giao lộ", "giao lo", "đèn", "den"],
    "vạch rõ": ["vạch rõ", "vach ro"],
    "hẻm / vạch mờ / không vạch": ["hẻm", "hem", "vạch mờ", "vach mo", "không vạch", "khong vach"],
    "nhiều biển": ["nhiều biển", "nhieu bien", "biển", "bien"],
}


def jpeg_size(path: Path):
    """(width, height) của JPEG, đọc header, không cần thư viện."""
    with open(path, "rb") as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + seg_len
    return None, None


def tiny_signature(path: Path):
    """Chữ ký ảnh thu nhỏ 16x9 xám (cần ffmpeg) để phát hiện frame gần như trùng."""
    if not shutil.which("ffmpeg"):
        return None
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", "scale=16:9,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def main():
    cfg = load_config()
    team, nfr, width = cfg["team"], cfg["frames_per_clip"], cfg["frame_width"]
    errs, warns, oks = [], [], []

    src = ROOT / "sources.csv"
    rows = []
    if not src.exists():
        errs.append("QCD-25 [nặng] Không có sources.csv")
    else:
        reader = csv.DictReader(open(src, encoding="utf-8-sig"))
        missing = [c for c in REQUIRED_COLS if c not in (reader.fieldnames or [])]
        if missing:
            errs.append(f"QCD-25 sources.csv thiếu cột: {', '.join(missing)}")
        rows = [r for r in reader if (r.get("clip_id") or "").strip()]

    clips = []
    overlap = 0
    scene_count = {k: 0 for k in SCENES}
    for r in rows:
        c = r["clip_id"].strip()
        clips.append(c)
        st = (r.get("source_type") or "").strip()
        owner = (r.get("url_or_owner") or "").strip()
        lic = (r.get("licence_or_consent") or "").strip()
        blob = " ".join(str(v) for v in r.values()).lower()
        if st not in SOURCE_TYPES:
            errs.append(f"QCD-25 {c}: source_type '{st}' không hợp lệ (tu_quay / dashcam_nguoi_than / creative_commons)")
        if not owner:
            errs.append(f"QCD-25 {c}: thiếu url_or_owner -> Hold đến khi bổ sung")
        if not lic:
            errs.append(f"QCD-25 {c}: thiếu licence_or_consent -> Hold đến khi bổ sung")
        if st == "creative_commons" and lic and "cc" not in lic.lower() and "creative" not in lic.lower():
            errs.append(f"QCD-25 {c}: creative_commons nhưng licence_or_consent không ghi giấy phép CC")
        if st == "creative_commons" and not owner.lower().startswith("http"):
            warns.append(f"QCD-25 {c}: video CC nên ghi URL đầy đủ")
        for h in BANNED_HINTS:
            if h in blob:
                errs.append(f"QCD-25 [nặng] {c}: có dấu hiệu nguồn không được dùng ('{h}') -> loại clip")
        if not (r.get("start_time") or "").strip():
            warns.append(f"{c}: thiếu start_time")
        if (r.get("overlap") or "").strip().lower() == "yes":
            overlap += 1
        scene = (r.get("scene") or "").lower()
        for k, keys in SCENES.items():
            if any(x in scene for x in keys):
                scene_count[k] += 1

    if rows:
        if len(clips) < cfg["min_clips"]:
            errs.append(f"Chỉ có {len(clips)} clip trong sources.csv (< {cfg['min_clips']}): dùng gói dự phòng, tối đa 3/10 điểm thu thập")
        elif len(clips) < cfg["n_clips"]:
            warns.append(f"Có {len(clips)}/{cfg['n_clips']} clip (>= {cfg['min_clips']} được làm tiếp, ghi vào memo)")
        else:
            oks.append(f"Đủ {len(clips)} clip trong sources.csv")
        if len(set(clips)) != len(clips):
            errs.append("Trùng clip_id trong sources.csv")
        if overlap != 2:
            errs.append(f"Cần đúng 2 overlap clip (overlap=yes), đang có {overlap}")
        else:
            oks.append("Đúng 2 overlap clip")
        for k, n in scene_count.items():
            (oks if n >= 2 else errs).append(f"Loại cảnh '{k}': {n} clip" + ("" if n >= 2 else " (cần >= 2)"))

    # frames
    frames_root = ROOT / "frames"
    sig_dupes = 0
    for c in clips:
        d = frames_root / c
        if not d.exists():
            errs.append(f"QCD-27 {c}: chưa có thư mục frames/{c}")
            continue
        files = sorted(p for p in d.iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
        if len(files) != nfr:
            errs.append(f"QCD-27 {c}: có {len(files)} frame (cần {nfr})")
        pat = re.compile(rf"^{re.escape(team)}_{re.escape(c)}_(\d{{3}})\.jpg$")
        nums = []
        for f in files:
            m = pat.match(f.name)
            if not m:
                errs.append(f"QCD-27 {c}: tên sai mẫu '{f.name}' (đúng: {team}_{c}_001.jpg)")
            else:
                nums.append(int(m.group(1)))
        if nums and sorted(nums) != list(range(1, len(nums) + 1)):
            errs.append(f"QCD-27 {c}: số thứ tự frame không liền mạch 001..{len(nums):03d}")
        widths = {jpeg_size(f)[0] for f in files}
        if widths and widths != {width}:
            errs.append(f"QCD-27 {c}: chiều rộng frame {sorted(w for w in widths if w)} (cần {width})")
        hashes = {}
        for f in files:
            h = hashlib.md5(f.read_bytes()).hexdigest()
            if h in hashes:
                errs.append(f"QCD-27 {c}: frame trùng hệt {hashes[h]} = {f.name}")
            hashes[h] = f.name
        prev = None
        for f in files:
            s = tiny_signature(f)
            if s and prev and s == prev[1]:
                warns.append(f"QCD-27 {c}: {prev[0]} và {f.name} gần như giống hệt (video gốc giật?)")
                sig_dupes += 1
            prev = (f.name, s)
        if len(files) == nfr and not any(c in e for e in errs):
            oks.append(f"{c}: {nfr} frame, rộng {width}px, tên đúng mẫu")

    lines = ["# Kết quả check_dataset", "", f"Nhóm: `{team}` · Số clip: {len(clips)}", ""]
    lines += ["## Lỗi", ""] + ([f"- {e}" for e in errs] or ["- Không có"]) + [""]
    lines += ["## Cảnh báo", ""] + ([f"- {w}" for w in warns] or ["- Không có"]) + [""]
    lines += ["## Đạt", ""] + ([f"- {o}" for o in oks] or ["- (chưa có)"]) + [""]
    out = ROOT / "reports" / "check_dataset.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"-> Đã ghi {out.relative_to(ROOT)}")
    print(f"KẾT LUẬN: {'CHƯA ĐẠT (' + str(len(errs)) + ' lỗi)' if errs else 'ĐẠT'}"
          + (" · có QCD-25 thiếu nguồn -> Hold đến khi bổ sung" if any("QCD-25" in e for e in errs) else ""))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
