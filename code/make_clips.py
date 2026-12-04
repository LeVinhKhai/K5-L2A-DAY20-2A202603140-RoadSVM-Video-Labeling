#!/usr/bin/env python3
"""Task 0 · Cắt mỗi video trong raw/ thành 1 clip 20 frame theo sources.csv.

Đọc cột clip_id, video_file, start_time trong sources.csv. Video phải nằm trong
raw/<video_file>. Kết quả: frames/<clip_id>/<team>_<clip_id>_001.jpg ... 020.jpg,
contact sheet cho từng clip (contact/<clip_id>.jpg) và contact_sheet.jpg chung.

Dùng:
    python3 code/make_clips.py                # cắt tất cả clip chưa có frame
    python3 code/make_clips.py --force        # cắt lại tất cả
    python3 code/make_clips.py --only c01 c02
    python3 code/make_clips.py --sheet-only   # chỉ làm lại contact sheet
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab20.config import ROOT, load_config  # noqa: E402


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr else "ffmpeg lỗi")


def cut(video: Path, start: str, out_dir: Path, team: str, clip: str, cfg):
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    pattern = out_dir / f"{team}_{clip}_%03d.jpg"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", start, "-i", str(video),
         "-vf", f"fps={cfg['fps']},scale={cfg['frame_width']}:-2",
         "-frames:v", str(cfg["frames_per_clip"]), "-q:v", "2", str(pattern)])
    return len(list(out_dir.glob("*.jpg")))


def clip_sheet(frame_dir: Path, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    first = sorted(frame_dir.glob("*.jpg"))
    if not first:
        return
    pattern = str(first[0]).rsplit("_", 1)[0] + "_%03d.jpg"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", pattern,
         "-vf", "scale=320:-2,tile=5x4", "-frames:v", "1", "-q:v", "3", str(out)])


def overall_sheet(frames_root: Path, out: Path, clips):
    """contact_sheet.jpg: mỗi clip 1 hàng 5 frame (001, 005, 010, 015, 020)."""
    rows = []
    tmp = ROOT / ".tmp_sheet"
    tmp.mkdir(exist_ok=True)
    for c in clips:
        fs = sorted((frames_root / c).glob("*.jpg"))
        if len(fs) < 5:
            continue
        pick = [fs[0], fs[len(fs) // 4], fs[len(fs) // 2], fs[3 * len(fs) // 4], fs[-1]]
        row = tmp / f"{c}.jpg"
        inputs = []
        for p in pick:
            inputs += ["-i", str(p)]
        filt = "".join(f"[{i}:v]scale=256:-2[s{i}];" for i in range(5))
        filt += "".join(f"[s{i}]" for i in range(5)) + f"hstack=inputs=5,drawtext=text='{c}':x=8:y=8:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.6"
        try:
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                 "-filter_complex", filt, "-frames:v", "1", str(row)])
        except RuntimeError:  # ffmpeg không có drawtext
            filt = filt.split(",drawtext")[0]
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                 "-filter_complex", filt, "-frames:v", "1", str(row)])
        rows.append(row)
    if rows:
        inputs = []
        for r in rows:
            inputs += ["-i", str(r)]
        if len(rows) == 1:
            shutil.copy(rows[0], out)
        else:
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                 "-filter_complex", "".join(f"[{i}:v]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}",
                 "-frames:v", "1", "-q:v", "3", str(out)])
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=str(ROOT / "sources.csv"))
    ap.add_argument("--raw", default=str(ROOT / "raw"))
    ap.add_argument("--frames", default=str(ROOT / "frames"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--sheet-only", action="store_true")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("Chưa cài ffmpeg (macOS: brew install ffmpeg).")
    cfg = load_config()
    team = cfg["team"]
    frames_root = Path(a.frames)
    rows = list(csv.DictReader(open(a.sources, encoding="utf-8-sig")))
    clips = []
    for r in rows:
        clip = (r.get("clip_id") or "").strip()
        if not clip or (a.only and clip not in a.only):
            continue
        clips.append(clip)
        if a.sheet_only:
            continue
        lic = (r.get("licence_or_consent") or "").strip()
        if not lic:
            print(f"[BỎ QUA] {clip}: chưa có licence_or_consent trong sources.csv (QCD-25) -> không cắt.")
            continue
        out_dir = frames_root / clip
        if out_dir.exists() and len(list(out_dir.glob("*.jpg"))) == cfg["frames_per_clip"] and not a.force:
            print(f"[ĐÃ CÓ] {clip}: đủ {cfg['frames_per_clip']} frame, bỏ qua (dùng --force để cắt lại).")
            continue
        vf = (r.get("video_file") or "").strip()
        video = Path(a.raw) / vf
        if not vf or not video.exists():
            print(f"[THIẾU] {clip}: không thấy video raw/{vf}")
            continue
        start = (r.get("start_time") or "00:00:00").strip()
        try:
            n = cut(video, start, out_dir, team, clip, cfg)
        except RuntimeError as e:
            print(f"[LỖI] {clip}: {e}")
            continue
        flag = "OK" if n == cfg["frames_per_clip"] else "SAI SỐ FRAME"
        print(f"[{flag}] {clip}: {n} frame từ {vf} @ {start}")
    for c in clips:
        if (frames_root / c).exists():
            clip_sheet(frames_root / c, ROOT / "contact" / f"{c}.jpg")
    overall_sheet(frames_root, ROOT / "contact_sheet.jpg", clips)
    print("Contact sheet: contact/<clip>.jpg và contact_sheet.jpg")


if __name__ == "__main__":
    main()
